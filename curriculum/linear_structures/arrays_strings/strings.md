---
title: Strings
level: beginner
minutes: 40
runtime: 0
prerequisites: linear_structures.arrays_strings.arrays
visualizations:
exercises: dsa.str.reverse_words, dsa.str.compress, dsa.str.first_unique
---

## Learning Objectives

By the end of this lesson you will be able to:

- Explain what it means that Python strings are immutable, and what that costs when you build text.
- Count the characters copied by `+=` in a loop and by `join`, and choose the linear way.
- Convert between characters and code points with `ord` and `chr`, and index a 26-slot count by letter.
- Tell code points from bytes, and know why two strings that look the same can compare unequal.
- Use slicing, `split`, `join`, `find` and `index` correctly, including their edge cases.
- Solve run-length encoding and first-unique-character problems in linear time.

## Prerequisites

- [Arrays and Dynamic Arrays](topic:linear_structures.arrays_strings.arrays): contiguous storage, and why
  copying a sequence costs time proportional to its length.
- Python strings, slicing and loops.

## Introduction

A string is a sequence of characters. In Python it is an immutable array of Unicode code points: you can read
`s[i]` in \( O(1) \), slice it and loop over it, but you cannot change a character in place. Every method that
seems to change a string, such as `replace`, `upper` or `strip`, returns a new string and leaves the original
alone.

Most interview problems on strings are array problems in disguise. Counting characters, reversing words, finding
palindromes and compressing runs all come down to walking indices over a sequence. The string-specific part is
knowing what the language does when you build, compare and split text, because the obvious code is sometimes
quadratic or subtly wrong.

## Why This Concept Exists

Text is everywhere: names, logs, file paths, messages, source code, DNA. A program has to store it compactly, find
things in it and build new text from old.

Python makes strings immutable for good reasons. An immutable string can be shared safely by many variables, used
as a dictionary key (its hash never changes), and interned so that equal short strings share memory. The cost is
that "changing" a string always means building a new one, so the way you build text matters.

Unicode exists because the world has more than 128 characters. Python 3 strings store code points, so
`len("café")` is 4 whatever the encoding, and you convert to bytes only when you write to a file or a network.

## Detailed Explanation

### Immutability

`s[0] = "L"` raises `TypeError`. `t = s.replace("J", "L")` makes a new string `t` and leaves `s` as it was. Even
`s += "Script"` does not change the old string: it builds a new one and points `s` at it, so any other name that
referred to the old string still sees the old text.

### Building text: `+=` against `join`

If each `+` builds a new string, appending \( n \) one-letter pieces copies \( 1 + 2 + \dots + n \) characters,
\( O(n^2) \). `"".join(pieces)` measures the total length once and copies each piece once, \( O(n) \). The program
counts both: 500500 characters against 1000 for 1000 pieces.

CPython sometimes avoids the copy: when the string on the left of `+=` has no other references, it may grow it in
place. That is an implementation detail, it does not apply when another name holds the string, and other Python
implementations do not do it. Collect the parts in a list and `join` once.

### Characters and code points

Each character is a code point, a number. `ord("a")` is 97 and `chr(98)` is `"b"`. The letters `a` to `z` are 26
consecutive code points, so `ord(ch) - ord("a")` maps a lowercase letter to an index from 0 to 25. A list of 26
counts is a fast, fixed-size alternative to a dictionary when the alphabet is known.

### Code points, bytes and normalisation

`len` counts code points. Encoded as UTF-8, `"café"` takes 5 bytes because `é` takes 2. Worse, `é` can be written
as one code point (U+00E9) or as `e` followed by a combining accent (U+0301). The two look identical but compare
unequal until you normalise them with `unicodedata.normalize("NFC", ...)`. Normalise text from users before you
compare or count it.

### Comparison and sorting

Strings compare code point by code point, like words in a dictionary, so `"apple" < "banana"`. But every capital
letter has a smaller code point than every small letter, so `"Zebra" < "apple"`. Sort with `key=str.lower` (or
`str.casefold` for other languages) when case should not matter.

### Slicing, splitting and searching

