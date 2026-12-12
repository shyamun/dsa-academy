---
title: Measuring Performance
level: beginner
minutes: 45
runtime: 0
prerequisites: foundations.complexity.time_complexity, foundations.python_for_dsa.builtin_costs
visualizations:
exercises: dsa.bench.measure, dsa.bench.summary, dsa.bench.growth_exponent
---

## Learning Objectives

By the end of this lesson you will be able to:

- Time Python code with `time.perf_counter` and the `timeit` module, and explain why the **minimum** of several
  repeats is the number to report.
- Keep set-up work out of the timed region, and give code that changes its input a fresh input on every run.
- Run a **doubling experiment**: time \( f(n) \) and \( f(2n) \), and read the growth rate from the ratio.
- Fit a growth exponent to several measurements with a straight line on a log-log scale.
- Count operations instead of seconds when you need exact, machine-independent evidence.

## Prerequisites

- [Time Complexity](topic:foundations.complexity.time_complexity): what \( O(n) \) and \( O(n^2) \) promise, and why
  constant factors are dropped.
- [Time Cost of Python Built-ins](topic:foundations.python_for_dsa.builtin_costs): which list, dict and string
  operations hide a loop.
- Logarithms: \( \log_2 8 = 3 \), and \( \log(a b) = \log a + \log b \).

## Introduction

Big-O analysis predicts how running time **grows**. A stopwatch tells you what actually happens on a real machine.
You need both. Analysis can miss a hidden \( O(n) \) call inside a loop; a stopwatch can mislead you with noise, a cold
cache or a test input that is too small.

This lesson shows how to measure Python code honestly. You will use two tools from the standard library,
`time.perf_counter` and `timeit`, and one experiment that ties measurements back to Big-O: double the input size and
watch what happens to the time.

## Why This Concept Exists

- **Analysis has blind spots.** "This loop is \( O(n) \)" is only true if every line inside it is \( O(1) \). A stray
  `x in some_list` makes it \( O(n^2) \), and a measurement exposes that at once.
- **Constant factors matter in practice.** Two \( O(n \log n) \) sorts can differ by a large constant factor. Big-O cannot tell
  you which one to use; a benchmark can.
- **Interviews and code reviews ask for evidence.** "I checked it on 100,000 items and doubling the input doubled the
  time" is far more convincing than "I think it is linear".
- **Timing is easy to get wrong.** The operating system interrupts programs, the first run is often slower, and
  creating test data inside the timed code can swamp what you meant to measure. A few habits avoid all of this.

## Detailed Explanation

### The right clock

`time.perf_counter()` returns a number of seconds from an arbitrary starting point. Only differences between two
readings mean anything. It is the right clock for benchmarks because it is:

- **monotonic**: it never goes backwards, even if the system clock is changed;
- **high resolution**: it ticks in nanoseconds or close to it on current systems.

`time.time()` is the wall-clock time of day. It can jump when the computer synchronises its clock, so it is the
wrong tool for measuring short intervals. `time.process_time()` counts only the CPU time of your process, which
ignores time spent waiting, for example on a file.

```python-norun
import time

start = time.perf_counter()
do_the_work()
elapsed = time.perf_counter() - start          # seconds, as a float
```

### Repeat, and keep the minimum

Run the same code several times and you get several different times. Other programs, interrupts, memory caches and
the CPU changing its speed all add delay. **None of them can make your code run faster than it really is.** So the
fastest run is the one closest to the code's true cost, and the minimum is the summary to report. The median is a
good second number: it shows what a typical run looks like. The mean is the weakest choice, because one interrupted
run can drag it far from both.

### The `timeit` module

`timeit` does the repeating for you:

- `timeit.timeit(stmt, setup=..., number=N)` runs `setup` once, then `stmt` \( N \) times, and returns the **total**
  seconds. Divide by \( N \) for the time per run.
- `timeit.repeat(stmt, setup=..., repeat=R, number=N)` does that \( R \) times and returns a list of \( R \) totals.
  Take `min` of the list.
