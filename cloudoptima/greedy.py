"""Single CPU, all batch jobs available initially, non-preemptive."""
from dataclasses import dataclass
from .models import BatchJob, Booking

@dataclass
class BatchResult:
    strategy: str
    order: list[str]
    waiting_ms: list[int]
    finish_ms: list[int]
    average_wait_ms: float
    average_turnaround_ms: float

def batch_schedule(jobs: list[BatchJob], strategy="SJF"):
    if len({j.job_id for j in jobs}) != len(jobs) or any(not j.job_id or j.duration_ms <= 0 for j in jobs):
        raise ValueError("Batch jobs require unique IDs and positive duration.")
    if strategy == "FCFS":
        ordered = list(jobs)
    elif strategy == "SJF":
        ordered = sorted(jobs, key=lambda j: j.duration_ms)
    elif strategy == "LJF":
        ordered = sorted(jobs, key=lambda j: -j.duration_ms)
    else:
        raise ValueError("Unknown strategy")
    waiting, finish = [], []
    clock = 0
    for j in ordered:
        waiting.append(clock)
        clock += j.duration_ms
        finish.append(clock)
    n = len(jobs)
    return BatchResult(strategy, [j.job_id for j in ordered], waiting, finish,
                       sum(waiting)/n if n else 0, sum(finish)/n if n else 0)

def sorted_bookings(jobs):
    if len({j.job_id for j in jobs}) != len(jobs) or any(not j.job_id or j.start_time >= j.end_time or j.revenue_usd < 0 for j in jobs):
        raise ValueError("Bookings need unique IDs, start < end and nonnegative revenue.")
    return sorted(jobs, key=lambda j: (j.end_time, j.start_time, j.job_id))

def activity_selection(jobs: list[Booking]):
    chosen = []
    for j in sorted_bookings(jobs):
        if not chosen or chosen[-1].end_time <= j.start_time:
            chosen.append(j)
    return chosen
