---
title: Counting and Combinatorics
level: intermediate
minutes: 55
runtime: 0
prerequisites: foundations.math_for_dsa.modular_arithmetic, foundations.math_for_dsa.bit_manipulation
visualizations:
exercises: dsa.comb.arrangements, dsa.comb.binomials, dsa.comb.count_divisible
---

## Learning Objectives

By the end of this lesson you will be able to:

- Count with the rule of product and the rule of sum.
- Tell permutations from combinations, and compute \( P(n, k) \), \( \binom{n}{k} \) and the arrangements of a word
  with repeated letters.
- Build Pascal's triangle, and compute \( \binom{n}{k} \) modulo a prime for many queries with factorials and
  inverse factorials.
- Use stars and bars, inclusion-exclusion, derangements and Catalan numbers on standard problems.
- Size a search space before writing the search, and decide whether brute force can finish.

## Prerequisites

- [Modular Arithmetic](topic:foundations.math_for_dsa.modular_arithmetic): reducing as you go, and inverses by
  Fermat's little theorem.
- [Bit Manipulation](topic:foundations.math_for_dsa.bit_manipulation): subsets as bitmasks.
- Factorials, and Python's `math` module.

## Introduction

Combinatorics is the maths of counting without listing. How many 4-digit PINs have no repeated digit? You could
write them all out, or you could reason: 10 choices for the first digit, 9 for the second, 8 and then 7, so
\( 10 \cdot 9 \cdot 8 \cdot 7 = 5040 \).

Counting matters in algorithms for two reasons. Some problems ask for a count directly: the number of paths in a
grid, of ways to split a sum, of valid bracket strings. And every brute-force search walks through some set of
candidates, so the size of that set tells you, before you write a line, whether the search can finish.

## Why This Concept Exists

Listing is exponential. There are \( 2^{40} \), about \( 1.1 \times 10^{12} \), subsets of 40 items, and
\( 13! \), over 6 billion, orderings of 13. A program that lists them cannot finish, but a formula gives the count
in a few operations.

The same formulas size the search. "Try every ordering of the cities" is fine for 10 cities (3,628,800 orderings) and
hopeless for 13. Knowing \( \binom{n}{k} \), \( n! \) and \( 2^n \) for typical sizes is how you choose between brute
force, pruning and dynamic programming. Interview and contest problems also ask for counts "modulo
\( 10^9 + 7 \)", which needs the modular tools from the previous lessons.

## Detailed Explanation

### Two rules

- **Rule of product.** If a choice is made in steps, with \( a \) options for the first step and \( b \) for the
  second whatever the first was, there are \( a \cdot b \) outcomes. 4 shirts, 3 trousers and 2 pairs of shoes give
  \( 4 \cdot 3 \cdot 2 = 24 \) outfits.
- **Rule of sum.** If the outcomes split into separate cases, add the cases. Passwords of 1 to 3 letters number
  \( 26 + 26^2 + 26^3 = 18278 \).

### Permutations and combinations

A **permutation** of \( k \) items from \( n \) is an ordered choice: \( P(n, k) = n(n-1)\cdots(n-k+1) \), which is
`math.perm(n, k)`. A **combination** is an unordered choice. Each combination of \( k \) items can be ordered in
\( k! \) ways, so

$$ \binom{n}{k} = \frac{P(n, k)}{k!} = \frac{n!}{k!\,(n-k)!} $$

which is `math.comb(n, k)`. \( P(6, 3) = 120 \) and \( \binom{6}{3} = 20 \).

**Repeated items.** The arrangements of a word with letter counts \( c_1, c_2, \dots \) number
\( n! / (c_1!\,c_2!\cdots) \): MISSISSIPPI has \( 11! / (4!\,4!\,2!) = 34650 \). Swapping equal letters does not
make a new word, so each word was counted once for every way of swapping them.

### Pascal's triangle

Choose \( k \) of \( n \) items and look at the last item: either it is chosen, and \( k - 1 \) more come from the
other \( n - 1 \), or it is not, and all \( k \) do:

$$ \binom{n}{k} = \binom{n-1}{k-1} + \binom{n-1}{k} $$

Writing the values in rows gives Pascal's triangle. Each row adds up to \( 2^n \), the number of subsets.

### Computing \( \binom{n}{k} \)

`math.comb` is exact and fast for one value. By hand, multiply and divide in turn:
`result = result * (n - k + i) // i` for \( i = 1, \dots, k \). The running value is always \( \binom{n-k+i}{i} \),
an integer, so the division is exact, and the numbers stay far smaller than \( n! \).

**Modulo a prime \( p \), for many queries.** Build `fact[i]` \( = i! \bmod p \) up to the largest \( n \). Then
`inv_fact[N] = pow(fact[N], p - 2, p)` by Fermat, and going down, `inv_fact[i - 1] = inv_fact[i] * i % p`, because
\( 1/(i-1)! = i / i! \). Each query is then

$$ \binom{n}{k} \equiv \mathrm{fact}[n] \cdot \mathrm{invfact}[k] \cdot \mathrm{invfact}[n-k] \ (\mathrm{mod}\ p) $$

\( O(N) \) to prepare and \( O(1) \) per query.

### Standard counts

- **Grid paths.** A path from one corner of an \( a \times b \) grid to the opposite corner, moving only right and
  down, makes \( a + b \) steps, of which \( a \) go down. There are \( \binom{a+b}{a} \) paths.
- **Stars and bars.** Giving \( n \) identical items to \( k \) people is placing \( k - 1 \) dividers among \( n \)
  items: \( \binom{n+k-1}{k-1} \) ways. If everyone must get at least one, hand out one each first:
  \( \binom{n-1}{k-1} \).
- **Inclusion-exclusion.** \( |A \cup B| = |A| + |B| - |A \cap B| \), and for more sets, add the single sets,
  subtract the pairs, add the triples and so on.
- **Derangements**, orderings where nothing stays in its place, satisfy \( D_n = (n-1)(D_{n-1} + D_{n-2}) \). About
  \( 1/e \) of all orderings are derangements.
- **Catalan numbers** \( C_n = \binom{2n}{n} / (n+1) \) count balanced strings of \( n \) bracket pairs, binary trees
  with \( n \) nodes, and many other shapes: 1, 1, 2, 5, 14, 42, 132, …

### Sizing a search space

| Search | Count | Largest \( n \) for about \( 10^7 \) steps |
|---|---|---|
| All subsets | \( 2^n \) | about 23 |
| All orderings | \( n! \) | about 10 |
| Subsets of size \( k \) | \( \binom{n}{k} \) | depends on \( k \): \( \binom{50}{5} \) is about 2 million |

A Python loop does roughly \( 10^7 \) simple steps in a few seconds, so a search space far above that needs pruning,
a smarter formula or dynamic programming.

## Intuition

Counting is building. To count outfits, imagine making one: pick a shirt, then trousers, then shoes, and multiply the
choices at each step. To count unordered choices, count ordered ones and then divide by how many times you counted
each.

Pascal's rule is a decision about one item: in or out. Stars and bars turns sharing out sweets into choosing where to
put the dividers in a row of sweets. Inclusion-exclusion corrects a sum that counted the overlaps too often, then
corrects the correction.

## Mathematical Foundation

Factorials and the falling product:

$$ n! = 1 \cdot 2 \cdots n, \quad 0! = 1, \quad P(n, k) = \frac{n!}{(n-k)!} $$

The binomial theorem explains the name binomial coefficient:

$$ (x + y)^n = \sum_{k=0}^{n} \binom{n}{k} x^k y^{n-k} $$

Setting \( x = y = 1 \) gives \( \sum_k \binom{n}{k} = 2^n \), the row sums of Pascal's triangle. Symmetry:
\( \binom{n}{k} = \binom{n}{n-k} \), so compute with the smaller of \( k \) and \( n - k \).

Inclusion-exclusion for sets \( A_1, \dots, A_m \):

