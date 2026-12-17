"""Cut and indexed integral-flow certificates for directed series-parallel networks."""
from dataclasses import dataclass
from typing import Iterable

Token = tuple[str, int] | str


@dataclass(frozen=True, slots=True)
class _Entry:
    flow: int
    op: str
    left: int = -1
    right: int = -1
    label: str = ""


class Network:
    """A two-terminal directed network specified in postfix order.

    (label, capacity) contributes one edge. S joins consecutive networks in
    series, P in parallel. Labels are nonempty, distinct strings and capacities
    are nonnegative integers. No loops or shared subexpressions are implied.
    """

    __slots__ = ("_entries",)

    def __init__(self, tokens: Iterable[Token]):
        entries: list[_Entry] = []
        labels: set[str] = set()
        stack: list[int] = []
        for t in tokens:
            if isinstance(t, tuple) and len(t) == 2:
                label, cap = t
                if type(label) is not str or not label or label in labels:
                    raise ValueError("expected a unique nonempty edge name")
                if type(cap) is not int or cap < 0:
                    raise ValueError("capacity must be a nonnegative integer")
                labels.add(label)
                entry = _Entry(cap, "E", label=label)
            elif type(t) is str and t in ("S", "P"):
                if len(stack) < 2:
                    raise ValueError("operator without two operands")
                b, a = stack.pop(), stack.pop()
                u, v = entries[a].flow, entries[b].flow
                entry = _Entry(min(u, v) if t == "S" else u + v, t, a, b)
            else:
                raise ValueError("expected an edge, S, or P")
            stack.append(len(entries))
            entries.append(entry)
        if len(stack) != 1:
            raise ValueError("expected one complete network")
        self._entries = tuple(entries)

    @property
    def value(self) -> int:
        """Maximum integral flow, also the minimum cut capacity."""
        return self._entries[-1].flow

    def cut(self) -> tuple[str, ...]:
        """Names of edges in a minimum cut. Prefer left on series ties."""
        stack = [len(self._entries) - 1]
        answer: list[str] = []
        while stack:
            item = self._entries[stack.pop()]
            a, b = item.left, item.right
            if item.op == "E":
                answer.append(item.label)
            elif item.op == "S":
                stack.append(a if self._entries[a].flow <= self._entries[b].flow else b)
            else:
                stack.extend((b, a))
        return tuple(answer)

    def route(self, index: int) -> tuple[tuple[str, int], ...]:
        """Route of unit index, using zero-based capacity slots on each edge."""
        if type(index) is not int:
            raise TypeError("index must be an integer")
        if not 0 <= index < self.value:
            raise IndexError("no such flow unit")
        stack = [(len(self._entries) - 1, index)]
        answer: list[tuple[str, int]] = []
        while stack:
            pos, i = stack.pop()
            item = self._entries[pos]
            a, b = item.left, item.right
            if item.op == "E":
                answer.append((item.label, i))
            elif item.op == "S":
                stack.extend(((b, i), (a, i)))
            else:
                left = self._entries[a].flow
                stack.append((a, i) if i < left else (b, i - left))
        return tuple(answer)
