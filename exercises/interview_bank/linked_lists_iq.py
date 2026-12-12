"""Interview questions for Linked Lists (linear_structures.linked_lists.*)."""
from exercises.interview_bank import maker

L = maker("linked_lists")
SLL = "linear_structures.linked_lists.singly_linked"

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
]
