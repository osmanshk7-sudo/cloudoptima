"""Immutable input records; time intervals are half-open [start, end)."""
from dataclasses import dataclass
import csv
from pathlib import Path

@dataclass(frozen=True)
class Task:
    task_id: str
    duration_ms: int
    dependencies: tuple[str, ...] = ()

@dataclass(frozen=True)
class Booking:
    job_id: str
    start_time: int
    end_time: int
    revenue_usd: int

@dataclass(frozen=True)
class BatchJob:
    job_id: str
    duration_ms: int

@dataclass(frozen=True)
class Telemetry:
    timestamp: int
    cpu_delta: int

def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for record in reader:
            if None in record.values():
                raise ValueError(f"Ligne {reader.line_num} incomplète dans {Path(path).name}")
            yield record

def tasks_csv(path):
    return [Task(r["task_id"], int(r["duration_ms"]), tuple(x.strip() for x in r["dependencies"].split(";") if x.strip())) for r in rows(path)]

def bookings_csv(path):
    return [Booking(r["job_id"], int(r["start_time"]), int(r["end_time"]), int(r["revenue_usd"])) for r in rows(path)]

def batch_csv(path):
    return [BatchJob(r["job_id"], int(r["duration_ms"])) for r in rows(path)]

def telemetry_csv(path):
    records = [Telemetry(int(r["timestamp"]), int(r["cpu_delta"])) for r in rows(path)]
    if any(a.timestamp >= b.timestamp for a,b in zip(records, records[1:])):
        raise ValueError("Telemetry timestamps must be strictly increasing.")
    return records

def write_csv(path, records, fields):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(fields)
        writer.writerows(records)