$$ \left| \bigcup_i A_i \right| = \sum_{\emptyset \ne S \subseteq \{1..m\}} (-1)^{|S|+1} \left| \bigcap_{i \in S} A_i \right| $$

## Mathematical Derivation

**Why \( \binom{n}{k} = n! / (k!\,(n-k)!) \).** List all \( n! \) orderings of the \( n \) items and take the first
\( k \) as the chosen set. Each set appears once for every ordering of its \( k \) items and every ordering of the
other \( n - k \), that is \( k!\,(n-k)! \) times.

**Why inclusion-exclusion counts each element once.** An element in exactly \( j \ge 1 \) of the sets appears in
\( \binom{j}{1} \) single terms, \( \binom{j}{2} \) pair terms, and so on, so it is counted

$$ \binom{j}{1} - \binom{j}{2} + \binom{j}{3} - \cdots = 1 - (1 - 1)^j = 1 $$

times, by the binomial theorem with \( x = -1 \), \( y = 1 \).

**Multiples of several numbers.** The numbers up to \( n \) divisible by every \( d \) in a set \( S \) are the
multiples of \( \mathrm{lcm}(S) \), so there are \( \lfloor n / \mathrm{lcm}(S) \rfloor \) of them. The lcm equals the
product only when the numbers share no factor: multiples of 4 and 6 are the multiples of 12, not 24.

**Stars and bars.** A row of \( n \) stars and \( k - 1 \) bars has \( n + k - 1 \) positions, and choosing which
\( k - 1 \) are bars fixes how many stars fall between them: \( \binom{n+k-1}{k-1} \).

**Derangements.** In a derangement of \( 1..n \), item \( n \) goes to some position \( i \ne n \): \( n - 1 \)
choices. Either item \( i \) goes to position \( n \), a swap, leaving a derangement of the other \( n - 2 \), or it
does not, which behaves like a derangement of \( n - 1 \) items. So \( D_n = (n-1)(D_{n-1} + D_{n-2}) \), with
\( D_0 = 1 \) and \( D_1 = 0 \).

**Inverse factorials going down.** \( (i-1)!^{-1} = i \cdot i!^{-1} \) modulo \( p \), so one `pow` for the largest
factorial gives every other inverse with one multiplication each.

## Diagrams

Pascal's triangle, rows 0 to 4. Each entry is the sum of the two above it:

```text
            1
          1   1
        1   2   1
      1   3   3   1
    1   4   6   4   1        <- C(4, 2) = 6 = 3 + 3
```

Stars and bars for 5 sweets and 3 children: each picture is one way to share them out.

```text
* * | * | * *      ->  2, 1, 2
| * * * * * |      ->  0, 5, 0
* * * * | | *      ->  4, 0, 1        7 positions, choose where the 2 bars go: C(7, 2) = 21 ways
```

Paths in a 2 x 2 grid: every path is 2 rights (R) and 2 downs (D) in some order.

```text
RRDD  RDRD  RDDR  DRRD  DRDR  DDRR     ->  C(4, 2) = 6 paths
```

## Python Implementation

The program counts with the two rules, checks the permutation and combination formulas against
`itertools`, builds Pascal's triangle, computes \( \binom{n}{k} \) exactly and modulo a prime, counts grid paths,
shares out sweets with stars and bars, applies inclusion-exclusion, counts derangements and Catalan numbers by
formula and by brute force, and sizes six search spaces. Every number is computed by the code.