- `timeit.Timer(stmt, setup).autorange()` picks \( N \) for you. It tries 1, 2, 5, 10, 20, 50, ... loops until one
  measurement lasts at least 0.2 seconds, and returns that \( N \) and the time taken.
- `timeit` switches off Python's garbage collector while it measures, so cyclic garbage collection does not add
  random pauses. Add `gc.enable()` to `setup` if collection is part of what you want to measure.

From the command line, `python -m timeit -s "data = list(range(1000))" "sum(data)"` does the same and prints the best
time per loop.

### Keep set-up out of the timed region

Everything between the two clock readings is measured. Building the test list inside the timed code measures list
building as well. Put it in `setup` (with `timeit`) or before the first reading (with `perf_counter`).

There is one catch. If the code changes its input, later runs see a different input. Timing `data.sort()` five times
on the same list sorts random data once and already-sorted data four times, and Timsort handles sorted data in
\( O(n) \). Give every run a **fresh copy** of the input, made outside the timed region. The first coding challenge
builds exactly this harness.

### Doubling experiments

To check a complexity claim, time the same function at size \( n \) and \( 2n \) and divide:

| Growth | Ratio \( T(2n)/T(n) \) |
|---|---|
| \( O(1) \) | about 1 |
| \( O(\log n) \) | slightly above 1 |
| \( O(n) \) | about 2 |
| \( O(n \log n) \) | slightly above 2 |
| \( O(n^2) \) | about 4 |
| \( O(n^3) \) | about 8 |

The ratio is a power of two whose exponent is the growth exponent. The program below classifies three functions this
way. Use sizes large enough that each run takes at least a few milliseconds, or the noise will be bigger than the
effect.

### Fitting an exponent

With more than two sizes, plot \( \log T \) against \( \log n \). A cost of \( c n^k \) becomes a straight line with slope
\( k \), and a least-squares fit uses every point, so one noisy measurement matters less. The third coding challenge
writes this fit.

### Count operations when you need exact answers

Seconds depend on the machine, the Python version and what else is running. **Counting operations** does not: a loop
counter, a wrapper class that counts comparisons (as in the earlier lessons of this module) or a formula. Counts
give exact ratios such as 4.008, while times give "about 4". Use counts to confirm the analysis and times to find out
how fast the code really is.

## Intuition

- Timing code is like timing a runner on a busy track. People sometimes get in the way, and that only ever slows the
  runner down. Their best lap is the fairest measure of how fast they are.
- A doubling experiment is like checking a recipe by doubling it. If the cooking time stays the same, the oven is the
  bottleneck (constant). If it doubles, you are cooking in batches (linear). If it quadruples, every new guest has to
  shake hands with every other guest (quadratic).
- Counting operations is weighing the ingredients instead of judging by eye: slower to set up, but exact.

## Mathematical Foundation

Suppose the running time is a power law in \( n \):

$$T(n) = c \, n^k$$

Doubling the input multiplies the time by a fixed amount that does not depend on \( c \):

$$\frac{T(2n)}{T(n)} = \frac{c \, (2n)^k}{c \, n^k} = 2^k \quad \Rightarrow \quad k = \log_2 \frac{T(2n)}{T(n)}$$

Taking logarithms of \( T(n) = c \, n^k \) gives a straight line in \( \log n \):

$$\log T(n) = \log c + k \log n$$

So for measurements \( (n_i, T_i) \), with \( x_i = \log n_i \) and \( y_i = \log T_i \), the least-squares slope estimates \( k \):

$$\hat{k} = \frac{\sum_i (x_i - \bar{x})(y_i - \bar{y})}{\sum_i (x_i - \bar{x})^2}$$

The base of the logarithm does not matter for the slope, because changing base multiplies every \( x_i \) and \( y_i \) by
the same constant.

## Mathematical Derivation

**Quadratic pairs.** The function `quadratic(n)` in the program runs its inner statement once for each pair
\( i < j \):

$$P(n) = \sum_{i=0}^{n-1} (n - 1 - i) = \frac{n(n-1)}{2}$$

The exact doubling ratio is

$$\frac{P(n)}{P(n/2)} = \frac{n(n-1)/2}{(n/2)(n/2 - 1)/2} = \frac{2(n-1)}{n/2 - 1} = 4 + \frac{2}{n/2 - 1}$$