| Operation | Result | Cost |
|---|---|---|
| `s[i]` | one character | \( O(1) \) |
| `s[i:j]` | a new string | \( O(j - i) \) |
| `s[::-1]` | the reversed string | \( O(n) \) |
| `s.split()` | words, splitting on runs of whitespace | \( O(n) \) |
| `s.split(" ")` | pieces between single spaces, empty strings kept | \( O(n) \) |
| `sep.join(parts)` | one string | \( O(\mathrm{total\ length}) \) |
| `x in s`, `s.find(x)` | bool, index or -1 | \( O(n \cdot m) \) worst case, usually much faster |
| `s.index(x)` | index, or `ValueError` | like `find` |
| `s.count(x)` | number of matches | \( O(n) \) for one character |

A string of length \( n \) has \( n(n+1)/2 \) non-empty substrings, so any algorithm that looks at every substring
is at least quadratic.

## Intuition

Think of a string as a printed line of text. You can read any letter instantly, and you can photocopy part of it
(a slice). You cannot rub out a letter; to change it you print a new line. Printing a new line every time you add
one letter means reprinting everything so far, again and again. Writing the letters on separate cards and printing
once at the end (join) is the linear way.

Counting letters with a 26-slot list is a tally sheet with one box per letter: the letter tells you which box, so
no searching is needed.

## Mathematical Foundation

Characters copied by appending pieces of lengths \( \ell_1, \dots, \ell_n \) when every `+` builds a new string,
and by `join`:

$$ C_{+} = \sum_{k=1}^{n} \sum_{i=1}^{k} \ell_i, \qquad C_{\mathrm{join}} = \sum_{i=1}^{n} \ell_i $$

The number of non-empty substrings of a string of length \( n \):

$$ \sum_{i=0}^{n-1} (n - i) = \frac{n(n+1)}{2} $$

The index of a lowercase letter \( c \) in the alphabet:

$$ \mathrm{idx}(c) = \mathrm{ord}(c) - \mathrm{ord}(\mathrm{a}) \in \{0, 1, \dots, 25\} $$

## Mathematical Derivation

**One-letter pieces.** With \( \ell_i = 1 \), the \( k \)-th concatenation builds a string of length \( k \), so

$$ C_{+} = \sum_{k=1}^{n} k = \frac{n(n+1)}{2} $$

For \( n = 1000 \) that is 500500, while `join` copies 1000 characters. The ratio is \( (n+1)/2 \), so it grows
with \( n \): for a million pieces, `+=` would copy about \( 5 \times 10^{11} \) characters.

**Substrings.** A non-empty substring is fixed by its start \( i \) and end \( j \) with \( 0 \le i < j \le n \).
For start \( i \) there are \( n - i \) ends, so the total is \( n + (n-1) + \dots + 1 = n(n+1)/2 \). For
`"abcde"`, 15.

**Run-length encoding is linear.** In the `compress` loop, the inner pointer `j` only moves forward and the outer
pointer jumps to `j`. Each character is passed by `j` once, so the comparisons add up to at most \( 2n \).

## Diagrams

Immutability: `+=` builds a new string and moves the name.

```text
before:   s ----> "Java"  <---- u

after s += "Script":
          s ----> "JavaScript"      (a new string)
          u ----> "Java"            (unchanged)
```

Copies made by `+=` with one-letter pieces, against `join`:

```text
step 1:  "x"        copy 1 char
step 2:  "xx"       copy 2 chars
step 3:  "xxx"      copy 3 chars
...
step n:  "xx...x"   copy n chars      total n(n+1)/2
join:    measure once, copy each piece once      total n
```

`split()` against `split(" ")` on `"␣␣the␣sky␣␣is␣blue␣"`, where ␣ is a space:

```text
split():     ['the', 'sky', 'is', 'blue']
split(' '):  ['', '', 'the', 'sky', '', 'is', 'blue', '']
```

Run-length encoding of `"aaabccdddd"`, one run at a time:

```text
a a a | b | c c | d d d d
  a3    b1   c2     d4        ->  "a3b1c2d4" (8 characters, shorter than 10)
```

## Python Implementation

The program shows immutability, counts the copies of `+=` against `join`, maps letters to indices, compares code
points and bytes, sorts with and without case, slices, splits and searches, and ends with run-length encoding and
the first unique character. Every number is computed by the code.

