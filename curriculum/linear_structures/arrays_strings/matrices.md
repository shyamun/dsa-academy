---
title: 2-D Arrays and Matrices
level: beginner
minutes: 45
runtime: 0
prerequisites: linear_structures.arrays_strings.arrays, linear_structures.arrays_strings.prefix_sums
visualizations:
exercises: dsa.mat.spiral_order, dsa.mat.rotate, dsa.mat.search_sorted
---

## Learning Objectives

By the end of this lesson you will be able to:

- Build a grid as a list of lists without the shared-row trap.
- Convert between a cell `(r, c)` and a flat index in row-major order.
- Transpose a matrix and rotate a square matrix 90 degrees in place.
- Walk a matrix in spiral and diagonal order with boundaries and index rules.
- Visit neighbours with direction offsets and bounds checks.
- Search a matrix sorted along rows and columns in \( O(\mathrm{rows} + \mathrm{cols}) \).

## Prerequisites

- [Arrays and Dynamic Arrays](topic:linear_structures.arrays_strings.arrays): lists, indexing and references.
- [Prefix Sums](topic:linear_structures.arrays_strings.prefix_sums): the 2-D prefix array is built on the ideas
  here.
- Nested loops and `range`.

## Introduction

A **matrix** (or 2-D array, or grid) is a table of values with rows and columns. Python has no built-in matrix
type, so the usual representation is a list of rows, each row a list: `grid[r][c]` is the value in row `r`,
column `c`. Images, game boards, spreadsheets, maps and distance tables are all grids.

Most grid problems come down to a few skills: building the grid safely, walking it in a particular order, finding a
cell's neighbours without stepping off the edge, and rearranging cells in place.

## Why This Concept Exists

Many kinds of data are naturally two-dimensional. A photo is rows of pixels, a chessboard is 8 by 8 squares, a
spreadsheet is rows of records, and a map for path-finding is a grid of open and blocked cells. Storing them as grids
keeps the shape that the problem is about, so "the cell to the right" is simply `grid[r][c + 1]`.

Grids also appear inside algorithms: dynamic programming tables, adjacency matrices for graphs and the 2-D prefix
array for rectangle sums all use the same indexing.

## Detailed Explanation

### Building a grid

`[[0] * cols for _ in range(rows)]` builds `rows` separate lists. The shorter `[[0] * cols] * rows` builds **one**
row and repeats a reference to it, so changing `grid[0][0]` changes every row. The program shows this. Multiplying
the inner `[0] * cols` is safe because integers are immutable; multiplying a list of lists is not.

The number of rows is `len(grid)` and the number of columns is `len(grid[0])`. Check `grid` and `grid[0]` before
reading `grid[0]` when the grid can be empty.

### Row-major order and flat indices

Walking row by row, left to right, is **row-major** order. Cell `(r, c)` is then at flat position
\( i = r \cdot \mathrm{cols} + c \), and `divmod(i, cols)` gives back `(r, c)`. This is how C arrays and NumPy
arrays store grids in memory by default, and how a 2-D problem can be solved with 1-D tools such as binary search
when the whole grid is sorted in row-major order.

**Column-major** order walks column by column. In Python's list of lists, row-major is the natural order because
each row is one list.

### Transpose

The transpose swaps rows and columns: `T[c][r] = M[r][c]`. A 2 by 3 matrix becomes 3 by 2. `zip(*m)` produces the
columns as tuples, so `[list(col) for col in zip(*m)]` is a one-line transpose that builds a new matrix.

For a **square** matrix, the transpose can be done in place by swapping `m[r][c]` with `m[c][r]` for `c > r` only.
Swapping every pair visits each pair twice and puts everything back.

### Rotation

A clockwise turn moves the value at `(r, c)` to `(c, n - 1 - r)`. Two in-place steps produce it:

1. Transpose: `(r, c)` goes to `(c, r)`.
2. Reverse each row: `(c, r)` goes to `(c, n - 1 - r)`.