For \( n = 500 \) that is \( 4 + 2/249 = 4.008 \), and for \( n = 4000 \) it is \( 4 + 2/1999 = 4.001 \). The program prints
both. The ratio tends to 4, the value for \( n^2 \); the \( -n \) term only matters for small \( n \).

**Why \( n \log n \) looks like an exponent a little above 1.** For \( T(n) = n \log_2 n \):

$$\frac{T(2n)}{T(n)} = \frac{2n (\log_2 n + 1)}{n \log_2 n} = 2 \left(1 + \frac{1}{\log_2 n}\right)$$

At \( n = 1000 \), \( \log_2 n \approx 9.97 \), so the ratio is about 2.2 and the apparent exponent is
\( \log_2 2.2 \approx 1.14 \). The fit over sizes 1000 to 16,000 gives 1.122 in the program. A measured exponent of about
1.1 therefore fits both "\( n \log n \)" and "slightly worse than linear"; use operation counts or a much wider range of
sizes to tell them apart.

**Why \( 3n + 100 \) looks slightly below 1.** The constant 100 is a larger share of the cost at small \( n \) than at
large \( n \), so the cost grows a little slower than \( n \) across the range. The fit gives 0.989; with larger sizes
it moves closer to 1.

## Diagrams

A doubling experiment as a ladder of sizes. Each rung doubles \( n \); the ratio between rungs reveals the exponent:

```text
size n:        500 ----> 1000 ----> 2000 ----> 4000
O(n):          t         2t         4t         8t        ratio 2 per rung   -> k = 1
O(n^2):        t         4t         16t        64t       ratio 4 per rung   -> k = 2
O(1):          t         t          t          t         ratio 1 per rung   -> k = 0
```

On a log-log plot every power law is a straight line, and the slope is the exponent:

```text
log T
  ^                      / slope 2  (quadratic)
  |                    /
  |                  /        __-- slope 1  (linear)
  |                /     __--
  |              /  __--
  |            /--
  |  ______________________ slope 0  (constant)
  +------------------------------> log n
```

What belongs inside the timed region:

```text
for each repeat:
    data = make_input()        <- not timed, and fresh every time
    start = perf_counter()     <- clock starts
    f(data)                    <- the only thing measured
    elapsed = perf_counter() - start
report min(elapsed over repeats)
```

## Python Implementation

The program checks the clock, uses `timeit` correctly, shows how set-up inside the timed code distorts a result, runs
doubling experiments on a constant, a linear and a quadratic function, and then counts operations to get exact
ratios. Times vary from machine to machine, so the program prints timing results only as comparisons with wide
margins (a doubling ratio near 1, 2 or 4 is classified, not printed). Counts are printed exactly.

