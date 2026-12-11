"""Optional AI tutor (Ollama locally, or an OpenAI-compatible / Anthropic HTTP API).

The academy never *requires* an LLM. Everything here uses only the standard
library (urllib), runs on worker threads, and the UI labels every response as
AI-generated and unverified. API keys are read from an environment variable
(``api_key_env`` setting) and are never written to disk by the app.
"""
from __future__ import annotations

import json
import logging
import os
import urllib.error
import urllib.request

log = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a patient, rigorous tutor inside the 'DSA Academy' desktop learning app for data structures and algorithms. "
    "Be technically accurate. If you are not sure about something, say so explicitly. "
    "Prefer short paragraphs, numbered steps and small Python examples. "
    "Format answers in Markdown; write display mathematics between $$ and $$."
)

TASKS = {
    "explain_simple": "Explain the following lesson material in simpler language for a beginner. Start with an "
                      "everyday analogy, then restate the key idea precisely, then give one tiny example. "
                      "Keep it under 350 words.",
    "explain_math": "Explain the mathematics in the following material step by step. Define every symbol before "
                    "using it, justify each step, and finish with a numerical sanity check.",
    "more_examples": "Give three new worked examples that illustrate the concept below, increasing in difficulty. "
                     "Include runnable Python code where it helps.",
    "quiz_me": "Ask me five questions about the material below (mix conceptual and applied). Number them and do "
               "NOT reveal the answers until I reply.",
    "debug_code": "Help me debug this Python code. Identify the error, explain the root cause, and show a "
                  "corrected version with a one-line explanation of each change.",
    "explain_complexity": "Work out the time and space complexity of the code or algorithm below step by step. "
                          "Count the work done by each loop and recursive call, state the result in Big-O, and "
                          "say whether a faster approach exists.",
    "practice_questions": "Generate five practice questions with worked answers about the material below.",
    "revision_plan": "Below is my real progress data from the app. Identify my weakest areas and suggest a short, "
                     "prioritised revision plan for the next three study sessions, explaining each choice.",
    "chat": "",
}


ANTHROPIC_MIN_MAX_TOKENS = 16000     # room for adaptive thinking plus the answer
ANTHROPIC_TIMEOUT_S = 600.0


class TutorError(RuntimeError):
    pass