Reversing each row first and then transposing gives an anticlockwise turn. Both steps swap values inside the
existing lists, so the extra memory is \( O(1) \). Building a new rotated matrix, for example with
`[list(row) for row in zip(*m[::-1])]`, is shorter but uses \( O(n^2) \) extra memory.

### Spiral order

Keep four boundaries: `top`, `bottom`, `left` and `right`. Walk the top row and move `top` down, walk the right
column and move `right` left, then walk the bottom row backwards and the left column upwards. The last two walks
need checks (`top <= bottom`, `left <= right`), because when one row or column is left, the first two walks have
already covered it.

### Diagonals

All cells on one **anti-diagonal** (running up and to the right) share the same `r + c`; all cells on one **main
diagonal** (running down and to the right) share the same `r - c`. Grouping by those keys walks the diagonals. An
\( n \times n \) grid has \( 2n - 1 \) of each. The two long diagonals are `m[i][i]` and `m[i][n - 1 - i]`; when
\( n \) is odd they share the centre cell.

### Neighbours

List the moves as offsets, `[(-1, 0), (1, 0), (0, -1), (0, 1)]` for up, down, left and right, and add the four
diagonal offsets when needed. For each offset, check `0 <= nr < rows and 0 <= nc < cols` before reading. This one
pattern handles corners and edges without special cases and is the start of every grid search, such as flood fill
and breadth-first search.

### Searching a matrix sorted both ways

When every row and every column is sorted ascending, start at the **top-right** corner. Everything below the current
value is larger and everything to its left is smaller. If the value is too big, the whole column is ruled out, so
move left; if it is too small, the whole row is ruled out, so move down. Each step removes a row or a column, so the
search looks at no more than \( \mathrm{rows} + \mathrm{cols} - 1 \) cells. The bottom-left corner works the same
way. The top-left does not, because both directions grow.

