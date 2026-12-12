---
title: Bit Manipulation
level: intermediate
minutes: 50
runtime: 0
prerequisites: foundations.math_for_dsa.modular_arithmetic, foundations.complexity.time_complexity
visualizations:
exercises: dsa.bits.single_number, dsa.bits.hamming_total, dsa.bits.subset_sums
---

## Learning Objectives

By the end of this lesson you will be able to:

- Read and write numbers in binary with `bin`, `int(s, 2)`, `bit_length` and `bit_count`.
- Use `&`, `|`, `^`, `~`, `<<` and `>>`, including on negative numbers in Python.
- Test, set, clear and toggle one bit with a mask `1 << i`.
- Explain why `x & (x - 1)` clears the lowest set bit and `x & -x` keeps only it, and use them to test for a power
  of two and count set bits.
- Use XOR to cancel pairs, and use a number from 0 to \( 2^n - 1 \) as a set of up to \( n \) items.

## Prerequisites

- [Modular Arithmetic](topic:foundations.math_for_dsa.modular_arithmetic): `%`, `//` and powers of two.
- [Time Complexity](topic:foundations.complexity.time_complexity): counting steps, \( O(n) \) against \( O(2^n) \).
- Loops, lists and integer division in Python.

## Introduction

A computer stores every integer as a row of bits, each 0 or 1. The number 13 is `1101`: one 8, one 4, no 2 and one 1.
Bitwise operators work on all the bits of a number at once. `12 & 10` keeps the bits that are 1 in both numbers, so
`1100 & 1010` is `1000`, which is 8.

Each operator takes one step, however many bits are involved (for numbers that fit in a machine word). That makes
them a fast way to store a small set, to test a property such as "is this a power of two?", or to combine many
values so that pairs cancel. This lesson covers the operators, the handful of tricks that interviews and library code
use most, and bitmasks: numbers used as sets.

## Why This Concept Exists

Some problems are about sets of items: which of 12 tasks to pick, which cities a route has visited. A set of up to
\( n \) items can be stored as one number below \( 2^n \), where bit \( i \) says whether item \( i \) is in the set.
Then "add item \( i \)" is `mask | 1 << i`, and every subset of the items is one of the numbers 0 to \( 2^n - 1 \),
which a plain `for` loop visits.

Other problems hide a bit trick: finding the one value without a partner, checking for a power of two, counting the
positions where two numbers differ. A bitwise answer is often \( O(1) \) memory and a few operations per value, where
a general answer needs a dictionary or a sort. Hardware, file formats, network protocols and compression all store
flags and small fields packed into the bits of a number, so reading them needs the same operators.

## Detailed Explanation

### Binary in Python

`bin(13)` is `'0b1101'` and `int('1101', 2)` is 13. `x.bit_length()` is the number of bits needed, without leading
zeros, and `x.bit_count()` is the number of 1 bits (Python 3.10 and later; `bin(x).count("1")` works everywhere).
An f-string such as `f"{x:08b}"` shows `x` as 8 binary digits.

Bit \( i \) of \( x \) has the value \( 2^i \). Bit 0, the rightmost, is the **lowest** bit.

### The six operators

| Operator | Meaning | `12` (`1100`) and `10` (`1010`) |
|---|---|---|
| `a & b` | 1 where both are 1 | `1000` = 8 |
| `a | b` | 1 where either is 1 | `1110` = 14 |
| `a ^ b` | 1 where they differ (XOR) | `0110` = 6 |
| `~a` | flip every bit | `~12` = -13 |
| `a << k` | shift left, multiply by \( 2^k \) | `12 << 2` = 48 |
| `a >> k` | shift right, divide by \( 2^k \) rounding down | `12 >> 2` = 3 |

Precedence matters: `+` and `-` bind tighter than `<<` and `>>`, which bind tighter than `&`, then `^`, then `|`.
Comparisons such as `==` come after all of them, so `x & 1 == 0` means `(x & 1) == 0` in Python. C, C++ and Java
put `==` before `&`, which is a common bug when code is ported.

### Negative numbers