```python
import math
from itertools import combinations, permutations, product

# 1. The rule of product and the rule of sum.
shirts, trousers, shoes = 4, 3, 2
print("outfits by the rule of product:", shirts * trousers * shoes,
      "| listed:", len(list(product(range(shirts), range(trousers), range(shoes)))))
print("4-digit PINs:", 10 ** 4, "| PINs with all digits different:", 10 * 9 * 8 * 7)
print("passwords of length 1 to 3 over 26 letters (rule of sum):", sum(26 ** k for k in (1, 2, 3)))

# 2. Permutations and combinations, counted three ways.
n, k = 6, 3
print(f"P({n}, {k}) = {math.perm(n, k)}, listed: {len(list(permutations(range(n), k)))}, "
      f"formula n!/(n-k)! = {math.factorial(n) // math.factorial(n - k)}")
print(f"C({n}, {k}) = {math.comb(n, k)}, listed: {len(list(combinations(range(n), k)))}, "
      f"P/k! = {math.perm(n, k) // math.factorial(k)}")
print("arrangements of MISSISSIPPI:", math.factorial(11) // (math.factorial(4) * math.factorial(4) * math.factorial(2)),
      "| by brute force over a smaller word, AABB:", len(set(permutations("AABB"))),
      "=", math.factorial(4) // (math.factorial(2) * math.factorial(2)))

# 3. Pascal's triangle from C(n, k) = C(n-1, k-1) + C(n-1, k).
rows = [[1]]
for i in range(1, 7):
    prev = rows[-1]
    rows.append([1] + [prev[j - 1] + prev[j] for j in range(1, i)] + [1])
for r in rows:
    print(" ".join(f"{v:2}" for v in r).center(40).rstrip())
assert all(rows[i][j] == math.comb(i, j) for i in range(7) for j in range(i + 1))
print("row sums:", [sum(r) for r in rows], "= powers of two")

# 4. Computing C(n, k) without huge factorials: multiply and divide in turn.
def comb_mul(n, k):
    k = min(k, n - k)
    result = 1
    for i in range(1, k + 1):
        result = result * (n - k + i) // i   # exact: the running value is C(n - k + i, i)
    return result

print("C(100, 50) =", comb_mul(100, 50), "| math.comb agrees:", comb_mul(100, 50) == math.comb(100, 50))
print("digits of 100!:", len(str(math.factorial(100))), "| digits of C(100, 50):", len(str(math.comb(100, 50))))

# 5. C(n, k) modulo a prime: factorials and inverse factorials, O(N) once, O(1) per query.
MOD = 10**9 + 7
N = 10**6
fact = [1] * (N + 1)
for i in range(1, N + 1):
    fact[i] = fact[i - 1] * i % MOD
inv_fact = [1] * (N + 1)
inv_fact[N] = pow(fact[N], MOD - 2, MOD)
for i in range(N, 0, -1):
    inv_fact[i - 1] = inv_fact[i] * i % MOD

def comb_mod(n, k):
    if k < 0 or k > n:
        return 0
    return fact[n] * inv_fact[k] % MOD * inv_fact[n - k] % MOD

print("C(10^6, 5 * 10^5) mod 10^9+7 =", comb_mod(N, N // 2))
print("C(1000, 300) mod p agrees with math.comb:", comb_mod(1000, 300) == math.comb(1000, 300) % MOD)
print("C(5, 7) =", comb_mod(5, 7))

# 6. Grid paths: a monotone path in an a x b grid picks which a of the a + b steps go right.
def grid_paths_dp(a, b):
    row = [1] * (b + 1)
    for _ in range(a):
        for j in range(1, b + 1):
            row[j] += row[j - 1]
    return row[b]

for a, b in ((2, 2), (3, 7), (16, 16)):
    print(f"paths in a {a} x {b} grid: C({a + b}, {a}) = {math.comb(a + b, a)}, DP = {grid_paths_dp(a, b)}")

# 7. Stars and bars: ways to give n identical sweets to k children.
def stars_and_bars_brute(n, k):
    return sum(1 for split in product(range(n + 1), repeat=k) if sum(split) == n)

print("10 sweets for 3 children: C(12, 2) =", math.comb(12, 2), "| brute force:", stars_and_bars_brute(10, 3))
print("each child at least one: C(9, 2) =", math.comb(9, 2),
      "| brute force:", sum(1 for s in product(range(1, 11), repeat=3) if sum(s) == 10))

# 8. Inclusion-exclusion: numbers up to 1000 divisible by 2, 3 or 5.
direct = sum(1 for x in range(1, 1001) if x % 2 == 0 or x % 3 == 0 or x % 5 == 0)
ie = (1000 // 2 + 1000 // 3 + 1000 // 5 - 1000 // 6 - 1000 // 10 - 1000 // 15 + 1000 // 30)
print("1..1000 divisible by 2, 3 or 5: inclusion-exclusion", ie, "| direct count", direct)

# 9. Derangements: nobody gets their own hat.
def derangements(n):
    d = [1, 0]
    for i in range(2, n + 1):
        d.append((i - 1) * (d[i - 1] + d[i - 2]))
    return d[n]

brute = sum(1 for p in permutations(range(6)) if all(p[i] != i for i in range(6)))
print("derangements of 6:", derangements(6), "| brute force:", brute,
      f"| share of all permutations: {derangements(6) / math.factorial(6):.4f}, 1/e = {1 / math.e:.4f}")

# 10. Catalan numbers: balanced bracket strings.
def balanced(n):
    count = 0
    for s in product("()", repeat=2 * n):
        depth = 0
        for c in s:
            depth += 1 if c == "(" else -1
            if depth < 0:
                break
        else:
            count += depth == 0
    return count

print("Catalan C(2n, n)/(n+1) for n = 0..10:", [math.comb(2 * n, n) // (n + 1) for n in range(11)])
print("balanced strings of 6 pairs by brute force:", balanced(6))

# 11. Sizing a search space before you write the search.
budget = 10**7     # a rough count of simple steps a Python loop does in a few seconds
for name, size in (("all subsets of 20 items", 2**20), ("all subsets of 40 items", 2**40),
                   ("orderings of 10 items", math.factorial(10)), ("orderings of 13 items", math.factorial(13)),
                   ("choose 5 of 50 items", math.comb(50, 5)), ("choose 25 of 50 items", math.comb(50, 25))):
    print(f"{name:26} {size:>20,}  {'fits' if size <= budget else 'too many'} for a budget of 10^7 steps")

# 12. Numbers used in the examples and questions.
print("committee of 3 from 10:", math.comb(10, 3), "| president, secretary, treasurer:", math.perm(10, 3))
print("5 sweets for 3 children:", math.comb(7, 2), "| 12 tasks for 3 workers:", 3 ** 12,
      "| 25 tasks:", f"{3 ** 25:.2e}", "| 12! =", math.factorial(12))
n = 10**18
print("up to 10^18 divisible by 4 or 6:", n // 4 + n // 6 - n // 12, "| up to 100:", 100 // 4 + 100 // 6 - 100 // 12,
      "| multiples of 12 and of 24 up to 100:", 100 // 12, 100 // 24)
print("numbers up to 1000 coprime to 30:", 1000 - ie, "| direct:", sum(1 for x in range(1, 1001) if math.gcd(x, 30) == 1))
```