```python
import math
import time
import timeit

# 1. The right clock: perf_counter is monotonic and has fine resolution.
info = time.get_clock_info("perf_counter")
print("perf_counter is monotonic:", info.monotonic, "| can be adjusted by the system:", info.adjustable)
print("resolution finer than a microsecond:", info.resolution < 1e-6)

start = time.perf_counter()
total = sum(range(1_000_000))
elapsed = time.perf_counter() - start
print("sum(range(1000000)) =", total, "| measured a positive time:", elapsed > 0)

# 2. timeit runs a statement many times and reports totals; take the minimum of repeats.
runs = timeit.repeat("sum(data)", setup="data = list(range(1000))", repeat=5, number=2000)
print("5 repeats measured:", len(runs), "| best is at most the average:", min(runs) <= sum(runs) / len(runs))
loops, seconds_taken = timeit.Timer("sum(data)", setup="data = list(range(1000))").autorange()
mantissa = loops / 10 ** int(math.log10(loops))
print("autorange picks 1, 2 or 5 times a power of 10:", mantissa in (1, 2, 5),
      "| and runs for at least 0.2 s:", seconds_taken >= 0.2)

# 3. Setup inside the timed code distorts the result.
inside = min(timeit.repeat("data = list(range(10000)); sum(data)", repeat=5, number=200))
outside = min(timeit.repeat("sum(data)", setup="data = list(range(10000))", repeat=5, number=200))
print("timing list building with the sum makes it look slower:", inside > outside)

# 4. Doubling experiments: time f(n) and f(2n); the ratio reveals the growth rate.
def best_time(fn, arg, repeat=5):
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        fn(arg)
        best = min(best, time.perf_counter() - start)
    return best

def lookup(n, table={i: i for i in range(1 << 17)}):
    hits = 0
    for _ in range(20_000):          # fixed work: does not depend on n
        hits += (n in table)
    return hits

def linear(n):
    total = 0
    for x in range(n):
        total += x
    return total

def quadratic(n):
    count = 0
    for i in range(n):
        for j in range(i + 1, n):
            count += 1
    return count

def classify(exponent):
    if exponent < 0.5:
        return "constant"
    if exponent < 1.5:
        return "linear"
    return "quadratic"

for fn, sizes in ((lookup, (100_000, 200_000)), (linear, (200_000, 400_000)), (quadratic, (500, 1000))):
    t1, t2 = best_time(fn, sizes[0]), best_time(fn, sizes[1])
    exponent = math.log2(t2 / t1)
    print(f"{fn.__name__:<10} doubling {sizes[0]} -> {sizes[1]}: looks {classify(exponent)}")

# 5. Counting operations instead of seconds gives exact, machine-independent ratios.
def pair_steps(n):
    return n * (n - 1) // 2          # inner-loop steps of quadratic(n)

for n in (500, 1000, 2000, 4000):
    print(f"pair steps n = {n:>4}: {pair_steps(n):>8}, ratio to n/2: {pair_steps(n) / pair_steps(n // 2):.3f}")

def loglog_slope(sizes, values):
    """Least-squares slope of log(value) against log(size): the growth exponent."""
    xs = [math.log(s) for s in sizes]
    ys = [math.log(v) for v in values]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)

sizes = [1000, 2000, 4000, 8000, 16000]
print("fitted exponent of n(n-1)/2:", round(loglog_slope(sizes, [pair_steps(n) for n in sizes]), 3))
print("fitted exponent of n log2 n:", round(loglog_slope(sizes, [n * math.log2(n) for n in sizes]), 3))
print("fitted exponent of 3n + 100:", round(loglog_slope(sizes, [3 * n + 100 for n in sizes]), 3))
```

Output of this program:

```text
perf_counter is monotonic: True | can be adjusted by the system: False
resolution finer than a microsecond: True
sum(range(1000000)) = 499999500000 | measured a positive time: True
5 repeats measured: 5 | best is at most the average: True
autorange picks 1, 2 or 5 times a power of 10: True | and runs for at least 0.2 s: True
timing list building with the sum makes it look slower: True
lookup     doubling 100000 -> 200000: looks constant
linear     doubling 200000 -> 400000: looks linear
quadratic  doubling 500 -> 1000: looks quadratic
pair steps n =  500:   124750, ratio to n/2: 4.008
pair steps n = 1000:   499500, ratio to n/2: 4.004
pair steps n = 2000:  1999000, ratio to n/2: 4.002
pair steps n = 4000:  7998000, ratio to n/2: 4.001
fitted exponent of n(n-1)/2: 2.0
fitted exponent of n log2 n: 1.122
fitted exponent of 3n + 100: 0.989
```

## Step-by-Step Code Explanation

1. **The clock.** `time.get_clock_info("perf_counter")` reports that the clock is monotonic, cannot be adjusted by
   the system, and has a resolution finer than a microsecond. The first timing measures `sum(range(1000000))`.
2. **`timeit.repeat`** runs `sum(data)` 2000 times per measurement, five times over. The best measurement is never
   above the average, which is why `min` is reported. `autorange` chooses a loop count of 1, 2 or 5 times a power of
   ten so that one measurement lasts at least 0.2 seconds.
3. **Set-up in the timed code.** Timing `data = list(range(10000)); sum(data)` also measures building the list, so it
   is slower than timing `sum(data)` with the list built in `setup`.