Python integers have no fixed width. A negative number behaves as if it had infinitely many 1 bits on the left, the
**two's complement** form. So `~x` is `-x - 1`, `-x` is `~x + 1`, and `>>` on a negative number rounds down like
`//`: `-13 >> 1` is -7. To see the low 8 bits of a negative number, mask it: `-5 & 0xFF` is 251, which is `11111011`.

### One bit at a time

A **mask** `1 << i` has only bit \( i \) set. With it:

- test bit \( i \): `(x >> i) & 1`, or `x & (1 << i) != 0`;
- set bit \( i \): `x | (1 << i)`;
- clear bit \( i \): `x & ~(1 << i)`;
- toggle bit \( i \): `x ^ (1 << i)`.

### The lowest set bit

Two expressions are worth knowing by heart:

- `x & (x - 1)` is \( x \) with its lowest 1 bit cleared. So a positive \( x \) is a power of two exactly when
  `x & (x - 1) == 0`.
- `x & -x` is the value of the lowest 1 bit alone. For 40 (`101000`) it is 8.

**Brian Kernighan's loop** counts set bits by clearing the lowest one until nothing is left. It runs once per set bit,
where a loop that shifts right runs once per bit position.

### XOR cancels pairs

XOR is associative and commutative, `a ^ a == 0` and `a ^ 0 == a`. So XORing a list in any order cancels every value
that appears an even number of times. What is left is the XOR of the values that appear an odd number of times: the
one value without a partner, or the one number missing from 0 to \( n \) when you XOR the list with 0 to \( n \).

### Bitmasks as sets

Number the items \( 0, \dots, n - 1 \). A mask is a set: `mask >> i & 1` says whether item \( i \) is in it. Union is
`|`, intersection is `&`, and the size is `mask.bit_count()`. `for mask in range(1 << n)` visits every subset once,
\( 2^n \) in all. That is the basis of brute force over subsets, and of
[Bitmask DP](topic:algorithm_design.advanced_dp.bitmask_dp), where a mask is the state.

Results for smaller subsets can be reused. The subset `mask` is the subset `mask ^ low` plus one item, where
`low = mask & -mask`. So the sums of all \( 2^n \) subsets take one addition each, not up to \( n \).

The **submasks** of a mask, the subsets of a subset, are visited by `sub = (sub - 1) & mask`, from `mask` down to 0.

## Intuition

Think of a number as a row of light switches. `|` turns switches on, `&` with a mask keeps only some of them, `^`
flips them, and the shifts slide the whole row along. A mask is a stencil laid over the row.

Subtracting 1 is a borrow: it turns the lowest 1 into 0 and every 0 to its right into 1. `x & (x - 1)` then wipes
out that whole changed tail. And XOR is a light switch pressed twice: pressing a switch twice leaves it as it was, so
every value that appears twice disappears.

## Mathematical Foundation

A non-negative integer has a unique binary form:

$$ x = \sum_{i=0}^{k-1} b_i 2^i, \quad b_i \in \{0, 1\}, \quad k = \mathrm{bit\_length}(x) $$

Shifts multiply and divide by powers of two:

$$ x \ll k = x \cdot 2^k, \qquad x \gg k = \lfloor x / 2^k \rfloor $$

In two's complement, flipping every bit gives \( -x - 1 \), so

$$ -x = \sim x + 1 $$

XOR is addition of each bit modulo 2, so it inherits the rules of addition:

$$ a \oplus b = b \oplus a, \quad (a \oplus b) \oplus c = a \oplus (b \oplus c), \quad a \oplus a = 0, \quad a \oplus 0 = a $$

A set of \( n \) items has \( 2^n \) subsets, because each item is either in or out.

## Mathematical Derivation

**Why `x & (x - 1)` clears the lowest set bit.** Write \( x = P\,1\,0^k \): some prefix \( P \), then the lowest 1,
then \( k \) zeros. Subtracting 1 borrows through the zeros, so \( x - 1 = P\,0\,1^k \). The AND keeps \( P \) and
clears the rest: \( P\,0\,0^k \). If \( x \) is a power of two, \( P \) is all zeros, so the result is 0.

