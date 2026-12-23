"""Weighted interval scheduling with explicit binary search and reconstruction."""
from dataclasses import dataclass
from .greedy import sorted_bookings

@dataclass
class WeightedResult:
    accepted: list
    total_revenue: int
    dp: list[int]
    predecessors: list[int]

def predecessor_binary(finishes, start, i):
    """Search [0,i); return number of eligible finishes (1-based DP index)."""
    lo, hi = 0, i
    while lo < hi:
        mid = (lo + hi)//2
        if finishes[mid] <= start:
            lo = mid + 1
        else:
            hi = mid
    return lo

def predecessor_linear(finishes, start, i):
    for j in range(i-1, -1, -1):
        if finishes[j] <= start:
            return j+1
    return 0

def weighted_schedule(jobs, search="binary"):
    ordered = sorted_bookings(jobs)
    if search not in ("binary", "linear"):
        raise ValueError("Unknown predecessor search")
    find = predecessor_binary if search == "binary" else predecessor_linear
    n = len(ordered)
    finishes = [j.end_time for j in ordered]
    p = [0] + [find(finishes, j.start_time, i) for i,j in enumerate(ordered)]
    dp = [0]*(n+1)
    # dp[i] = max(skip i, revenue_i + optimum of compatible prefix).
    for i,j in enumerate(ordered, 1):
        dp[i] = max(dp[i-1], j.revenue_usd + dp[p[i]])
    accepted = []
    i = n
    while i > 0:
        j = ordered[i-1]
        if j.revenue_usd + dp[p[i]] > dp[i-1]:
            accepted.append(j)
            i = p[i]
        else:
            i -= 1
    return WeightedResult(accepted[::-1], dp[-1], dp, p)

def revenue_gap(greedy_revenue, optimal_revenue):
    return 100*(optimal_revenue-greedy_revenue)/optimal_revenue if optimal_revenue else 0.0