```python
import unicodedata
from collections import Counter

# 1. Strings are immutable: methods return new strings and the original never changes.
s = "Java"
try:
    s[0] = "L"
except TypeError as e:
    print("s[0] = 'L' raises TypeError:", e)
t = s.replace("J", "L")
print("after t = s.replace('J', 'L'):", "s =", s, "| t =", t)
u = s
s += "Script"
print("after s += 'Script':", "s =", s, "| u still =", u)

# 2. Why repeated concatenation can be quadratic: if every + builds a new string, each one copies the old text.
def copies_by_concatenation(pieces):
    copied, length = 0, 0
    for p in pieces:
        length += len(p)
        copied += length              # a new string of the current length is built and filled
    return copied

def copies_by_join(pieces):
    return sum(len(p) for p in pieces)  # join measures once, then copies every piece once

pieces = ["x"] * 1000
print("1000 one-letter pieces: chars copied by + in a loop:", copies_by_concatenation(pieces),
      "| by join:", copies_by_join(pieces))
built = []
for k in range(5):
    built.append(str(k))
print("build a list, then join:", "-".join(built))

# 3. Characters are code points: ord and chr convert, and letters a-z map to indices 0-25.
print("ord('a') =", ord("a"), "| ord('A') =", ord("A"), "| chr(98) =", chr(98), "| 'c' -> index", ord("c") - ord("a"))
counts = [0] * 26
for ch in "banana":
    counts[ord(ch) - ord("a")] += 1
print("letter counts for 'banana':", {chr(ord("a") + i): c for i, c in enumerate(counts) if c})

# 4. len counts code points, not bytes, and the same text can have two different code point sequences.
word = "café"
print("len('café') =", len(word), "| UTF-8 bytes:", len(word.encode("utf-8")))
composed, decomposed = "é", "é"     # é as one code point, and e followed by a combining accent
print("é as 1 or 2 code points: lengths", len(composed), len(decomposed), "| equal:", composed == decomposed,
      "| equal after NFC:", unicodedata.normalize("NFC", decomposed) == composed)

# 5. Comparison is code point by code point, so every capital letter sorts before every small letter.
names = ["banana", "Cherry", "apple", "Apple"]
print("'apple' < 'banana':", "apple" < "banana", "| 'Zebra' < 'apple':", "Zebra" < "apple")
print("sorted:", sorted(names), "| sorted by lower case:", sorted(names, key=str.lower))

# 6. Slicing: reversal, palindromes, and how many substrings a string has.
w = "racecar"
print("'racecar'[::-1] =", w[::-1], "| palindrome:", w == w[::-1], "| 'abc'[::-1] =", "abc"[::-1])
text = "abcde"
subs = [text[i:j] for i in range(len(text)) for j in range(i + 1, len(text) + 1)]
print("non-empty substrings of 'abcde':", len(subs), "= 5 * 6 / 2 | the first six:", subs[:6])

# 7. split() with no argument splits on runs of whitespace; split(' ') keeps the empty strings.
line = "  the sky  is blue "
print("split():", line.split())
print("split(' '):", line.split(" "))
print("words reversed:", " ".join(reversed(line.split())))

# 8. Searching: in and find return quietly; index raises when the text is missing.
print("'sky' in line:", "sky" in line, "| find('sky'):", line.find("sky"), "| find('sea'):", line.find("sea"))
try:
    line.index("sea")
except ValueError as e:
    print("index('sea') raises ValueError:", e)

# 9. Two classic builds: run-length encoding with a list of parts, and the first character that appears once.
def compress(s):
    parts, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1                    # j - i is the length of the run starting at i
        parts.append(s[i] + str(j - i))
        i = j
    out = "".join(parts)
    return out if len(out) < len(s) else s

def first_unique(s):
    counts = Counter(s)               # one pass to count, one pass to find
    for i, ch in enumerate(s):
        if counts[ch] == 1:
            return i
    return -1

for x in ("aaabccdddd", "abc", ""):
    print(f"compress({x!r}) = {compress(x)!r}")
for x in ("leetcode", "loveleetcode", "aabb"):
    print(f"first_unique({x!r}) = {first_unique(x)}")
```

Output of this program:

```text
s[0] = 'L' raises TypeError: 'str' object does not support item assignment
after t = s.replace('J', 'L'): s = Java | t = Lava
after s += 'Script': s = JavaScript | u still = Java
1000 one-letter pieces: chars copied by + in a loop: 500500 | by join: 1000
build a list, then join: 0-1-2-3-4
ord('a') = 97 | ord('A') = 65 | chr(98) = b | 'c' -> index 2
letter counts for 'banana': {'a': 3, 'b': 1, 'n': 2}
len('café') = 4 | UTF-8 bytes: 5
é as 1 or 2 code points: lengths 1 2 | equal: False | equal after NFC: True
'apple' < 'banana': True | 'Zebra' < 'apple': True
sorted: ['Apple', 'Cherry', 'apple', 'banana'] | sorted by lower case: ['apple', 'Apple', 'banana', 'Cherry']
'racecar'[::-1] = racecar | palindrome: True | 'abc'[::-1] = cba
non-empty substrings of 'abcde': 15 = 5 * 6 / 2 | the first six: ['a', 'ab', 'abc', 'abcd', 'abcde', 'b']
split(): ['the', 'sky', 'is', 'blue']
split(' '): ['', '', 'the', 'sky', '', 'is', 'blue', '']
words reversed: blue is sky the
'sky' in line: True | find('sky'): 6 | find('sea'): -1
index('sea') raises ValueError: substring not found
compress('aaabccdddd') = 'a3b1c2d4'
compress('abc') = 'abc'
compress('') = ''
first_unique('leetcode') = 0
first_unique('loveleetcode') = 2
first_unique('aabb') = -1
```

## Step-by-Step Code Explanation

1. **Immutability.** Assigning to `s[0]` raises `TypeError`. `replace` returns a new string. After
   `s += "Script"`, the name `u`, which pointed at the old string, still shows `Java`.
2. **Counting copies.** `copies_by_concatenation` adds the current length after each piece, which is what a fresh
   string per `+` would copy. `copies_by_join` adds each length once. The program counts instead of timing, because
   timings vary between machines and CPython sometimes optimises `+=`.
3. **Letters as indices.** `ord(ch) - ord("a")` turns `"c"` into 2. Counting `"banana"` in a 26-slot list gives
   3 a's, 1 b and 2 n's.
4. **Code points and bytes.** `"café"` has 4 code points and 5 UTF-8 bytes. The two spellings of `é` have lengths
   1 and 2 and compare unequal until NFC normalisation joins the accent to its letter.
5. **Comparison.** Capital letters sort before small ones by code point, so plain `sorted` puts `Apple` and
   `Cherry` first. With `key=str.lower` the order ignores case, and because Python's sort is stable, `apple` stays
   before `Apple` as in the input.
6. **Slicing.** `[::-1]` reverses, which gives a one-line palindrome check. Listing every substring of `"abcde"`
   produces 15, matching \( n(n+1)/2 \).
7. **Splitting.** `split()` returns only the four words; `split(" ")` returns empty strings for the extra spaces.
   Reversing the word list and joining with one space gives `blue is sky the`.
8. **Searching.** `in` and `find` report a missing substring quietly (`False`, -1); `index` raises
   `ValueError`.
9. **Two builds.** `compress` finds each run with a second pointer and joins the parts once; it returns the input
   when the encoding is not shorter, as for `"abc"`. `first_unique` counts with a `Counter` and then returns the
   first index whose count is 1: 2 for `"loveleetcode"`, -1 for `"aabb"`.

## Practical Examples

1. **Building a report line by line.** Append each line to a list and finish with `"\n".join(lines)`. For a
   CSV-like format, `",".join(fields)` puts separators only between fields, never at the end.
2. **Case-insensitive comparison.** Compare `a.casefold() == b.casefold()`. `casefold` also handles letters such as
   German `ß`, which `lower` leaves alone.
3. **Anagram check.** Two words are anagrams when their letter counts match: compare `Counter(a) == Counter(b)`, or
   two 26-slot count lists for lowercase letters. Sorting both words also works but costs \( O(n \log n) \).
4. **Parsing whitespace-separated input.** `line.split()` copes with tabs, repeated spaces and a trailing newline;
   `line.split(" ")` does not.

## Real-World Applications

- **Logs and text processing.** Splitting lines, extracting fields and joining output are the bulk of scripting
  work, and the linear patterns here keep large files fast.
- **Compression.** Run-length encoding is used in simple image formats and fax machines, and as a stage inside
  more complex compressors.
- **Search and indexing.** Search engines normalise case and Unicode before indexing, so that `Café`, `CAFÉ` and
  the two spellings of `é` all match.
- **Bioinformatics.** DNA is a string over four letters; counting, reversing and complementing it are string
  operations on very long inputs.