**Why `x & -x` is the lowest set bit.** With \( x = P\,1\,0^k \), flipping every bit gives
\( \sim x = \sim P\,0\,1^k \), and adding 1 carries through the ones: \( -x = \sim P\,1\,0^k \). The AND of \( P \)
with \( \sim P \) is all zeros, so `x & -x` is \( 1\,0^k = 2^k \).

**Kernighan's loop takes one step per set bit.** Each pass clears exactly one 1 bit and no other bit changes, so the
loop stops after \( \mathrm{bit\_count}(x) \) passes. The shifting loop stops after \( \mathrm{bit\_length}(x) \)
passes.

**Subset sums with one addition each.** For a non-empty mask, `mask ^ low` is a smaller number, so its sum is already
known when the loop goes upwards. One addition per mask gives \( 2^n - 1 \) additions. Summing each subset from
scratch adds every chosen item, and each item is in half of the subsets:

$$ \sum_{\mathrm{mask}} \mathrm{bit\_count}(\mathrm{mask}) = n \cdot 2^{n-1} $$

**All submasks of all masks.** A pair (mask, submask) gives each of the \( n \) items one of three states: not in
the mask, in the mask but not the submask, or in both. So there are \( 3^n \) pairs, far fewer than the
\( 2^n \cdot 2^n = 4^n \) pairs of two masks.

**Total Hamming distance.** At one bit position, if \( c \) of the \( n \) numbers have a 1, exactly \( c(n - c) \)
pairs differ there. Summing over positions counts every differing position of every pair once:

$$ \sum_{i<j} \mathrm{popcount}(a_i \oplus a_j) = \sum_{b} c_b (n - c_b) $$

**Gray code.** \( g(i) = i \oplus (i \gg 1) \). Going from \( i \) to \( i + 1 \) flips a tail \( 0\,1^k \) to
\( 1\,0^k \). In \( g \), each bit is the XOR of two neighbouring bits of \( i \), and only one neighbouring pair
changes its XOR, at the left end of the tail. So consecutive codes differ in exactly one bit.

## Diagrams

The lowest set bit of 40:

```text
x         = 0 0 1 0 1 0 0 0    (40)
x - 1     = 0 0 1 0 0 1 1 1    (the borrow turns the lowest 1 into 0 and the zeros after it into 1s)
x & (x-1) = 0 0 1 0 0 0 0 0    (32: the lowest 1 is gone)

-x        = 1 1 0 1 1 0 0 0    (flip every bit of x, then add 1)
x & -x    = 0 0 0 0 1 0 0 0    (8: only the lowest 1 is left)
```

Subsets of three items as masks, item 0 in the rightmost bit:

```text
mask  bits  subset          mask  bits  subset
  0   000   {}                4   100   {c}
  1   001   {a}               5   101   {a, c}
  2   010   {b}               6   110   {b, c}
  3   011   {a, b}            7   111   {a, b, c}
```

Reusing a smaller subset: the sum for mask 6 (`110`) is the sum for `110 ^ 010 = 100` plus item 1.

## Python Implementation

The program shows binary forms and every operator, including on negative numbers, uses masks on single bits, applies
the lowest-set-bit tricks, compares two ways of counting set bits, cancels pairs with XOR, lists subsets as masks,
sums all subsets with one addition each, counts all submasks, and builds a Gray code. Every number is computed by the
code.