Output of this program:

```text
outfits by the rule of product: 24 | listed: 24
4-digit PINs: 10000 | PINs with all digits different: 5040
passwords of length 1 to 3 over 26 letters (rule of sum): 18278
P(6, 3) = 120, listed: 120, formula n!/(n-k)! = 120
C(6, 3) = 20, listed: 20, P/k! = 20
arrangements of MISSISSIPPI: 34650 | by brute force over a smaller word, AABB: 6 = 6
                    1
                  1  1
                 1  2  1
               1  3  3  1
              1  4  6  4  1
            1  5 10 10  5  1
           1  6 15 20 15  6  1
row sums: [1, 2, 4, 8, 16, 32, 64] = powers of two
C(100, 50) = 100891344545564193334812497256 | math.comb agrees: True
digits of 100!: 158 | digits of C(100, 50): 30
C(10^6, 5 * 10^5) mod 10^9+7 = 996692777
C(1000, 300) mod p agrees with math.comb: True
C(5, 7) = 0
paths in a 2 x 2 grid: C(4, 2) = 6, DP = 6
paths in a 3 x 7 grid: C(10, 3) = 120, DP = 120
paths in a 16 x 16 grid: C(32, 16) = 601080390, DP = 601080390
10 sweets for 3 children: C(12, 2) = 66 | brute force: 66
each child at least one: C(9, 2) = 36 | brute force: 36
1..1000 divisible by 2, 3 or 5: inclusion-exclusion 734 | direct count 734
derangements of 6: 265 | brute force: 265 | share of all permutations: 0.3681, 1/e = 0.3679
Catalan C(2n, n)/(n+1) for n = 0..10: [1, 1, 2, 5, 14, 42, 132, 429, 1430, 4862, 16796]
balanced strings of 6 pairs by brute force: 132
all subsets of 20 items               1,048,576  fits for a budget of 10^7 steps
all subsets of 40 items       1,099,511,627,776  too many for a budget of 10^7 steps
orderings of 10 items                 3,628,800  fits for a budget of 10^7 steps
orderings of 13 items             6,227,020,800  too many for a budget of 10^7 steps
choose 5 of 50 items                  2,118,760  fits for a budget of 10^7 steps
choose 25 of 50 items       126,410,606,437,752  too many for a budget of 10^7 steps
committee of 3 from 10: 120 | president, secretary, treasurer: 720
5 sweets for 3 children: 21 | 12 tasks for 3 workers: 531441 | 25 tasks: 8.47e+11 | 12! = 479001600
up to 10^18 divisible by 4 or 6: 333333333333333333 | up to 100: 33 | multiples of 12 and of 24 up to 100: 8 4
numbers up to 1000 coprime to 30: 266 | direct: 266
```