This matrix is *not* sorted as one list in row-major order (row 0 can end above row 1's start), so a single binary
search over flat indices gives wrong answers.

## Intuition

A list of lists is a building: the outer list is the floors, and each floor is a corridor of rooms. `grid[r][c]` is
"floor `r`, room `c`". `[[0] * cols] * rows` is a building where every floor button takes you to the same floor.

The staircase search is a walk down a staircase from the top right: each step either goes left (the column was too
high) or down (the row was too low), and you can never need to go back, so you reach the bottom left in at most
rows + columns steps.

## Mathematical Foundation

Row-major flat index for a grid with \( C \) columns, and its inverse:

$$ i = r \cdot C + c, \qquad r = \lfloor i / C \rfloor, \qquad c = i \bmod C $$

Transpose and clockwise rotation of an \( n \times n \) matrix:

$$ T_{c,r} = M_{r,c}, \qquad \mathrm{Rot}_{c,\,n-1-r} = M_{r,c} $$

Diagonal keys and their counts for an \( n \times n \) grid:

$$ r + c \in \{0, \ldots, 2n-2\}, \qquad r - c \in \{-(n-1), \ldots, n-1\} $$

Cells examined by the staircase search on an \( R \times C \) matrix:

$$ \mathrm{steps} \le R + C - 1 $$

## Mathematical Derivation

**Rotation from two steps.** Transposing sends \( (r, c) \) to \( (c, r) \). Reversing a row of length \( n \)
sends column \( k \) to column \( n - 1 - k \), so \( (c, r) \) goes to \( (c, n - 1 - r) \). A clockwise turn
sends the top row to the right column: \( (0, c) \) to \( (c, n - 1) \), which matches with \( r = 0 \).

**Staircase bound.** Each step either increases \( r \) by 1 or decreases \( c \) by 1. \( r \) can increase at
most \( R - 1 \) times before leaving the bottom, and \( c \) can decrease at most \( C - 1 \) times before leaving
the left side, so after at most \( R + C - 2 \) moves the walk ends, having looked at \( R + C - 1 \) cells. For the
300 by 300 example, the program's search for a missing value looks at 599 cells, exactly that bound, against 90000
for reading every cell.

**Why moving is safe.** If \( M_{r,c} > t \), every \( M_{r',c} \) with \( r' > r \) is at least \( M_{r,c} \),
so none equals \( t \): column \( c \) is ruled out below row \( r \), and rows above \( r \) were ruled out
earlier. The case \( M_{r,c} < t \) rules out row \( r \) the same way.

## Diagrams

Row-major order and flat indices for 3 rows and 4 columns:

```text
        c=0  c=1  c=2  c=3
r=0      0    1    2    3
r=1      4    5    6    7        flat index 6 -> divmod(6, 4) = (1, 2)
r=2      8    9   10   11
```

Rotation clockwise = transpose, then reverse each row:

```text
1 2 3      1 4 7      7 4 1
4 5 6  ->  2 5 8  ->  8 5 2
7 8 9      3 6 9      9 6 3
original   transposed reversed rows
```

Spiral boundaries on a 3 by 4 grid:

```text
 1 ->  2 ->  3 ->  4      top row, then top moves down
                   |
 5 ->  6 ->  7     8      right column, then right moves left
 ^                 v
 9 <- 10 <- 11 <- 12      bottom row backwards, then left column up
```

Staircase search for 13 in a sorted matrix:

```text
 1   4   7  11 [15]   15 > 13: left
 2   5   8  12  19    11 < 13: down, 12 < 13: down
 3   6   9  16  22    16 > 13: left, 9 < 13: down
10  13  14  17  24    14 > 13: left, 13 found
```

## Python Implementation

The program shows the shared-row trap, converts flat indices, transposes, rotates in place, walks spirals and
diagonals, finds local peaks with neighbour offsets and runs the staircase search. Every number is computed by the
code.

```python
def show(grid, indent="   "):
    for row in grid:
        print(indent + " ".join(f"{x:>3}" for x in row))


print("1. Building a grid: the aliasing trap")
shared = [[0] * 3] * 3          # three references to ONE row
separate = [[0] * 3 for _ in range(3)]
shared[0][0] = 1
separate[0][0] = 1
print("   [[0] * 3] * 3 after setting [0][0]:", shared)
print("   list comprehension after the same:  ", separate)
print("   rows are the same object:", shared[0] is shared[1], "vs", separate[0] is separate[1])

print()
print("2. Row-major order and flat indices")
rows, cols = 3, 4
grid = [[r * cols + c for c in range(cols)] for r in range(rows)]
show(grid)
flat = [x for row in grid for x in row]
print("   row-major:   ", flat)
print("   column-major:", [grid[r][c] for c in range(cols) for r in range(rows)])
for i in (0, 5, 11):
    r, c = divmod(i, cols)
    print(f"   flat index {i:>2} -> row {r}, col {c} -> value {grid[r][c]}")


def transpose(m):
    return [[m[r][c] for r in range(len(m))] for c in range(len(m[0]))]


print()
print("3. Transpose (rows become columns)")
m = [[1, 2, 3],
     [4, 5, 6]]
print("   2x3:", m)
print("   3x2:", transpose(m))
print("   zip(*m):", [list(col) for col in zip(*m)])


def rotate_clockwise(m):
    """Rotate a square matrix 90 degrees clockwise in place: transpose, then reverse each row."""
    n = len(m)
    for r in range(n):
        for c in range(r + 1, n):
            m[r][c], m[c][r] = m[c][r], m[r][c]
    for row in m:
        row.reverse()


print()
print("4. Rotate a square matrix 90 degrees clockwise in place")
sq = [[1, 2, 3],
      [4, 5, 6],
      [7, 8, 9]]
rotate_clockwise(sq)
show(sq)
original = [[r * 4 + c for c in range(4)] for r in range(4)]
copy = [row[:] for row in original]
for _ in range(4):
    rotate_clockwise(copy)
print("   four rotations give back the original:", copy == original)
row_objects = [id(row) for row in copy]
rotate_clockwise(copy)
print("   rotation reuses the same row lists:", row_objects == [id(row) for row in copy])


def spiral(m):
    out = []
    if not m:
        return out
    top, bottom, left, right = 0, len(m) - 1, 0, len(m[0]) - 1
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            out.append(m[top][c])
        top += 1
        for r in range(top, bottom + 1):
            out.append(m[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                out.append(m[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                out.append(m[r][left])
            left += 1
    return out


print()
print("5. Spiral order")
for shape in [(3, 4), (4, 4), (1, 3), (3, 1)]:
    r, c = shape
    g = [[i * c + j + 1 for j in range(c)] for i in range(r)]
    res = spiral(g)
    print(f"   {r}x{c}: {res}  (each value once: {sorted(res) == list(range(1, r * c + 1))})")


print()
print("6. Diagonals")
g = [[1, 2, 3],
     [4, 5, 6],
     [7, 8, 9]]
anti = {}
for r in range(3):
    for c in range(3):
        anti.setdefault(r + c, []).append(g[r][c])
print("   cells with equal r + c:", [anti[k] for k in sorted(anti)])
main = {}
for r in range(3):
    for c in range(3):
        main.setdefault(r - c, []).append(g[r][c])
print("   cells with equal r - c:", [main[k] for k in sorted(main)])
n = len(g)
both = sum(g[i][i] for i in range(n)) + sum(g[i][n - 1 - i] for i in range(n)) - (g[n // 2][n // 2] if n % 2 else 0)
print("   sum of both diagonals, centre counted once:", both)

DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def local_peaks(grid):
    """Cells strictly greater than each neighbour above, below, left and right."""
    rows, cols = len(grid), len(grid[0])
    peaks = []
    for r in range(rows):
        for c in range(cols):
            neighbours = [grid[r + dr][c + dc] for dr, dc in DIRECTIONS
                          if 0 <= r + dr < rows and 0 <= c + dc < cols]
            if all(grid[r][c] > v for v in neighbours):
                peaks.append((r, c, grid[r][c]))
    return peaks


print()
print("7. Neighbours with direction offsets and bounds checks")
heights = [[1, 4, 3, 1],
           [2, 1, 5, 2],
           [6, 2, 1, 7]]
show(heights)
print("   local peaks (row, col, value):", local_peaks(heights))


def staircase_search(m, target):
    """Rows and columns are both sorted ascending. Start top-right; returns (found, steps)."""
    r, c = 0, len(m[0]) - 1
    steps = 0
    while r < len(m) and c >= 0:
        steps += 1
        if m[r][c] == target:
            return True, steps
        if m[r][c] > target:
            c -= 1          # everything below in this column is larger too
        else:
            r += 1          # everything left in this row is smaller too
    return False, steps


print()
print("8. Search a matrix sorted along rows and columns")
m = [[1, 4, 7, 11, 15],
     [2, 5, 8, 12, 19],
     [3, 6, 9, 16, 22],
     [10, 13, 14, 17, 24],
     [18, 21, 23, 26, 30]]
for target in (5, 20, 30, 1):
    found, steps = staircase_search(m, target)
    print(f"   target {target:>2}: found={found}, cells looked at {steps} (of 25)")
big = [[2 * (r + 2 * c) for c in range(300)] for r in range(300)]   # even numbers only
found, steps = staircase_search(big, 601)
print(f"   300x300, odd target 601: found={found}, {steps} cells looked at, at most rows + cols = 600")
```

Output of this program:

```text
1. Building a grid: the aliasing trap
   [[0] * 3] * 3 after setting [0][0]: [[1, 0, 0], [1, 0, 0], [1, 0, 0]]
   list comprehension after the same:   [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
   rows are the same object: True vs False

2. Row-major order and flat indices
     0   1   2   3
     4   5   6   7
     8   9  10  11
   row-major:    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
   column-major: [0, 4, 8, 1, 5, 9, 2, 6, 10, 3, 7, 11]
   flat index  0 -> row 0, col 0 -> value 0
   flat index  5 -> row 1, col 1 -> value 5
   flat index 11 -> row 2, col 3 -> value 11

3. Transpose (rows become columns)
   2x3: [[1, 2, 3], [4, 5, 6]]
   3x2: [[1, 4], [2, 5], [3, 6]]
   zip(*m): [[1, 4], [2, 5], [3, 6]]

4. Rotate a square matrix 90 degrees clockwise in place
     7   4   1
     8   5   2
     9   6   3
   four rotations give back the original: True
   rotation reuses the same row lists: True

5. Spiral order
   3x4: [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]  (each value once: True)
   4x4: [1, 2, 3, 4, 8, 12, 16, 15, 14, 13, 9, 5, 6, 7, 11, 10]  (each value once: True)
   1x3: [1, 2, 3]  (each value once: True)
   3x1: [1, 2, 3]  (each value once: True)

6. Diagonals
   cells with equal r + c: [[1], [2, 4], [3, 5, 7], [6, 8], [9]]
   cells with equal r - c: [[3], [2, 6], [1, 5, 9], [4, 8], [7]]
   sum of both diagonals, centre counted once: 25

7. Neighbours with direction offsets and bounds checks
     1   4   3   1
     2   1   5   2
     6   2   1   7
   local peaks (row, col, value): [(0, 1, 4), (1, 2, 5), (2, 0, 6), (2, 3, 7)]

8. Search a matrix sorted along rows and columns
   target  5: found=True, cells looked at 5 (of 25)
   target 20: found=False, cells looked at 9 (of 25)
   target 30: found=True, cells looked at 5 (of 25)
   target  1: found=True, cells looked at 5 (of 25)
   300x300, odd target 601: found=False, 599 cells looked at, at most rows + cols = 600
```

## Step-by-Step Code Explanation

1. **The aliasing trap.** After `shared[0][0] = 1`, every row of `shared` shows the 1, because all three rows are
   the same list. The list comprehension builds separate rows.
2. **Flat indices.** Row-major order reads 0 to 11 in order; column-major reads down each column. `divmod` turns
   flat index 5 into row 1, column 1.
3. **Transpose.** The 2 by 3 matrix becomes 3 by 2, and `zip(*m)` gives the same columns.
4. **Rotation.** The 3 by 3 example matches the diagram. Four rotations return the original, and the rotation keeps
   the same row lists, which shows it worked in place.
5. **Spiral.** Each shape returns every value exactly once, including the single row and single column, which are
   the cases the boundary checks protect.
6. **Diagonals.** Grouping by `r + c` and `r - c` gives five diagonals each for a 3 by 3 grid. The two long
   diagonals add up to 25 with the centre 5 counted once.
7. **Neighbours.** A cell is a local peak if it is larger than every neighbour that exists. Corner cells have two
   neighbours, edge cells three and inner cells four, all from the same offset list. The grid has four peaks.
8. **Staircase search.** On the 5 by 5 matrix each search looks at at most 9 of the 25 cells. On a 300 by 300
   matrix of even numbers, searching for the odd 601 looks at 599 cells.

## Practical Examples

1. **Image editing.** Rotating or flipping a photo is a rotation or a row or column reversal of its pixel grid.
2. **Board games.** Tic-tac-toe and Connect Four check rows, columns and both diagonals for a winning line.
3. **Spreadsheets.** Swapping rows and columns of a table is a transpose; `zip(*rows)` does it for CSV data.
4. **Maps.** A maze or a city grid uses neighbour offsets to find paths, and diagonal offsets when moves can be
   diagonal.

## Real-World Applications

- **Graphics and imaging.** Images are pixel matrices; libraries such as Pillow and NumPy rotate, transpose and crop
  them with the same index rules, usually in row-major memory.
- **Scientific computing.** NumPy arrays store matrices in one block of memory in row-major (C) order by default, or
  column-major (Fortran) order on request, and walking them in storage order is much faster.
- **Graphs.** An adjacency matrix stores which vertices are connected; row `u` lists the neighbours of `u`.
- **Dynamic programming.** Edit distance and longest common subsequence fill a 2-D table cell by cell.
- **Games and robotics.** Occupancy grids record which cells of a map are free, and path planners search them with
  neighbour offsets.

## Common Mistakes

1. **`[[0] * cols] * rows`.** All rows are the same list. Use a list comprehension.
2. **Mixing up rows and columns.** `len(grid)` is the number of rows and `len(grid[0])` the number of columns;
   `grid[r][c]` puts the row first.
3. **Reading `grid[0]` on an empty grid.** Check `if not grid or not grid[0]` first.
4. **Forgetting bounds checks.** In Python `grid[-1]` does not fail; it silently reads the last row. Check
   `0 <= nr < rows` rather than relying on an error.
5. **Swapping every pair in an in-place transpose.** Swap only `c > r`, or the second swap undoes the first.
6. **Adding a lone row or column twice in a spiral.** Check the boundaries before the bottom and left walks.

## Limitations

- **Lists of lists are not true 2-D arrays.** Each row is a separate object, so rows can have different lengths and
  there is no single block of memory. For heavy numerical work, NumPy arrays are faster and smaller.
- **Rows can be ragged.** Code that assumes `len(grid[0])` for every row breaks on uneven rows; check or normalise
  input first.
- **In-place rotation needs a square.** A non-square matrix changes shape when rotated, so it needs a new matrix.
- **Sparse grids waste memory.** A huge grid that is mostly empty is better stored as a dictionary of
  `(r, c) -> value`.

## Comparison with Related Concepts

| Representation | Access | Memory | Good for |
|---|---|---|---|
| List of lists | `g[r][c]`, \( O(1) \) | one list per row | general grids, ragged rows |
| Flat list, row-major | `g[r * C + c]`, \( O(1) \) | one list | fixed-size grids, 1-D tools |
| Dictionary of cells | `g[(r, c)]`, average \( O(1) \) | only stored cells | sparse or unbounded grids |
| NumPy array | `g[r, c]`, \( O(1) \) | one block of memory | numerical work, vector operations |

| Search on an \( R \times C \) matrix | Cells read | Needs |
|---|---|---|
| Every cell | \( RC \) | nothing |
| Binary search each row | \( R \log C \) | sorted rows |
| Staircase | \( R + C - 1 \) | sorted rows and columns |
| One binary search on flat indices | \( \log(RC) \) | fully sorted in row-major order |

## Interview Questions

1. **Rotate an \( n \times n \) matrix 90 degrees clockwise in place.** Transpose by swapping above the diagonal,
   then reverse each row. \( O(n^2) \) time, \( O(1) \) extra memory.
2. **Return the elements in spiral order.** Four boundaries, four walks per lap, and checks before the bottom and left
   walks.
3. **Search a matrix whose rows and columns are sorted.** Start at the top-right; move left when the value is too
   big and down when too small. \( O(R + C) \).
4. **Why does `[[0] * 3] * 3` behave strangely?** It repeats one row reference three times, so all rows change
   together.
5. **How do you visit the 8 neighbours of a cell?** Loop over the 8 offsets and keep those inside the grid.

## Mini Assignment

1. Write `rotate_anticlockwise(m)` in place and check that one clockwise and one anticlockwise turn give back the
   original.
2. Write `set_zeroes(m)`: when a cell is 0, set its whole row and column to 0, using \( O(1) \) extra memory by
   recording marks in the first row and column.
3. Write `diagonal_order(m)` that returns the values in zigzag diagonal order, and test it on 1 by 4, 4 by 1 and
   3 by 3 grids.
4. Write `count_islands(grid)` that counts groups of connected 1s using the four neighbour offsets.

## Summary

- A grid is a list of rows; build it with `[[0] * cols for _ in range(rows)]`.
- Row-major flat index: \( i = rC + c \), with `divmod(i, C)` to go back.
- Clockwise rotation in place: transpose (swap above the diagonal), then reverse each row.
- Spiral order: four boundaries, with checks before the bottom and left walks.
- Diagonals share `r + c` or `r - c`; neighbours come from an offset list with bounds checks.
- A matrix sorted along rows and columns is searched from the top-right in \( O(R + C) \).

## Further Reading

- Python documentation, [Nested list comprehensions](https://docs.python.org/3/tutorial/datastructures.html#nested-list-comprehensions).
- Python documentation, [zip](https://docs.python.org/3/library/functions.html#zip).
- NumPy documentation, [The N-dimensional array (ndarray)](https://numpy.org/doc/stable/reference/arrays.ndarray.html).
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 4th
  edition, MIT Press (matrix operations).