```python
# 1. Binary representation.
for x in (13, 255, 1024):
    print(f"{x}: bin {bin(x)}, bit_length {x.bit_length()}, set bits {x.bit_count()}, back {int(bin(x), 2)}")

# 2. The operators, on 12 = 1100 and 10 = 1010.
a, b = 12, 10
print(f"a & b = {a & b:04b}, a | b = {a | b:04b}, a ^ b = {a ^ b:04b}, a << 2 = {a << 2:b}, a >> 2 = {a >> 2:b}")
print("~12 =", ~12, "| -12 >> 1 =", -12 >> 1, "| -13 >> 1 =", -13 >> 1, "| -13 // 2 =", -13 // 2)
print("low 8 bits of -5:", f"{-5 & 0xFF:08b}", "=", -5 & 0xFF)

# 3. Single-bit operations with a mask 1 << i.
x = 0b1010
print(f"x = {x:04b}: test bit 1 -> {(x >> 1) & 1}, set bit 0 -> {x | 1 << 0:04b}, "
      f"clear bit 3 -> {x & ~(1 << 3):04b}, toggle bit 2 -> {x ^ 1 << 2:04b}")

# 4. Lowest set bit tricks.
for x in (40, 64, 96, 1):
    print(f"{x:3} = {x:08b}: x & (x - 1) = {x & (x - 1):08b}, x & -x = {x & -x:3}, "
          f"power of two: {x > 0 and x & (x - 1) == 0}")
powers = [x for x in range(1, 1025) if x & (x - 1) == 0]
assert powers == [2**k for k in range(11)]
print("powers of two up to 1024 by x & (x - 1) == 0:", len(powers), "numbers")

# 5. Counting set bits: shifting tests every bit, Kernighan's loop only the set ones.
def popcount_shift(x):
    count = steps = 0
    while x:
        count += x & 1
        x >>= 1
        steps += 1
    return count, steps

def popcount_kernighan(x):
    count = 0
    while x:
        x &= x - 1          # clears the lowest set bit
        count += 1
    return count, count

for x in (2**40, 2**40 - 1, 0b1000000010000001):
    c1, s1 = popcount_shift(x)
    c2, s2 = popcount_kernighan(x)
    assert c1 == c2 == x.bit_count() == bin(x).count("1")
    print(f"{x}: {c1} set bits; shifting loop {s1} steps, Kernighan {s2} steps")

# 6. XOR cancels pairs: a ^ a = 0 and a ^ 0 = a.
nums = [4, 1, 2, 1, 2, 7, 4]
acc = 0
for v in nums:
    acc ^= v
print("the value without a partner in", nums, "is", acc)
print("missing number in 0..9 from", [0, 1, 2, 3, 5, 6, 7, 8, 9], ":",
      (0 ^ 1 ^ 2 ^ 3 ^ 4 ^ 5 ^ 6 ^ 7 ^ 8 ^ 9) ^ (0 ^ 1 ^ 2 ^ 3 ^ 5 ^ 6 ^ 7 ^ 8 ^ 9))

# 7. Subsets as bitmasks: bit i of mask says whether item i is in the subset.
items = ["a", "b", "c"]
for mask in range(1 << len(items)):
    print(f"{mask:03b} -> {[items[i] for i in range(len(items)) if mask >> i & 1]}")

# 8. Sum of every subset, reusing the subset without its lowest item: 2^n additions, not n * 2^n.
vals = [3, 5, 9, 14, 20, 31, 40, 52, 66, 71, 80, 95]
n = len(vals)
sums = [0] * (1 << n)
adds = 0
for mask in range(1, 1 << n):
    low = mask & -mask
    sums[mask] = sums[mask ^ low] + vals[low.bit_length() - 1]
    adds += 1
naive_adds = sum(bin(m).count("1") for m in range(1 << n))
assert all(sums[m] == sum(vals[i] for i in range(n) if m >> i & 1) for m in range(1 << n))
print(f"{1 << n} subsets of {n} values: {adds} additions reusing smaller subsets, {naive_adds} adding each from scratch")
print("subsets summing to 100:", sum(1 for s in sums if s == 100))

# 9. Submasks of every mask: 3^n in total.
n = 10
total = 0
for mask in range(1 << n):
    sub = mask
    while True:
        total += 1
        if sub == 0:
            break
        sub = (sub - 1) & mask   # next smaller submask
print(f"all submasks of all masks for n = {n}: {total}, 3^{n} = {3 ** n}")

# 10. Gray code: consecutive codes differ in exactly one bit.
gray = [i ^ (i >> 1) for i in range(8)]
print("Gray code:", [f"{g:03b}" for g in gray])
assert all((gray[i] ^ gray[i + 1]).bit_count() == 1 for i in range(7))
```

Output of this program:

```text
13: bin 0b1101, bit_length 4, set bits 3, back 13
255: bin 0b11111111, bit_length 8, set bits 8, back 255
1024: bin 0b10000000000, bit_length 11, set bits 1, back 1024
a & b = 1000, a | b = 1110, a ^ b = 0110, a << 2 = 110000, a >> 2 = 11
~12 = -13 | -12 >> 1 = -6 | -13 >> 1 = -7 | -13 // 2 = -7
low 8 bits of -5: 11111011 = 251
x = 1010: test bit 1 -> 1, set bit 0 -> 1011, clear bit 3 -> 0010, toggle bit 2 -> 1110
 40 = 00101000: x & (x - 1) = 00100000, x & -x =   8, power of two: False
 64 = 01000000: x & (x - 1) = 00000000, x & -x =  64, power of two: True
 96 = 01100000: x & (x - 1) = 01000000, x & -x =  32, power of two: False
  1 = 00000001: x & (x - 1) = 00000000, x & -x =   1, power of two: True
powers of two up to 1024 by x & (x - 1) == 0: 11 numbers
1099511627776: 1 set bits; shifting loop 41 steps, Kernighan 1 steps
1099511627775: 40 set bits; shifting loop 40 steps, Kernighan 40 steps
32897: 3 set bits; shifting loop 16 steps, Kernighan 3 steps
the value without a partner in [4, 1, 2, 1, 2, 7, 4] is 7
missing number in 0..9 from [0, 1, 2, 3, 5, 6, 7, 8, 9] : 4
000 -> []
001 -> ['a']
010 -> ['b']
011 -> ['a', 'b']
100 -> ['c']
101 -> ['a', 'c']
110 -> ['b', 'c']
111 -> ['a', 'b', 'c']
4096 subsets of 12 values: 4095 additions reusing smaller subsets, 24576 adding each from scratch
subsets summing to 100: 11
all submasks of all masks for n = 10: 59049, 3^10 = 59049
Gray code: ['000', '001', '011', '010', '110', '111', '101', '100']
```

## Step-by-Step Code Explanation

1. **Binary forms.** 13 is `0b1101` with bit length 4 and 3 set bits; 1024 needs 11 bits and has 1 set bit.
   `int(bin(x), 2)` turns each one back into the number.
2. **The operators on 12 and 10** give `1000`, `1110` and `0110` for `&`, `|` and `^`. The shifts give `110000` (48)
   and `11` (3). `~12` is -13, and `-13 >> 1` is -7, the same as `-13 // 2`. Masking -5 with `0xFF` gives
   `11111011`, which is 251.
3. **Masks on one bit** of `1010`: bit 1 is 1, setting bit 0 gives `1011`, clearing bit 3 gives `0010` and toggling
   bit 2 gives `1110`.
4. **Lowest set bit.** For 40, `x & (x - 1)` is `00100000` and `x & -x` is 8. 64 and 1 are powers of two because
   `x & (x - 1)` is 0. The `assert` checks that the test finds exactly the 11 powers of two from 1 to 1024.
5. **Counting set bits.** For \( 2^{40} \), the shifting loop takes 41 steps and Kernighan's loop takes 1. For
   \( 2^{40} - 1 \), both take 40, because every bit is set. For 32897 (`1000000010000001`) they take 16 and 3. The
   `assert` checks both counts against `bit_count` and `bin(x).count("1")`.
6. **XOR** of `[4, 1, 2, 1, 2, 7, 4]` leaves 7, the value without a partner. XORing 0 to 9 with the list that lacks 4
   leaves 4.
7. **Subsets as masks.** The eight masks from `000` to `111` list every subset of `a`, `b` and `c`.
8. **Subset sums.** The 4096 subsets of 12 values take 4095 additions when each reuses the subset without its lowest
   item, against 24576 \( = 12 \cdot 2^{11} \) when each is summed from scratch. The `assert` checks every sum
   against a direct sum. 11 subsets add up to 100.
9. **Submasks.** Visiting every submask of every mask for \( n = 10 \) takes 59049 steps, which is \( 3^{10} \).
10. **Gray code.** `i ^ (i >> 1)` for 0 to 7 gives `000 001 011 010 110 111 101 100`, and the `assert` checks that
    neighbours differ in one bit.

