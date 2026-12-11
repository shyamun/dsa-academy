"""Sample programs for the Python Playground (all runnable as-is)."""

SAMPLES = [
    ("Basics", "Hello, names and f-strings", '''name = "Ada"
year = 1815
print(f"Hello, {name}! You were born {2026 - year} years ago.")
print(type(name), type(year))
'''),
    ("Basics", "Aliasing vs copying", '''a = [1, 2, 3]
b = a            # alias
c = a.copy()     # copy
a.append(4)
print("a:", a)
print("b:", b, "(same object:", b is a, ")")
print("c:", c, "(same object:", c is a, ")")
'''),
    ("Basics", "Loops, enumerate and zip", '''fruits = ["apple", "banana", "cherry"]
prices = [1.2, 0.5, 3.0]
for i, (fruit, price) in enumerate(zip(fruits, prices), start=1):
    print(f"{i}. {fruit:<7} ₹{price:.2f}")
total = sum(prices)
print("Total:", total)
'''),
    ("Basics", "Reading input", '''# Type a value in the "stdin" box above the console before running.
line = input("Enter numbers separated by spaces: ")
nums = [float(x) for x in line.split()] or [0.0]
print("mean =", sum(nums) / len(nums))
'''),
    ("Data structures", "Dictionaries and Counter", '''from collections import Counter, defaultdict
text = "the quick brown fox jumps over the lazy dog the end"
counts = Counter(text.split())
print(counts.most_common(3))
by_letter = defaultdict(list)
for word in text.split():
    by_letter[word[0]].append(word)
print(dict(by_letter))
'''),
    ("Data structures", "Comprehensions", '''squares = [n * n for n in range(10)]
evens = [n for n in squares if n % 2 == 0]
lengths = {w: len(w) for w in ["neural", "network", "ai"]}
pairs = {(x, y) for x in range(3) for y in range(3) if x < y}
print(squares, evens, lengths, sorted(pairs), sep="\\n")
'''),
    ("Functions", "Recursion vs memoisation", '''import time
from functools import lru_cache

def fib_slow(n):
    return n if n < 2 else fib_slow(n - 1) + fib_slow(n - 2)

@lru_cache(maxsize=None)
def fib_fast(n):
    return n if n < 2 else fib_fast(n - 1) + fib_fast(n - 2)

for f in (fib_slow, fib_fast):
    t = time.perf_counter()
    value = f(27)
    print(f"{f.__name__}(27) = {value} in {1000 * (time.perf_counter() - t):.1f} ms")
'''),
    ("Functions", "Closures and decorators", '''import functools, time

def timed(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {1e3 * (time.perf_counter() - start):.2f} ms")
        return result
    return wrapper

@timed
def slow_sum(n):
    return sum(i * i for i in range(n))

print(slow_sum(200_000))
'''),
    ("Functions", "Generators", '''def countdown(n):
    while n > 0:
        yield n
        n -= 1

gen = countdown(3)
print(next(gen), next(gen), next(gen))
print(list(countdown(5)))
print(sum(x * x for x in range(1_000_000)))   # lazy: no big list is built
'''),
    ("OOP", "Classes, inheritance and dunder methods", '''class Animal:
    def __init__(self, name):
        self.name = name
    def speak(self):
        return "..."
    def __repr__(self):
        return f"{type(self).__name__}({self.name!r})"

class Dog(Animal):
    def speak(self):
        return "Woof"

class Cat(Animal):
    def speak(self):
        return "Meow"

for pet in [Dog("Rex"), Cat("Tom")]:
    print(pet, "says", pet.speak())
print(Dog.__mro__)
'''),
    ("OOP", "Dataclasses", '''from dataclasses import dataclass, field

@dataclass(order=True)
class Experiment:
    accuracy: float
    name: str = field(compare=False)
    params: dict = field(default_factory=dict, compare=False)

runs = [Experiment(0.91, "rf"), Experiment(0.87, "logreg"), Experiment(0.94, "xgb")]
print(max(runs))
print(sorted(runs, reverse=True))
'''),
    ("Errors & files", "Exceptions and context managers", '''from pathlib import Path

path = Path("notes.txt")            # created in the run's temporary folder
with path.open("w", encoding="utf-8") as fh:
    fh.write("line 1\\nline 2\\n")

try:
    with path.open(encoding="utf-8") as fh:
        print(fh.read().splitlines())
    int("not a number")
except ValueError as exc:
    print("Caught:", exc)
finally:
    print("finally always runs")
'''),
    ("Errors & files", "JSON round trip", '''import json
record = {"model": "ridge", "alpha": 0.5, "features": ["x1", "x2"], "metrics": {"r2": 0.83}}
text = json.dumps(record, indent=2, sort_keys=True)
print(text)
print(json.loads(text) == record)
'''),
    ("Plots", "Matplotlib figure (shown below the console)", '''import numpy as np
import matplotlib.pyplot as plt

x = np.linspace(-4, 4, 300)
plt.plot(x, 1 / (1 + np.exp(-x)), label="sigmoid")
plt.plot(x, np.tanh(x), label="tanh")
plt.legend(); plt.grid(alpha=0.3); plt.title("Activation functions")
plt.show()
'''),
    ("Concurrency", "Threads vs processes (CPU-bound)", '''import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

def work(n):
    return sum(i * i for i in range(n))

if __name__ == "__main__":
    jobs = [2_000_000] * 4
    for pool in (ThreadPoolExecutor, ProcessPoolExecutor):
        t = time.perf_counter()
        with pool(max_workers=4) as ex:
            list(ex.map(work, jobs))
        print(f"{pool.__name__}: {time.perf_counter() - t:.2f} s")
'''),
    ("Concurrency", "asyncio", '''import asyncio, time

async def fetch(i, delay):
    await asyncio.sleep(delay)      # stands in for a network call
    return f"result {i}"

async def main():
    start = time.perf_counter()
    results = await asyncio.gather(*(fetch(i, 0.5) for i in range(5)))
    print(results, f"in {time.perf_counter() - start:.2f} s (concurrently, not 2.5 s)")

asyncio.run(main())
'''),
]
