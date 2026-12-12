"""Interview questions for Linked Lists (linear_structures.linked_lists.*)."""
from exercises.interview_bank import maker

L = maker("linked_lists")
SLL = "linear_structures.linked_lists.singly_linked"
DLL = "linear_structures.linked_lists.doubly_linked"
FSP = "linear_structures.linked_lists.fast_slow_pointers"
LM = "linear_structures.linked_lists.list_manipulation"

QUESTIONS = [
    L("remove_all", "coding", "beginner",
      "Given the head of a singly linked list and a value `val`, remove every node holding `val` and return the new "
      "head. Use O(1) extra space.",
      """
Walk with a pointer `prev` that stays one node behind the node being examined, starting from a **dummy** node placed
in front of the head:

```python-norun
def remove_all(head, val):
    dummy = ListNode(0, head)
    prev = dummy
    while prev.next is not None:
        if prev.next.val == val:
            prev.next = prev.next.next     # unlink; do not move, the new next may match too
        else:
            prev = prev.next
    return dummy.next
```

- The dummy gives the head a predecessor, so removing the head is the same code as removing any other node, and a
  list where every node matches correctly becomes empty.
- After unlinking, `prev` stays put. Moving on would skip a matching node right after the removed one.
- Each node is examined once: O(n) time, O(1) extra space.

A recursive version (`head.next = remove_all(head.next, val)`) is shorter but uses one stack frame per node, so it
raises `RecursionError` on long lists in Python.
""",
      topics=[SLL],
      followups=["How would you remove only the first match?",
                 "How would you remove every node whose value appears more than once in a sorted list?",
                 "What changes if the list is doubly linked?"],
      practice={"python": "dsa.ll.remove_all"}),
    L("design_linked_list", "coding", "intermediate",
      "Design a singly linked list class with `get(i)`, `add_at_head`, `add_at_tail`, `add_at_index(i, v)` and "
      "`delete_at_index(i)`. Which fields would you keep, and what does each operation cost?",
      """
Keep three fields:

- a **dummy** node before the first real node, so every index, including 0, has a predecessor;
- a **tail** pointer to the last node, so `add_at_tail` is O(1);
- a **size** counter, so `len` is O(1) and an invalid index is rejected without walking.

Write one helper, `_before(i)`, that walks from the dummy to the node just before index `i`. Then:

| Operation | How | Cost |
|---|---|---|
| `get(i)` | check `0 <= i < size`, then `_before(i).next.val` | O(i) |
| `add_at_head(v)` | same as `add_at_index(0, v)` | O(1) |
| `add_at_tail(v)` | `tail.next = Node(v)`, move `tail` | O(1) |
| `add_at_index(i, v)` | `i == size` appends; otherwise link after `_before(i)` | O(i) |
| `delete_at_index(i)` | `prev = _before(i)`; unlink `prev.next` | O(i) |

The case most solutions get wrong is **deleting the last node**: `tail` must move back to `prev`. If it does not,
the next `add_at_tail` links a node after one that is no longer in the list, and the new value is lost. Also keep
`size` correct on every path, since `get` relies on it.
""",
      topics=[SLL],
      followups=["How would `delete_at_index` for the last node become O(1)?",
                 "How would you add `pop_back` cheaply?",
                 "When would you use `collections.deque` instead of writing this class?"],
      practice={"python": "dsa.ll.linked_list_class"}),
    L("lru_cache", "coding", "intermediate",
      "Design an LRU (least recently used) cache with a fixed capacity, where `get(key)` and `put(key, value)` are "
      "both O(1). What data structures do you use, and what are the tricky cases?",
      """
Combine two structures:

- a **dict** from key to node, to find any entry in O(1) on average;
- a **doubly linked list** of nodes in order of use, least recent at the front and most recent at the back, so a
  node can be unlinked and moved in O(1). Two sentinel nodes at the ends remove the empty-list special cases.

Operations:

- `get(key)`: if the key is missing return -1. Otherwise unlink its node, link it at the back, return the value.
- `put(key, value)`: if the key exists, update the value and move the node to the back; **nothing is evicted**.
  Otherwise, if the cache is full, remove the node after the front sentinel and delete its key from the dict, then
  add a new node at the back and in the dict.

Tricky cases:

- The node must store its **key**, or eviction cannot delete the dict entry.
- A successful `get` counts as a use; forgetting to move the node makes the cache evict the wrong key.
- Updating an existing key in a full cache must not evict anything.
- A Python list for the order looks simpler but makes every use O(capacity), because `list.remove` scans.

In Python, `OrderedDict` with `move_to_end` and `popitem(last=False)` gives the same behaviour, because it is built
exactly this way; interviewers usually want to see the dict plus linked list version.
""",
      topics=[DLL],
      followups=["How would you make the cache safe to use from several threads?",
                 "How would an LFU (least frequently used) cache differ?",
                 "How would you add an expiry time to each entry?"],
      practice={"python": "dsa.dll.lru_cache"}),
    L("why_doubly", "comparison", "beginner",
      "When would you choose a doubly linked list over a singly linked list, and what does it cost?",
      """
Choose a doubly linked list when you need to:

- **remove a node you already hold** in O(1), for example a node found through a dict, as in an LRU cache;
- **insert before** a node you hold in O(1);
- **remove from the end** in O(1) (the last node's predecessor is stored);
- **walk backwards**, as in browser history or an editor's cursor.

A singly linked list can only reach a predecessor by walking from the head, so each of these is O(n) there.

The costs:

- **Memory:** every node stores one more reference.
- **Complexity:** every insert and delete updates both directions, roughly twice as many links to get right, and a
  bug can leave the list correct one way and broken the other.

If you only add and remove at the front, as in a stack, a singly linked list (or a Python list) is enough. For a
queue or deque in Python, `collections.deque` is already a doubly linked structure written in C.
""",
      topics=[DLL, SLL],
      followups=["How does a sentinel node simplify a doubly linked list?",
                 "Could you get O(1) deletion of a given node in a singly linked list by copying the next node's value "
                 "into it? When does that trick fail?"]),
    L("cycle_start", "coding", "intermediate",
      "Given the head of a linked list that may contain a cycle, return the node where the cycle begins, or `None`. "
      "Use O(1) extra space, and explain why your method works.",
      """
Use **Floyd's cycle detection** in two phases.

```python-norun
def cycle_start(head):
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            break
    else:
        return None                  # fast reached the end: no cycle
    slow = head
    while slow is not fast:
        slow, fast = slow.next, fast.next
    return slow
```

**Why phase 1 meets.** Once both pointers are in the cycle, fast gains one node per round, so the gap closes by
exactly one each round and reaches zero within one lap.

**Why phase 2 finds the start.** Let the tail have mu nodes and the cycle lambda. If they meet after t rounds, fast
has walked 2t and slow t, and both are at the same node, so t is a multiple of lambda. A pointer from the head
reaches the start after mu steps. The pointer at the meeting point is t steps along the walk, so after mu more steps
it is at mu + t, the start plus whole laps. They meet exactly at the start.

**Cost.** O(mu + lambda) time and two references. A set of visited nodes is simpler and also O(mu + lambda) time,
but it uses O(mu + lambda) memory.
""",
      topics=[FSP],
      followups=["How would you find the length of the cycle?",
                 "How would you break the cycle so the list ends in None?",
                 "What is Brent's algorithm and why can it be faster?"],
      practice={"python": "dsa.fs.cycle_start"}),
    L("find_duplicate", "coding", "advanced",
      "An array `nums` holds n + 1 integers, each between 1 and n, and exactly one value repeats. Find it in O(n) "
      "time and O(1) extra space without changing the array.",
      """
Read the array as a linked list: index `i` is a node whose `next` is `nums[i]`, and start at index 0.

- Every value is between 1 and n, so following `next` never leaves the array, and since there are finitely many
  indices the walk must enter a **cycle**.
- The repeated value v is the `next` of two different indices. The walk from 0 reaches v once along its tail and
  again from inside the cycle, so v is exactly where the cycle starts.
- Index 0 is never a value, so it is on the tail, which makes it a safe start.

So the answer is the cycle start, found with Floyd's two phases on integers:

```python-norun
def find_duplicate(nums):
    slow = fast = 0
    while True:
        slow, fast = nums[slow], nums[nums[fast]]
        if slow == fast:
            break
    slow = 0
    while slow != fast:
        slow, fast = nums[slow], nums[fast]
    return slow
```

O(n) time, two integers of extra space, and `nums` is only read. Compare: a set is O(n) space; sorting changes the
array (or copies it); binary search on the value range, counting how many values are at most the middle, is O(1)
space but O(n log n) time.
""",
      topics=[FSP],
      followups=["Why must the walk start at index 0 rather than index 1?",
                 "Describe the O(n log n) binary-search-on-values solution.",
                 "What if several values could repeat?"],
      practice={"python": "dsa.fs.find_duplicate"}),
    L("reverse_between", "coding", "intermediate",
      "Reverse the nodes of a singly linked list from position `left` to position `right` (counting from 1) in one "
      "pass, and return the head. Use O(1) extra space and relink the nodes rather than swapping values.",
      """
Use a **dummy** node in front of the head, walk to the node just before the section, reverse the section with the
usual three pointers, then reconnect both ends:

```python-norun
def reverse_between(head, left, right):
    dummy = ListNode(0, head)
    before = dummy
    for _ in range(left - 1):
        before = before.next
    start = before.next                # becomes the section's last node
    prev, cur = None, start
    for _ in range(right - left + 1):
        nxt = cur.next
        cur.next = prev
        prev, cur = cur, nxt
    before.next = prev                 # front -> new first node of the section
    start.next = cur                   # new last node -> the rest of the list
    return dummy.next
```

- The dummy gives position 1 a predecessor, so `left = 1` is not a special case. Without it, the function must
  return the section's new first node as the head in that case.
- After the loop, `prev` is the old node at `right` and `cur` is the node after the section (or `None`).
- Both reconnections are needed: forgetting `start.next = cur` cuts off the rest of the list.

**Cost.** O(right) time (walk to the section, then one write per node in it) and O(1) extra space. Swapping values
is a different answer: it breaks outside references to the nodes and, done by walking to each position, is O(n^2).
""",
      topics=[LM],
      followups=["How would you reverse every group of k nodes, leaving a short last group as it is?",
                 "What changes for a doubly linked list?",
                 "How would you rotate the list right by k places?"],
      practice={"python": "dsa.lm.reverse_between"}),
    L("merge_k", "comparison", "intermediate",
      "You have k sorted linked lists with N nodes in all. Compare three ways to merge them: one after another, in "
      "pairs, and with a heap. Give the time and extra space of each.",
      """
**One after another.** Merge list 1 with list 2, then the result with list 3, and so on. The result grows, and its
nodes are compared again at every later step. With k lists of length L, step i costs up to iL - 1 comparisons, so
the total is about Lk^2/2 = Nk/2: **O(Nk)** time, O(1) extra space.

**In pairs.** Merge 1 with 2, 3 with 4, ..., then merge the results in pairs again. Each round compares at most N
times and the number of lists halves, so there are ceil(log2 k) rounds: **O(N log k)** time. Done iteratively with
a two-list merge that relinks nodes, the extra space is O(k) for the list of heads (O(1) if you merge in place in
that list). A recursive merge uses one frame per node and fails on long lists in Python.

**With a heap.** Keep each list's front node in a min-heap of `(value, list number, node)`. Pop the smallest,
attach it, push its successor. Each node is pushed and popped once at O(log k): **O(N log k)** time, **O(k)** extra
space. The list number breaks ties so two nodes are never compared, which would raise `TypeError`.

**Numbers from the lesson.** For 256 lists of 20 values (N = 5120), one after another took 628,394 comparisons and
in pairs 40,469, under N log2 k = 40,960.

**Which to choose.** The heap is the usual interview answer and suits streams (it needs only the front of each
list, as in `heapq.merge`). Merging in pairs needs no extra structure and is the merge step of a bottom-up merge
sort. One after another is fine only when k is very small.
""",
      topics=[LM],
      followups=["How does heapq.merge work, and why is it lazy?",
                 "How would you merge k sorted files that do not fit in memory?",
                 "Is the heap method stable? How would you make it stable?"],
      practice={"python": "dsa.lm.merge_k"}),
]