## Practical Examples

**Example 1: permissions as flags.** Store read, write and execute as bits 2, 1 and 0. A user with read and write has
`0b110`. "Can write?" is `perms & 0b010 != 0`, "grant execute" is
`perms | 0b001`, and "revoke write" is `perms & ~0b010`. Unix file modes such as 755 are three of these groups.

**Example 2: try every subset.** Which of 15 tasks fit in a 40-hour week with the highest value? There are
\( 2^{15} = 32768 \) subsets, so loop over `range(1 << 15)` and check each. Past about 25 items this is too slow, and
dynamic programming or a smarter search takes over. The [Subsets, Permutations and Combinations](topic:algorithm_design.backtracking.subsets_permutations)
lesson builds the recursive version.

**Example 3: the number without a partner.** A log has every request ID twice, once at the start and once at the end,
except one request that never finished. XOR all the IDs: the unfinished one is left, in one pass with no extra memory.

**Example 4: round up to a power of two.** A hash table of size \( 2^k \) can use `h & (size - 1)` in place of
`h % size`. To pick the size for \( n \) items, `1 << (n - 1).bit_length()` is the smallest power of two at least
\( n \), for \( n \ge 1 \).

## Real-World Applications

- **Hash tables.** CPython's dictionaries use a table whose size is a power of two and pick a slot from the low bits
  of the hash with `&`.
- **Bitsets and Bloom filters.** A set of small integers stored one bit per value takes \( n / 8 \) bytes. A Bloom
  filter tests membership in a large set with a few bits per item.
- **Graphics and file formats.** A colour such as `0xFF8800` packs red, green and blue into one number; red is
  `(c >> 16) & 0xFF`. PNG, ZIP and network packet headers pack flags and lengths into bits.
- **Checksums and error correction.** CRC checksums and Hamming codes are built from XOR and shifts. Gray codes are
  used in rotary encoders, where reading two changing bits at once would give a wrong position.
- **Fenwick trees.** The [Fenwick tree](topic:trees.special_trees.fenwick_tree) moves between nodes with `i & -i`.

## Common Mistakes

1. **Precedence of shifts.** `+` and `-` bind tighter than `<<`, so `1 << n - 1` is `1 << (n - 1)` and
   `x << 1 + 1` is `x << 2`. Add brackets whenever you mix them. (In C and Java, `x & 1 == 0` is also a trap,
   because there `==` binds tighter than `&`.)
2. **`^` is not a power.** `2 ^ 3` is 1 (XOR), not 8. Use `2 ** 3` or `1 << 3`.
3. **Expecting fixed width.** In C, `~0` on a 32-bit unsigned int is 4294967295. In Python `~0` is -1, because
   integers have no width. Mask with `0xFFFFFFFF` to get 32-bit behaviour.
4. **Shifting negative numbers and expecting `>>` to round towards zero.** `-13 >> 1` is -7, not -6.
5. **Calling 0 a power of two.** `0 & -1` is 0, so `x & (x - 1) == 0` is true for 0. Check `x > 0` as well.
6. **Forgetting the empty subset.** `range(1 << n)` starts at 0, the empty set. Some problems count it; some do not.
7. **Bitmasks for large \( n \).** \( 2^{30} \) is over a billion subsets. Looping over all subsets is only practical
   up to about \( n = 20 \) to 25.

## Limitations

- **Exponential in \( n \).** A mask can hold any number of items, but visiting every subset is \( O(2^n) \).
- **Python integers are not machine words.** Each operation on a large Python integer costs time in proportion to its
  length, so "one step" holds for numbers up to about 64 bits. A set of a million bits as one integer still works, but
  each `|` copies the whole number.
- **Readability.** `x & (x - 1)` is short but not obvious. Name it in a helper or a comment.
- **Not everything is faster.** `x >> 1` and `x // 2` cost about the same in Python. Use bit operations for what they
  express, not to save time on arithmetic.

## Comparison with Related Concepts