## Step-by-Step Code Explanation

1. **The two rules.** 4 shirts, 3 trousers and 2 pairs of shoes give 24 outfits, and `itertools.product` lists 24.
   PINs number 10000, and 5040 have four different digits. Passwords of 1 to 3 letters number 18278.
2. **Permutations and combinations.** \( P(6, 3) = 120 \) and \( \binom{6}{3} = 20 \), each confirmed by listing
   with `itertools` and by the factorial formula. MISSISSIPPI has 34650 arrangements. For the smaller word AABB the
   formula gives 6, the same as the number of distinct orderings found by brute force.
3. **Pascal's triangle** is built row by row from the sum rule, and the `assert` checks every entry against
   `math.comb`. The row sums are 1, 2, 4, …, 64.
4. **`comb_mul`** multiplies and divides in turn and agrees with `math.comb` on \( \binom{100}{50} \), a 30-digit
   number. \( 100! \) itself has 158 digits.
5. **Modulo a prime.** The tables up to \( 10^6 \) give \( \binom{10^6}{5 \cdot 10^5} \bmod (10^9 + 7) = 996692777 \).
   \( \binom{1000}{300} \) agrees with `math.comb` reduced, and \( \binom{5}{7} \) is 0.
6. **Grid paths.** The formula and a row-by-row count agree: 6 paths in a 2 x 2 grid, 120 in 3 x 7 and 601080390 in
   16 x 16.
7. **Stars and bars.** 10 sweets for 3 children: 66 ways, and 36 if each child gets at least one, both confirmed by
   brute force.
8. **Inclusion-exclusion** counts 734 numbers from 1 to 1000 divisible by 2, 3 or 5, the same as checking each one.
9. **Derangements.** The recurrence gives 265 for 6 items, the same as brute force. That is 0.3681 of all 720
   orderings, close to \( 1/e \approx 0.3679 \).
10. **Catalan numbers** for \( n = 0 \) to 10 run 1, 1, 2, 5, 14, …, 16796, and brute force over all bracket strings
    of 6 pairs finds 132.
11. **Search sizes.** All subsets of 20 items (1,048,576), all orderings of 10 (3,628,800) and the 5-item subsets of
    50 (2,118,760) fit a budget of \( 10^7 \) steps. 40 items, 13 orderings and the 25-item subsets of 50 do not.
12. **Numbers for the examples.** A committee of 3 from 10 is 120 choices and three named roles are 720. 5 sweets for
    3 children share out 21 ways. 12 tasks for 3 workers give 531441 assignments and 25 tasks about
    \( 8.47 \times 10^{11} \); \( 12! = 479001600 \). Up to \( 10^{18} \), 333333333333333333 numbers are
    divisible by 4 or 6, and up to 100 there are 33, using the 8 multiples of 12 (not the 4 multiples of 24). 266
    numbers up to 1000 are coprime to 30.