4. **`best_time`** is a small harness: the best of five `perf_counter` measurements.
5. **Doubling.** `lookup` does a fixed 20,000 dictionary lookups whatever \( n \) is, `linear` adds up \( n \) numbers and
   `quadratic` visits every pair. For each, the program times sizes \( n \) and \( 2n \), turns the ratio into an
   exponent with \( \log_2 \), and `classify` names the nearest growth rate. The thresholds 0.5 and 1.5 sit halfway
   between the exponents 0, 1 and 2, which leaves a lot of room for noise.
6. **Counting.** `pair_steps(n)` is the exact number of inner-loop steps of `quadratic(n)`. Its doubling ratios are
   \( 4 + 2/(n/2 - 1) \), as derived above.
7. **`loglog_slope`** is the least-squares slope of \( \log(\mathrm{value}) \) against \( \log(\mathrm{size}) \). It returns 2.0
   for \( n(n-1)/2 \), 1.122 for \( n \log_2 n \) and 0.989 for \( 3n + 100 \) over sizes 1000 to 16,000.

## Practical Examples

**Example 1: is my function really linear?** Time it on 100,000, 200,000 and 400,000 items. Ratios near 2 support
the claim. A ratio near 4 means something inside the loop is \( O(n) \): look for `in` on a list, `list.pop(0)`, string
`+=` in a loop or slicing.

**Example 2: comparing two correct solutions.** Time both on the same fresh inputs with `timeit.repeat` and compare
the minimums. Check two sizes: the faster solution at 1000 items may be the slower one at a million if their growth
rates differ.

**Example 3: a quick check from the terminal.**

```text
python -m timeit -s "nums = list(range(10**5)); s = set(nums)" "99999 in nums"
python -m timeit -s "nums = list(range(10**5)); s = set(nums)" "99999 in s"
```

The list search reads all 100,000 items; the set lookup hashes once, so the second time is far smaller.

**Example 4: timing a sort fairly.** Copy the input inside the loop, outside the timed region:

```python-norun
import time

def time_sort(data, repeat=5):
    best = float("inf")
    for _ in range(repeat):
        copy = list(data)                 # fresh, unsorted input for every run
        start = time.perf_counter()
        copy.sort()
        best = min(best, time.perf_counter() - start)
    return best
```

**Example 5: profiling before optimising.** `python -m cProfile -s cumulative my_script.py` lists the functions where
time is spent. Measure first, then speed up the part that actually dominates.

## Real-World Applications

- **Performance regression tests.** Projects such as CPython run benchmark suites (`pyperformance`) regularly and
  flag slow-downs, using many repeats and statistics to separate real changes from noise.
- **Capacity planning.** Engineers measure how a service's latency grows with load and fit a curve to decide when to
  add machines.
- **Choosing libraries.** Data teams time candidate libraries on realistic data sizes, not toy examples, before
  committing to one.
- **Competitive programming and interviews.** Before submitting, contestants time their solution on the largest
  allowed input to make sure it fits the time limit.
- **Database tuning.** `EXPLAIN ANALYZE` in PostgreSQL measures each step of a query plan, the database version of a
  profiler.

## Common Mistakes

- **Timing once.** One measurement mixes the code's cost with whatever else happened at that moment. Repeat and take
  the minimum.
- **Reporting the mean.** One interrupted run can double the mean. Report the minimum, and the median if you want a
  typical run.
- **Timing set-up work.** Building data inside the timed code measures the building. Move it to `setup` or before the
  first clock reading.
- **Reusing changed input.** Sorting, shuffling or popping from the same list on every run measures different work
  each time. Make a fresh copy per run.
- **Inputs that are too small.** On 100 items almost everything is over in a moment, and noise dominates. Grow the
  input until a run takes milliseconds.
- **Using `time.time()`.** The wall clock can jump. Use `time.perf_counter()`.
- **Reading too much into one ratio.** A ratio of 2.2 fits \( n \log n \) and a noisy \( O(n) \) alike. Check more sizes
  or count operations.

## Limitations

- **Results belong to one machine.** A benchmark on your laptop says little about a server with a different CPU,
  cache size or Python version. Compare solutions on the same machine at the same time.