| Task | Bitwise way | Other way |
|---|---|---|
| Is \( x \) a power of two? | `x > 0 and x & (x - 1) == 0` | divide by 2 while even: \( O(\log x) \) steps |
| Count set bits | `x.bit_count()`, Kernighan's loop | shift and test every bit |
| Value without a partner | XOR everything: \( O(1) \) memory | a set or `Counter`: \( O(n) \) memory |
| Set of up to 64 small items | one integer mask | a Python `set`: more memory, no 2^n loop |
| All subsets | `for mask in range(1 << n)` | recursion that takes or skips each item |

**Bitmasks and recursion.** Both visit all \( 2^n \) subsets. The mask loop is flat and makes every subset a number
you can store or index by; the recursion uses \( O(n) \) memory and can stop early on a branch that cannot work.
**XOR and sums.** The missing number in 0 to \( n \) can also be found as \( n(n+1)/2 \) minus the sum of the list.
XOR gives the same answer without large intermediate numbers, which matters in fixed-width languages.

## Interview Questions

1. **How do you check that a number is a power of two in \( O(1) \)?** `x > 0 and x & (x - 1) == 0`. Subtracting 1
   clears the lowest set bit and sets the bits below it, so the AND is 0 exactly when there was only one set bit.
2. **Every value appears twice except one. Find it with \( O(1) \) extra memory.** XOR all the values. Pairs cancel
   because `a ^ a == 0`, and the order does not matter, so the unpaired value is left.
3. **Count the set bits of a number.** Kernighan's loop, `x &= x - 1`, runs once per set bit: 1 step for
   \( 2^{40} \) where the shifting loop takes 41. In Python, `x.bit_count()` does it for you.
4. **Sum of Hamming distances over all pairs of \( n \) numbers.** Go bit position by position: with \( c \) ones at a
   position, \( c(n - c) \) pairs differ there. That is \( O(n \cdot \mathrm{bits}) \) instead of \( O(n^2) \).
5. **List all subsets of \( n \) items.** Loop `mask` over `range(1 << n)` and include item \( i \) when
   `mask >> i & 1`. There are \( 2^n \) subsets.

## Mini Assignment

1. Write `reverse_bits(x)` that reverses the 32 low bits of `x`, and check it on 1, \( 2^{31} \) and 0xF0F0F0F0.
2. Every value in a list appears three times except one, which appears once. Find it by counting, for each of 32 bit
   positions, how many values have a 1 there, modulo 3. Test it on negative numbers too.
3. Write a function that returns the Gray code sequence for \( n \) bits and check that it visits every number from
   0 to \( 2^n - 1 \) once.
4. For a list of 16 numbers, find the subset whose sum is closest to half the total, first by summing each subset from
   scratch, then by reusing smaller subsets. Count the additions in both.

## Summary

- Bit \( i \) of \( x \) is worth \( 2^i \). `bin`, `int(s, 2)`, `bit_length` and `bit_count` convert and count.
- `&`, `|`, `^` work bit by bit, `<<` and `>>` multiply and divide by powers of two, and `~x` is `-x - 1` in Python.
- With a mask `1 << i` you can test, set, clear and toggle one bit.
- `x & (x - 1)` clears the lowest set bit and `x & -x` keeps it alone: the basis of the power-of-two test and
  Kernighan's count.
- XOR cancels pairs, which finds the value without a partner in \( O(1) \) memory.
- A number below \( 2^n \) is a set of up to \( n \) items. Looping over all \( 2^n \) masks is brute force over
  subsets, and reusing smaller subsets makes subset sums cost one addition each.

## Further Reading

- Python documentation, [Bitwise Operations on Integer Types](https://docs.python.org/3/library/stdtypes.html#bitwise-operations-on-integer-types).
- Henry S. Warren, Jr., *Hacker's Delight*, 2nd edition, Chapters 2 and 5 (basic bit tricks and counting bits).
- Donald E. Knuth, *The Art of Computer Programming*, Volume 4A, Section 7.1.3 (bitwise tricks and techniques).
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 3rd
  edition, Chapter 17 (the binary counter as an example of amortised analysis).