## Practical Examples

**Example 1: is brute force possible?** "Assign 12 tasks to 3 workers and minimise the latest finish." Each task has
3 choices, so there are \( 3^{12} = 531441 \) assignments: brute force is fine. With 25 tasks there are about
\( 8.47 \times 10^{11} \), so you need pruning or dynamic programming.

**Example 2: count lattice paths modulo \( 10^9 + 7 \).** For a \( 10^5 \times 10^5 \) grid, the answer is
\( \binom{2 \cdot 10^5}{10^5} \bmod p \) from the factorial tables, with no grid in memory.

**Example 3: how many handshakes?** \( n \) people each shake hands once with everyone else:
\( \binom{n}{2} = n(n-1)/2 \). This is also the number of pairs a double loop `for i ... for j in range(i + 1, n)`
visits.

**Example 4: numbers coprime to 30 below 1000.** Inclusion-exclusion over the primes 2, 3 and 5 counts the numbers
divisible by at least one: 734 up to 1000. The other 266 are coprime to 30.

## Real-World Applications

- **Probability.** The chance of a poker hand, a lottery win or a hash collision is a count of good outcomes divided
  by a count of all outcomes. The birthday problem compares \( 365^n \) with \( P(365, n) \).
- **Capacity planning.** The number of distinct keys, IDs or passwords of a given form tells you whether a scheme is
  large enough, or whether brute-force guessing is a threat.
- **Testing.** Pairwise testing picks configurations so that every pair of options appears together, far fewer than
  all combinations.
- **Algorithms.** Counting gives the running time of brute force, the number of states in dynamic programming, and
  the size of the answer for problems that ask you to list subsets or permutations, as in
  [Subsets, Permutations and Combinations](topic:algorithm_design.backtracking.subsets_permutations).

## Common Mistakes

1. **Confusing order.** A committee of 3 from 10 is \( \binom{10}{3} = 120 \); a president, secretary and treasurer is
   \( P(10, 3) = 720 \). Ask whether swapping two chosen items gives a different outcome.
2. **Using `/` for exact counts.** `math.factorial(n) / math.factorial(k)` is a float and loses digits beyond about
   \( 2^{53} \). Use `//` or `math.comb`.
3. **Dividing remainders.** Modulo \( p \), `fact[n] // (fact[k] * fact[n - k])` is wrong because the factorials have
   been reduced. Multiply by inverse factorials.
4. **Forgetting edge cases.** \( \binom{n}{k} = 0 \) for \( k > n \) or \( k < 0 \), and \( 0! = 1 \), so
   \( \binom{n}{0} = \binom{n}{n} = 1 \).
5. **Multiplying where the lcm is needed.** Multiples of 4 and 6 up to 100 number 8 (multiples of 12), not 4
   (multiples of 24).
6. **Double counting.** Adding the multiples of 2 and of 3 counts the multiples of 6 twice. Subtract the overlap.

## Limitations

- **Formulas need structure.** Counting paths in a grid with blocked cells, or subsets with a given sum, has no
  closed formula. Use dynamic programming, which counts by building on smaller cases.
- **Inclusion-exclusion over \( m \) sets has \( 2^m - 1 \) terms**, so it suits up to about 20 sets.
- **Modulo a prime only.** Inverse factorials need a prime modulus larger than \( n \). Modulo a composite number, or
  a small prime, use other methods such as Lucas' theorem or Pascal's triangle itself.
- **Exact values grow fast.** \( \binom{100}{50} \) has 30 digits. Python handles that, but other languages need big
  integers or a modulus.

## Comparison with Related Concepts

