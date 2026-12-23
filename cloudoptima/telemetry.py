"""Maximum non-empty subarray and merge sort of telemetry records."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Burst:
    start_idx: int
    end_idx: int
    max_sum: int

def best(*bursts):
    # Equal sums: earliest start, then earliest end.
    return max(bursts, key=lambda b: (b.max_sum, -b.start_idx, -b.end_idx))

def max_subarray_dc(a):
    if not a:
        raise ValueError("CPU series must be nonempty.")
    def solve(lo, hi):
        if lo == hi:
            return Burst(lo, hi, a[lo])
        mid = (lo+hi)//2
        left = solve(lo, mid)
        right = solve(mid+1, hi)
        x = 0
        lsum, start = a[mid], mid
        for i in range(mid, lo-1, -1):
            x += a[i]
            if x >= lsum:
                lsum, start = x, i
        x = 0
        rsum, end = a[mid+1], mid+1
        for j in range(mid+1, hi+1):
            x += a[j]
            if x > rsum:
                rsum, end = x, j
        return best(left, right, Burst(start, end, lsum+rsum))
    return solve(0, len(a)-1)

def kadane(a):
    if not a:
        raise ValueError("CPU series must be nonempty.")
    current = a[0]
    start = 0
    result = Burst(0,0,a[0])
    for i in range(1,len(a)):
        if current < 0:
            current, start = a[i], i
        else:
            current += a[i]
        if (current, -start, -i) > (result.max_sum, -result.start_idx, -result.end_idx):
            result = Burst(start,i,current)
    return result

def merge_sort(records, key=lambda x: x):
    """Stable merge sort, O(n log n) time and O(n) extra space."""
    if len(records) <= 1:
        return list(records)
    mid = len(records)//2
    left = merge_sort(records[:mid], key)
    right = merge_sort(records[mid:], key)
    result = []
    i = j = 0
    while i<len(left) and j<len(right):
        if key(left[i]) <= key(right[j]):
            result.append(left[i]); i += 1
        else:
            result.append(right[j]); j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

def aggregate_and_rank(shards, k=10):
    """Sum deltas at equal timestamps across shards; rank largest net deltas."""
    from .models import Telemetry
    totals = {}
    for shard in shards:
        for r in shard:
            totals[r.timestamp] = totals.get(r.timestamp, 0)+r.cpu_delta
    ordered = merge_sort([Telemetry(t,d) for t,d in totals.items()], key=lambda r:r.timestamp)
    rank = merge_sort(ordered, key=lambda r:(-r.cpu_delta,r.timestamp))
    return ordered, rank[:k]