- **Identifiers and keys.** Immutable strings make safe dictionary keys, which is why configuration names, column
  names and URLs are looked up by string.

## Common Mistakes

1. **Building a long string with `+=` in a loop.** It can be quadratic. Use a list and `join`.
2. **Using `split(" ")` for words.** Extra spaces produce empty strings. Use `split()` with no argument.
3. **Expecting a method to change the string.** `s.strip()` alone does nothing useful; write `s = s.strip()`.
4. **Calling `s.count(ch)` inside a loop over `s`.** Each call scans the whole string, \( O(n^2) \) in all. Count
   once with a `Counter`.
5. **Assuming `len` counts bytes or visible characters.** It counts code points: `"é"` has length 2 but shows
   as one letter.
6. **Sorting mixed-case text without a key.** All capitals sort first. Use `key=str.lower` or `str.casefold`.

## Limitations

- **No in-place edits.** Algorithms that swap characters, such as reversing in place, need a list of characters
  first: `chars = list(s)`, edit, then `"".join(chars)`.
- **Slices copy.** Recursion on `s[1:]` copies the rest of the string at every level, \( O(n^2) \) in total. Pass
  indices instead.
- **Substring search can be slow in the worst case.** Built-in `find` is fast in practice, but guaranteed linear
  matching needs algorithms such as KMP, covered in the string algorithms lessons.
- **Unicode is complicated.** Normalisation, case folding and grapheme clusters (what a reader sees as one
  character) need the `unicodedata` module or a dedicated library.

## Comparison with Related Concepts

| Type | Mutable | Holds | Typical use |
|---|---|---|---|
| `str` | no | Unicode code points | text, dictionary keys |
| `bytes` | no | integers 0 to 255 | encoded text, files, network data |
| `bytearray` | yes | integers 0 to 255 | building or editing binary data in place |
| `list` of characters | yes | one-character strings | editing text in place, then `join` |
| `io.StringIO` | yes | text written in order | building large text as if writing a file |

## Interview Questions

1. **Why is `s += c` in a loop potentially \( O(n^2) \), and what do you use instead?** Strings are immutable, so
   each `+` may build a new string and copy the old text. Collect the parts in a list and `join` once.
2. **Reverse the words of a sentence with extra spaces.** `" ".join(reversed(s.split()))`; `split()` with no
   argument drops every run of whitespace.
3. **Find the first non-repeating character.** Count with a `Counter` in one pass, then return the first index
   whose count is 1. \( O(n) \) time, \( O(k) \) memory for \( k \) distinct characters.
4. **Check whether two strings are anagrams.** Compare their character counts; for lowercase letters, two 26-slot
   lists. Sorting both is \( O(n \log n) \).
5. **Why can two strings that print the same compare unequal?** They can use different code point sequences for
   the same character, such as a precomposed `é` and `e` plus a combining accent. Normalise both with NFC first.

## Mini Assignment

1. Write `is_anagram(a, b)` with a 26-slot count list for lowercase letters, and check it against
   `Counter(a) == Counter(b)` on random words.
2. Write `decompress(s)` that turns `"a3b1c12"` back into the original text, including counts with more than one
   digit. Check that `decompress(compress(x)) == x` whenever the encoding is shorter.
3. Count the characters copied by `+=` for pieces of lengths 1, 2, 3, ..., 100 using
   `copies_by_concatenation`, and check the result against the formula \( C_{+} \).
4. Write `reverse_in_place(chars)` for a list of characters using two indices that move towards each other, and use
   it to reverse each word of a sentence in place.

## Summary

- A Python string is an immutable sequence of code points: \( O(1) \) indexing, no in-place changes.
- Building text with `+=` in a loop can copy \( n(n+1)/2 \) characters; collecting parts and calling `join` copies
  \( n \).
- `ord` and `chr` convert characters and code points, and `ord(c) - ord("a")` indexes a 26-slot count.
- `len` counts code points, not bytes; normalise Unicode before comparing text from users.
- Use `split()` for words, `find` when a miss is expected and `index` when a miss is an error.
- Count once with a `Counter` instead of calling `count` inside a loop.

## Further Reading

- Python documentation, [Text sequence type: str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str).
- Python documentation, [Unicode HOWTO](https://docs.python.org/3/howto/unicode.html).
- Python documentation, [unicodedata](https://docs.python.org/3/library/unicodedata.html).
- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Chapter 5 (strings).
