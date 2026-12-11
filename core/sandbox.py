"""Run learner Python code in a separate, resource-limited process.

What this provides
------------------
* The GUI process never executes learner code, so a crash, infinite loop or
  ``sys.exit()`` cannot freeze or kill the application.
* A wall-clock timeout; the whole process tree is killed when it expires.
* On Windows, a Job Object caps total committed memory and the number of
  processes, and kills every process in the job when the handle closes.
* Isolated interpreter mode (``-I``): no user site-packages, ``PYTHON*``
  environment variables ignored, current directory not on ``sys.path``.
* A fresh temporary working directory per run, and caps on captured output.

What it does NOT provide (shown to the learner in the Python Playground)
------------------------------------------------------------------------
This is process isolation with resource limits, **not a security sandbox**.
The child runs with *your* Windows account's permissions: it can read and
write your files, use the network and start other programs your account can.
Only run code you understand or trust.
"""
from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

log = logging.getLogger(__name__)

MAX_CAPTURE = 256 * 1024          # bytes of stdout/stderr kept for display
HARD_OUTPUT_LIMIT = 8 * 1024 * 1024  # kill the run if it prints more than this
RESULT_MARKER = "__ACADEMY_RESULT__ "

_BOOTSTRAP = r"""
import sys, os, warnings, traceback
sys.stdin.readline()                       # start gate: parent assigns resource limits first
warnings.filterwarnings("ignore", message=".*non-interactive.*")
warnings.filterwarnings("ignore", message=".*FigureCanvasAgg.*")
_fig_dir = sys.argv[2]
def _save_figures():
    plt = sys.modules.get("matplotlib.pyplot")
    if plt is None:
        return
    try:
        for i, num in enumerate(plt.get_fignums()[:8]):
            plt.figure(num).savefig(os.path.join(_fig_dir, "fig_%02d.png" % i), dpi=110, bbox_inches="tight")
        plt.close("all")
    except Exception as exc:
        print("[academy] could not capture figures:", exc, file=sys.stderr)
_path = sys.argv[1]
with open(_path, encoding="utf-8") as fh:
    _src = fh.read()
_g = {"__name__": "__main__", "__file__": _path, "__builtins__": __builtins__}
_code = 0
try:
    exec(compile(_src, "main.py", "exec"), _g)
except SystemExit as exc:
    _code = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)
    if exc.code not in (None, 0) and not isinstance(exc.code, int):
        print(exc.code, file=sys.stderr)
except BaseException as exc:
    tb = exc.__traceback__.tb_next if exc.__traceback__ is not None else None
    traceback.print_exception(type(exc), exc, tb)
    _code = 1
finally:
    try:
        sys.stdout.flush()
    except Exception:
        pass
    _save_figures()
sys.exit(_code)
"""


@dataclass
class RunResult:
    stdout: str = ""
    stderr: str = ""
    returncode: int | None = None
    timed_out: bool = False
    cancelled: bool = False
    output_limited: bool = False
    truncated: bool = False
    duration_ms: int = 0
    figures: list[bytes] = field(default_factory=list)
    limits: str = ""
    error: str = ""

    @property
    def ok(self) -> bool:
        return (self.returncode == 0 and not self.timed_out and not self.error and not self.output_limited
                and not self.cancelled)

    def summary(self) -> str:
        if self.error:
            return f"Could not run: {self.error}"
        if self.cancelled:
            return f"Stopped by you after {self.duration_ms / 1000:.1f} s"
        if self.timed_out:
            return f"Stopped: time limit exceeded ({self.duration_ms / 1000:.1f} s)"
        if self.output_limited:
            return "Stopped: the program produced too much output"
        if self.returncode == 0:
            return f"Finished in {self.duration_ms} ms"
        return f"Exited with code {self.returncode} after {self.duration_ms} ms"