- **Caches and warm-up.** The first run often pays for loading code and data into caches. Discarding the first
  measurement or taking the minimum handles most of this.
- **Big-O hides constants and small sizes.** A doubling experiment shows growth, not which algorithm is faster at the
  sizes you care about. Measure at realistic sizes too.
- **Garbage collection and memory.** `timeit` disables the garbage collector, so code that creates many cyclic
  objects may look faster than it will be in production.
- **Timing cannot prove a bound.** Measurements on a few inputs cannot rule out a slow worst case on an input you did
  not try. Analysis is still needed.

## Comparison with Related Concepts

| Method | What it tells you | Exact? | Depends on the machine? |
|---|---|---|---|
| Big-O analysis | Growth rate for all inputs, worst case if you choose | Yes, as a bound | No |
| Operation counting | Exact work for the inputs you tried | Yes | No |
| `perf_counter` timing | Real time for one run | No, noisy | Yes |
| `timeit` with repeats | Best real time over many runs | Close, with low noise | Yes |
| Profiler (`cProfile`) | Where the time goes, function by function | No, adds overhead | Yes |

Analysis and measurement work together: analysis predicts, measurement confirms and finds surprises. The analysis
side is covered in [Time Complexity](topic:foundations.complexity.time_complexity).

## Interview Questions

1. **How would you check that your solution is \( O(n \log n) \) and not \( O(n^2) \)?** Time it on doubling sizes, for
   example 100,000, 200,000 and 400,000 items. \( O(n \log n) \) gives ratios a little above 2; \( O(n^2) \) gives about 4.
   A log-log fit over several sizes gives an exponent near 1.1 or near 2.
2. **Why report the minimum of several timings rather than the mean?** Noise from other programs, interrupts and
   caches only adds time. The minimum is closest to the code's real cost; the mean is pulled up by a few bad runs.
3. **What is wrong with `timeit.timeit("data.sort()", setup="data = make_data()", number=100)`?** The first run sorts
   the data in place, so the other 99 sort an already-sorted list, which Timsort does in \( O(n) \). Time
   `sorted(data)` or copy the list in the timed statement and subtract the copying cost, or build a fresh copy per run
   with a manual loop.
4. **Why use `time.perf_counter` instead of `time.time`?** `perf_counter` is monotonic and high resolution;
   `time.time` follows the system clock, which can jump forwards or backwards.

## Mini Assignment

1. Time `x in nums` for a list and `x in s` for a set at sizes 10,000, 20,000, 40,000 and 80,000, with `x` absent.
   Compute the doubling ratios for each and explain them.
2. Write `quadratic_sum(n)` (a double loop) and `formula_sum(n)` (one line with \( n(n-1)/2 \)). Use `loglog_slope` on
   their times at five sizes. Which exponents do you get?
3. Time `data.sort()` on the same list five times in a row and print each time. Then repeat with a fresh copy per run.
   Explain the difference.
4. Use `python -m cProfile` on a program from an earlier lesson. Which function takes the most cumulative time?

## Summary

- Measure intervals with `time.perf_counter()`, and repeat measurements with `timeit.repeat` or a loop.
- Report the **minimum** of the repeats: noise only adds time. The median shows a typical run.
- Keep set-up out of the timed region, and give code that changes its input a fresh copy every run.
- Doubling the input multiplies a \( c\,n^k \) cost by \( 2^k \): ratios near 1, 2 and 4 mean constant, linear and
  quadratic.
- A least-squares slope on a log-log scale estimates the exponent from many sizes.
- Count operations for exact, machine-independent evidence; time the code to learn how fast it really is.

## Further Reading

- The Python documentation, *timeit: Measure execution time of small code snippets*, including its command-line
  interface.
- The Python documentation, *time.perf_counter* and *time.get_clock_info*.
- The Python documentation, *The Python Profilers* (`cProfile` and `pstats`).
- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Section 1.4 (analysis of algorithms, including the
  doubling ratio experiment).
- Jon Bentley, *Programming Pearls*, 2nd edition, Column 7 (the back of the envelope) and Column 8 (algorithm
  design techniques with measured running times).