| Need | Method | Cost |
|---|---|---|
| One exact \( \binom{n}{k} \) | `math.comb`, or multiply and divide in turn | \( O(k) \) big-number steps |
| Many \( \binom{n}{k} \bmod p \) | factorial and inverse factorial tables | \( O(N) \) once, \( O(1) \) per query |
| All \( \binom{i}{j} \) up to \( n \), any modulus | Pascal's triangle | \( O(n^2) \) |
| Count with obstacles or constraints | dynamic programming | depends on the states |
| List the items themselves | `itertools` or backtracking | proportional to the count |

**Counting and listing.** Listing costs at least as much as the count; counting can cost almost nothing. Use
counting to decide whether listing is feasible. **Pascal's triangle and dynamic programming.** The triangle is the
simplest counting DP: each value is built from two smaller ones, the same way grid paths with obstacles are counted.

## Interview Questions

1. **How many paths go from the top-left to the bottom-right of an \( m \times n \) grid, moving right or down?**
   \( \binom{m+n}{m} \): choose which of the \( m + n \) moves go down. For a 3 x 7 grid, 120.
2. **Compute \( \binom{n}{k} \bmod 10^9 + 7 \) for \( 10^5 \) queries with \( n \le 10^6 \).** Precompute factorials
   and inverse factorials once, using `pow(fact[N], p - 2, p)` and the downward recurrence, then answer each query
   with three look-ups.
3. **Why is \( \binom{n}{k} \) an integer although its formula divides?** It counts something. Also, multiplying and
   dividing in turn keeps an integer \( \binom{n-k+i}{i} \) at every step.
4. **How many numbers up to \( 10^{18} \) are divisible by 4 or 6?** Inclusion-exclusion with the lcm:
   \( \lfloor n/4 \rfloor + \lfloor n/6 \rfloor - \lfloor n/12 \rfloor = 333333333333333333 \), about a third.
5. **Is brute force over all orderings of 12 items feasible?** \( 12! = 479001600 \), about \( 5 \times 10^8 \): too
   many for Python in seconds, possible in a fast language in a few seconds. Look for pruning or a DP over subsets.

## Mini Assignment

1. Write `comb_row(n)` that returns row \( n \) of Pascal's triangle using only the previous entry in the same row,
   \( \binom{n}{k+1} = \binom{n}{k} \cdot (n-k) / (k+1) \), and check it against `math.comb` for \( n \le 30 \).
2. Count the numbers up to \( 10^9 \) that are coprime to 2310 (the product of the primes up to 11) with
   inclusion-exclusion, then check a smaller case by brute force.
3. Use stars and bars to count the solutions of \( a + b + c + d = 20 \) with each variable at least 2, and check it
   with four nested loops.
4. Count the grid paths in a 10 x 10 grid with one blocked cell at (5, 5) in two ways: with a DP over the grid, and as
   all paths minus the paths through the blocked cell, \( \binom{20}{10} - \binom{10}{5}^2 \).

## Summary

- The rule of product multiplies the choices at each step; the rule of sum adds separate cases.
- \( P(n, k) = n!/(n-k)! \) counts ordered choices and \( \binom{n}{k} = n!/(k!\,(n-k)!) \) unordered ones. A word
  with repeated letters has \( n! / (c_1! c_2! \cdots) \) arrangements.
- Pascal's rule \( \binom{n}{k} = \binom{n-1}{k-1} + \binom{n-1}{k} \) builds the triangle, whose rows add up to
  \( 2^n \).
- For many \( \binom{n}{k} \bmod p \), precompute factorials and inverse factorials: \( O(N) \) once, \( O(1) \) per
  query.
- Grid paths, stars and bars, inclusion-exclusion, derangements and Catalan numbers cover most counting problems.
- Count the search space first: \( 2^n \), \( n! \) and \( \binom{n}{k} \) decide whether brute force can finish.

## Further Reading

- Ronald L. Graham, Donald E. Knuth and Oren Patashnik, *Concrete Mathematics*, 2nd edition, Chapter 5 (binomial
  coefficients).
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 3rd
  edition, Appendix C (counting and probability).
- Python documentation, [math.comb and math.perm](https://docs.python.org/3/library/math.html#math.comb).
