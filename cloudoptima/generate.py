"""Seeded synthetic workloads; no external/real data."""
import random
from pathlib import Path
from .models import Task, Booking, BatchJob, Telemetry, write_csv

def random_dag(n, seed=42, fan_in=3, cycle=False):
    if n < 0 or fan_in < 0 or (cycle and n < 2):
        raise ValueError("Invalid DAG generator parameters")
    r = random.Random(seed)
    tasks = []
    for v in range(n):
        parents = sorted(r.sample(range(v), min(v, r.randint(0,fan_in))))
        if cycle and v == 1:
            parents = [0]
        deps = tuple(f"T{u}" for u in parents)
        if cycle and v == 0:
            deps = ("T1",)
        tasks.append(Task(f"T{v}",r.randint(1,1000),deps))
    return tasks

def random_bookings(n, seed=42):
    r = random.Random(seed)
    out = []
    for i in range(n):
        start = r.randrange(max(1,n//4))
        out.append(Booking(f"B{i}",start,start+r.randint(1,40),r.randint(1,500)))
    return out

def random_batch(n, seed=42):
    r = random.Random(seed)
    return [BatchJob(f"J{i}",r.randint(1,1000)) for i in range(n)]

def random_cpu(n, seed=42):
    r = random.Random(seed)
    return [Telemetry(i,r.randint(-12,12)+(3 if n//3 <= i < n//3+n//20 else 0)) for i in range(n)]

def save_tasks(path, tasks):
    write_csv(path, ((t.task_id,t.duration_ms,";".join(t.dependencies)) for t in tasks), ("task_id","duration_ms","dependencies"))

def save_bookings(path, jobs):
    write_csv(path, ((j.job_id,j.start_time,j.end_time,j.revenue_usd) for j in jobs), ("job_id","start_time","end_time","revenue_usd"))

def save_batch(path, jobs):
    write_csv(path, ((j.job_id,j.duration_ms) for j in jobs), ("job_id","duration_ms"))

def save_cpu(path, recs):
    write_csv(path, ((r.timestamp,r.cpu_delta) for r in recs), ("timestamp","cpu_delta"))

def generate_all(directory="data", seed=42, full=False):
    d=Path(directory)
    save_tasks(d/"dag_tasks.csv", [Task("A",2000),Task("B",3000,("A",)),Task("C",4000,("A",)),Task("D",6000,("B","C")),Task("E",2000,("D",))])
    save_tasks(d/"dag_cycle.csv",random_dag(10,seed,cycle=True))
    save_bookings(d/"bookings.csv",[Booking("A",8,10,50),Booking("B",9,12,300),Booking("C",10,11,40),Booking("D",11,13,60)])
    save_batch(d/"batch_jobs.csv",[BatchJob("A",8000),BatchJob("B",2000),BatchJob("C",5000),BatchJob("D",1000)])
    save_cpu(d/"cpu_deltas.csv",[Telemetry(i,v) for i,v in enumerate([-4,3,-1,5,-2,4,-7,2])])
    save_cpu(d/"cpu_server_a.csv", [Telemetry(0,2),Telemetry(1,-1),Telemetry(2,5),Telemetry(3,1)])
    save_cpu(d/"cpu_server_b.csv", [Telemetry(0,-4),Telemetry(1,3),Telemetry(2,2),Telemetry(3,-2)])
    if full:
        for n in [100,1000,10000,50000]:
            save_bookings(d/f"bookings_{n}.csv",random_bookings(n,seed))
        save_tasks(d/"dag_tasks_10000.csv",random_dag(10000,seed))
        save_cpu(d/"cpu_deltas_500000.csv",random_cpu(500000,seed))
