"""Kahn + longest path in a DAG, both O(V+E)."""
from collections import deque
from dataclasses import dataclass
from .models import Task

class DependencyCycle(ValueError):
    def __init__(self, cycle):
        self.cycle = cycle
        super().__init__("Dependency cycle: " + " -> ".join(cycle))

@dataclass
class WorkflowResult:
    order: list[str]
    est: dict[str, int]
    eft: dict[str, int]
    makespan: int
    critical_path: list[str]

def find_cycle(adj, remaining):
    """Iterative DFS, return the actual closed cycle (not just blocked vertices)."""
    color = {}
    for root in remaining:
        if root in color:
            continue
        color[root] = 1
        path = [root]
        positions = {root: 0}
        stack = [(root, iter(adj[root]))]
        while stack:
            u, children = stack[-1]
            v = next(children, None)
            if v is None:
                color[u] = 2
                stack.pop()
                positions.pop(u)
                path.pop()
            elif v not in remaining or color.get(v) == 2:
                continue
            elif color.get(v) == 1:
                return path[positions[v]:] + [v]
            else:
                color[v] = 1
                positions[v] = len(path)
                path.append(v)
                stack.append((v, iter(adj[v])))
    raise RuntimeError("Expected a cycle")

def schedule(tasks: list[Task]) -> WorkflowResult:
    durations = {t.task_id: t.duration_ms for t in tasks}
    if len(durations) != len(tasks) or any(not t.task_id or t.duration_ms <= 0 for t in tasks):
        raise ValueError("Tasks require unique nonempty IDs and positive duration.")
    adj = {u: [] for u in durations}
    degree = dict.fromkeys(durations, 0)
    for t in tasks:
        if len(set(t.dependencies)) != len(t.dependencies):
            raise ValueError("Duplicate dependency: " + t.task_id)
        for u in t.dependencies:
            if u not in adj:
                raise ValueError("Unknown dependency: " + u)
            adj[u].append(t.task_id)
            degree[t.task_id] += 1
    q = deque(u for u in degree if degree[u] == 0)
    est = dict.fromkeys(durations, 0)
    parent = {}
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            candidate = est[u] + durations[u]
            if candidate > est[v]:
                est[v] = candidate
                parent[v] = u
            degree[v] -= 1
            if degree[v] == 0:
                q.append(v)
    if len(order) != len(tasks):
        raise DependencyCycle(find_cycle(adj, {u for u in degree if degree[u] > 0}))
    eft = {u: est[u]+durations[u] for u in order}
    if not order:
        return WorkflowResult([], {}, {}, 0, [])
    last = max(order, key=eft.get)
    path = [last]
    while path[-1] in parent:
        path.append(parent[path[-1]])
    return WorkflowResult(order, est, eft, eft[last], path[::-1])