# ----------------------------------------------------------------- Windows job
class _Job:
    """Thin ctypes wrapper around a Windows Job Object (no-op elsewhere)."""

    def __init__(self, memory_mb: int, max_processes: int):
        self.handle = None
        self.description = "timeout only"
        if sys.platform != "win32":
            return
        try:
            import ctypes
            from ctypes import wintypes
            k32 = ctypes.WinDLL("kernel32", use_last_error=True)

            class BASIC(ctypes.Structure):
                _fields_ = [("PerProcessUserTimeLimit", ctypes.c_longlong),
                            ("PerJobUserTimeLimit", ctypes.c_longlong),
                            ("LimitFlags", wintypes.DWORD),
                            ("MinimumWorkingSetSize", ctypes.c_size_t),
                            ("MaximumWorkingSetSize", ctypes.c_size_t),
                            ("ActiveProcessLimit", wintypes.DWORD),
                            ("Affinity", ctypes.c_size_t),
                            ("PriorityClass", wintypes.DWORD),
                            ("SchedulingClass", wintypes.DWORD)]

            class IOC(ctypes.Structure):
                _fields_ = [(n, ctypes.c_ulonglong) for n in (
                    "ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
                    "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]

            class EXTENDED(ctypes.Structure):
                _fields_ = [("BasicLimitInformation", BASIC), ("IoInfo", IOC),
                            ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                            ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]

            k32.CreateJobObjectW.restype = wintypes.HANDLE
            k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
            k32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
            k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
            k32.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
            k32.CloseHandle.argtypes = [wintypes.HANDLE]
            self._k32 = k32
            handle = k32.CreateJobObjectW(None, None)
            if not handle:
                return
            info = EXTENDED()
            info.BasicLimitInformation.LimitFlags = (0x00002000      # KILL_ON_JOB_CLOSE
                                                     | 0x00000200    # JOB_MEMORY
                                                     | 0x00000008)   # ACTIVE_PROCESS
            info.BasicLimitInformation.ActiveProcessLimit = max(1, max_processes)
            info.JobMemoryLimit = memory_mb * 1024 * 1024
            ok = k32.SetInformationJobObject(handle, 9, ctypes.byref(info), ctypes.sizeof(info))
            if not ok:
                k32.CloseHandle(handle)
                return
            self.handle = handle
            self.description = f"timeout, {memory_mb} MB memory cap, max {max_processes} processes"
        except Exception as exc:  # pragma: no cover - depends on OS policy
            log.warning("Job object unavailable: %s", exc)

    def assign(self, proc: subprocess.Popen) -> bool:
        if not self.handle:
            return False
        try:
            return bool(self._k32.AssignProcessToJobObject(self.handle, int(proc._handle)))  # type: ignore[attr-defined]
        except Exception as exc:
            log.warning("AssignProcessToJobObject failed: %s", exc)
            return False

    def terminate(self) -> None:
        if self.handle:
            self._k32.TerminateJobObject(self.handle, 1)

    def close(self) -> None:
        if self.handle:
            self._k32.CloseHandle(self.handle)
            self.handle = None


def _reader(stream, sink: dict, key: str, on_overflow) -> None:
    kept = bytearray()
    total = 0
    try:
        while True:
            chunk = stream.read(4096)
            if not chunk:
                break
            total += len(chunk)
            if len(kept) < MAX_CAPTURE:
                kept.extend(chunk[: MAX_CAPTURE - len(kept)])
            if total > HARD_OUTPUT_LIMIT:
                on_overflow()
                break
    except (OSError, ValueError):
        pass
    sink[key] = (bytes(kept), total)


def _default_thread_limit() -> int:
    """BLAS/OpenMP threads for child processes.

    Learner and lesson programs are small numerical workloads. With PyTorch's default (one thread per physical
    core) on a desktop that is also running a browser and an editor, threads oversubscribe the CPU and a
    300-epoch autoencoder took 8.1 s instead of 1.5 s with 4 threads. Half the logical CPUs, at most 4, is a safe
    default."""
    return max(1, min(4, (os.cpu_count() or 2) // 2))


THREAD_LIMIT: int | None = _default_thread_limit()   # None = leave the libraries' defaults alone
_THREAD_VARS = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS")


def _child_env(work: Path, mpl_cache: Path | None) -> dict:
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        "SYSTEMROOT", "WINDIR", "PATH", "PATHEXT", "COMSPEC", "USERPROFILE", "APPDATA", "LOCALAPPDATA",
        "HOMEDRIVE", "HOMEPATH", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE", "OS", "PROGRAMDATA",
        "PROGRAMFILES", "PROGRAMFILES(X86)", "HOME", "LANG"}}
    env["TEMP"] = env["TMP"] = str(work)
    env["MPLBACKEND"] = "Agg"
    if THREAD_LIMIT:
        for var in _THREAD_VARS:
            env[var] = str(THREAD_LIMIT)
    if mpl_cache is not None:
        mpl_cache.mkdir(parents=True, exist_ok=True)
        env["MPLCONFIGDIR"] = str(mpl_cache)
    return env


def run_python(code: str, *, stdin: str = "", timeout_s: float = 10.0, memory_mb: int = 768,
               max_processes: int = 8, mpl_cache: Path | None = None, extra_files: dict | None = None,
               python: str | None = None, cancel: threading.Event | None = None) -> RunResult:
    """Execute ``code`` in a child interpreter. Blocking – call from a worker thread."""
    result = RunResult()
    with tempfile.TemporaryDirectory(prefix="academy-run-") as tmp:
        work = Path(tmp)
        (work / "main.py").write_text(code, encoding="utf-8")
        figs = work / "_figures"
        figs.mkdir()
        for name, content in (extra_files or {}).items():
            target = (work / name).resolve()
            if work.resolve() not in target.parents:      # no absolute paths or ../ escapes
                raise ValueError(f"extra file outside the sandbox folder: {name}")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content if isinstance(content, bytes) else str(content).encode("utf-8"))
        cmd = [python or sys.executable, "-I", "-X", "utf8", "-c", _BOOTSTRAP, str(work / "main.py"), str(figs)]
        flags = 0
        if sys.platform == "win32":
            flags = 0x08000000 | 0x00004000   # CREATE_NO_WINDOW | BELOW_NORMAL_PRIORITY_CLASS
        job = _Job(memory_mb, max_processes)
        result.limits = job.description
        t0 = time.perf_counter()
        try:
            proc = subprocess.Popen(cmd, cwd=work, env=_child_env(work, mpl_cache), stdin=subprocess.PIPE,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=flags)
        except OSError as exc:
            job.close()
            result.error = str(exc)
            return result
        job.assign(proc)
        sinks: dict = {}
        overflow = threading.Event()

        def kill_overflow():
            overflow.set()
            _kill(proc, job)

        threads = [threading.Thread(target=_reader, args=(proc.stdout, sinks, "out", kill_overflow), daemon=True),
                   threading.Thread(target=_reader, args=(proc.stderr, sinks, "err", kill_overflow), daemon=True)]
        for th in threads:
            th.start()
        try:
            proc.stdin.write(("\n" + stdin).encode("utf-8"))   # open the start gate, then provide input
            proc.stdin.close()
        except OSError:
            pass
        deadline = time.monotonic() + timeout_s
        while True:
            try:
                proc.wait(timeout=0.1)
                break
            except subprocess.TimeoutExpired:
                if cancel is not None and cancel.is_set():
                    result.cancelled = True
                elif time.monotonic() > deadline:
                    result.timed_out = True
                else:
                    continue
                _kill(proc, job)
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    pass
                break
        for th in threads:
            th.join(timeout=3)
        job.close()
        result.duration_ms = int((time.perf_counter() - t0) * 1000)
        out, out_total = sinks.get("out", (b"", 0))
        err, err_total = sinks.get("err", (b"", 0))
        result.stdout = out.decode("utf-8", errors="replace").replace("\r\n", "\n")
        result.stderr = err.decode("utf-8", errors="replace").replace("\r\n", "\n")
        result.truncated = out_total > len(out) or err_total > len(err)
        result.output_limited = overflow.is_set()
        result.returncode = proc.returncode
        if result.stderr and "MemoryError" in result.stderr:
            result.stderr += f"\n[academy] The program hit the {memory_mb} MB memory cap for learner code."
        for png in sorted(figs.glob("fig_*.png")):
            try:
                result.figures.append(png.read_bytes())
            except OSError:
                pass
    return result


def _kill(proc: subprocess.Popen, job: _Job) -> None:
    job.terminate()
    try:
        proc.kill()
    except OSError:
        pass


# -------------------------------------------------------------- exercise checks
def run_tests(user_code: str, test_code: str, **kwargs) -> tuple[RunResult, list[dict]]:
    """Run user code followed by a test harness that prints ``RESULT_MARKER + json`` lines."""
    program = user_code.rstrip() + "\n\n# ---- academy test harness ----\n" + test_code
    res = run_python(program, **kwargs)
    results = []
    visible = []
    for line in res.stdout.splitlines():
        if line.startswith(RESULT_MARKER):
            try:
                results.append(json.loads(line[len(RESULT_MARKER):]))
            except ValueError:
                pass
        else:
            visible.append(line)
    res.stdout = "\n".join(visible)
    return res, results


def normalise_output(text: str) -> str:
    """Normalise program output for expected-output comparison."""
    lines = [ln.rstrip() for ln in text.replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines)