class TutorClient:
    def __init__(self, settings, timeout: float = 120.0):
        self.s = settings
        self.timeout = timeout

    # ------------------------------------------------------------ status
    @property
    def provider(self) -> str:
        return self.s.tutor_provider

    def describe(self) -> str:
        p = self.provider
        if p == "ollama":
            return f"Ollama · {self.s.ollama_model} @ {self.s.ollama_url}"
        if p == "openai_compatible":
            return f"OpenAI-compatible API · {self.s.api_model or '(no model set)'} @ {self.s.api_base_url}"
        if p == "anthropic":
            return f"Anthropic API · {self.s.api_model or '(no model set)'} (temperature is not sent)"
        return "Not configured"

    def configured(self) -> tuple[bool, str]:
        p = self.provider
        if p == "none":
            return False, "The AI tutor is optional and currently off. Choose a provider in Settings → AI tutor."
        if p == "ollama":
            return bool(self.s.ollama_model), "Set an Ollama model name in Settings."
        if not self.s.api_model:
            return False, "Set a model name in Settings → AI tutor."
        if not os.environ.get(self.s.api_key_env):
            return False, f"Set the environment variable {self.s.api_key_env} to your API key and restart the app."
        return True, ""

    # -------------------------------------------------------------- calls
    def _post(self, url: str, payload: dict, headers: dict, timeout: float | None = None) -> dict:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **headers},
                                     method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout or self.timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:500]
            raise TutorError(f"HTTP {exc.code}: {body}") from exc
        except urllib.error.URLError as exc:
            raise TutorError(f"Could not reach {url}: {exc.reason}") from exc

    def chat(self, messages: list[dict], *, system: str | None = None, temperature: float | None = None,
             max_tokens: int = 1500) -> str:
        """``messages``: [{"role": "user"|"assistant", "content": str}, …].

        The tutor persona is the default system prompt; labs pass their own ``system`` and ``temperature``.
        """
        ok, why = self.configured()
        if not ok:
            raise TutorError(why)
        p = self.provider
        temp = float(self.s.tutor_temperature if temperature is None else temperature)
        sys_prompt = SYSTEM_PROMPT if system is None else system
        if p == "ollama":
            out = self._post(self.s.ollama_url.rstrip("/") + "/api/chat",
                             {"model": self.s.ollama_model, "stream": False,
                              "options": {"temperature": temp, "num_predict": max_tokens},
                              "messages": [{"role": "system", "content": sys_prompt}] + messages}, {})
            return out.get("message", {}).get("content", "").strip()
        key = os.environ.get(self.s.api_key_env, "")
        if p == "openai_compatible":
            out = self._post(self.s.api_base_url.rstrip("/") + "/chat/completions",
                             {"model": self.s.api_model, "temperature": temp, "max_tokens": max_tokens,
                              "messages": [{"role": "system", "content": sys_prompt}] + messages},
                             {"Authorization": f"Bearer {key}"})
            return out["choices"][0]["message"]["content"].strip()
        if p == "anthropic":
            # Current Claude models reject sampling parameters such as temperature, and they think before answering
            # (thinking counts towards max_tokens) – so no temperature is sent, max_tokens leaves room for thinking and
            # the request may take longer than the other providers.
            out = self._post("https://api.anthropic.com/v1/messages",
                             {"model": self.s.api_model, "max_tokens": max(max_tokens, ANTHROPIC_MIN_MAX_TOKENS),
                              "system": sys_prompt, "messages": messages},
                             {"x-api-key": key, "anthropic-version": "2023-06-01"},
                             timeout=max(self.timeout, ANTHROPIC_TIMEOUT_S))
            text = "".join(b.get("text", "") for b in out.get("content", []) if b.get("type") == "text").strip()
            if not text:
                reason = out.get("stop_reason")
                if reason == "refusal":
                    raise TutorError("The model declined this request (stop reason: refusal). Try rephrasing it.")
                if reason == "max_tokens":
                    raise TutorError("The model reached its token limit before writing an answer. Try a shorter request.")
            return text
        raise TutorError(f"Unknown provider {p}")

    def run_task(self, task: str, context: str, history: list[dict] | None = None) -> str:
        instruction = TASKS.get(task, "")
        content = f"{instruction}\n\n---\n{context}" if instruction else context
        return self.chat((history or []) + [{"role": "user", "content": content}])

    def list_ollama_models(self) -> list[str]:
        url = self.s.ollama_url.rstrip("/") + "/api/tags"
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, OSError, ValueError) as exc:
            raise TutorError(f"Ollama is not reachable at {self.s.ollama_url} ({exc}). "
                             "Install it from https://ollama.com and run `ollama pull llama3.2`.") from exc
        return [m.get("name", "") for m in data.get("models", [])]


def progress_digest(ctx, max_items: int = 12) -> str:
    """A factual summary of the learner's real progress for revision planning."""
    c = ctx.curriculum
    summary = ctx.repos.progress.summary(c)
    lines = [f"Overall: {summary['overall']['completed']} of {summary['overall']['total']} topics completed."]
    weak = ctx.repos.quiz.weak_topics(min_answers=2, threshold=70)
    if weak:
        lines.append("Lowest quiz accuracy:")
        for tid, sc in weak[:max_items]:
            name = c.topic(tid).title if c.has_topic(tid) else tid
            lines.append(f"- {name}: {sc['percent']:.0f}% over {sc['total']} answers")
    diff = ctx.repos.notes.difficult_topics()
    if diff:
        lines.append("Topics I marked as difficult: " + ", ".join(c.topic(t).title for t in diff if c.has_topic(t)))
    rev = ctx.repos.revision.stats()
    lines.append(f"Revision deck: {rev['total']} cards, {rev['due']} due now.")
    recent = ctx.repos.progress.recent(6)
    if recent:
        lines.append("Recently studied: " + ", ".join(c.topic(r['topic_id']).title for r in recent
                                                      if c.has_topic(r['topic_id'])))
    return "\n".join(lines)
