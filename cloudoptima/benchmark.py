"""Reproducible measured curves. Generation is excluded from timing."""
import csv
import math
import statistics
import time
from pathlib import Path
from .generate import random_dag, random_bookings, random_batch, random_cpu
from .models import Booking
from .graph import schedule
from .greedy import batch_schedule, activity_selection
from .weighted import weighted_schedule, revenue_gap
from .telemetry import max_subarray_dc, kadane, merge_sort

def timed(fn, repeats=3):
    times=[]
    for _ in range(repeats):
        t=time.perf_counter()
        value=fn()
        times.append((time.perf_counter()-t)*1000)
    return value,statistics.median(times)

def run_benchmarks(out="results", quick=False, seed=42):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    rows=[]
    def record(module,algo,n,ms,**extra):
        rows.append(dict(module=module,algorithm=algo,n=n,runtime_ms=round(ms,6),**extra))
    for n in ([100,1000] if quick else [100,1000,10000,50000]):
        for fan in (2,8):
            tasks=random_dag(n,seed,fan)
            edges=sum(len(t.dependencies) for t in tasks)
            res,ms=timed(lambda:schedule(tasks))
            record("graph",f"Kahn+CP fan={fan}",n,ms,edges=edges,makespan_ms=res.makespan)
        jobs=random_batch(n,seed)
        waits=[]
        for alg in ("FCFS","SJF","LJF"):
            res,ms=timed(lambda:batch_schedule(jobs,alg))
            waits.append(res.average_wait_ms)
            record("batch",alg,n,ms,average_wait_ms=res.average_wait_ms)
        assert waits[1]<=min(waits[0],waits[2])
        jobs=random_bookings(n,seed)
        gr,gm=timed(lambda:activity_selection(jobs))
        dp,dm=timed(lambda:weighted_schedule(jobs))
        gr_rev=sum(j.revenue_usd for j in gr)
        assert dp.total_revenue>=gr_rev
        record("booking","Activity Selection",n,gm,revenue=gr_rev,accepted=len(gr),gap_pct=revenue_gap(gr_rev,dp.total_revenue))
        record("booking","Weighted DP",n,dm,revenue=dp.total_revenue,accepted=len(dp.accepted),gap_pct=0)
    # Adversarial overlap forces a full backwards scan for every job.
    for n in ([100,500] if quick else [100,500,1000,3000,5000]):
        jobs=[Booking(str(i),0,i+1,1+i%100) for i in range(n)]
        a,ms=timed(lambda:weighted_schedule(jobs,"binary"))
        b,ml=timed(lambda:weighted_schedule(jobs,"linear"))
        assert a.total_revenue==b.total_revenue
        record("search","Binary DP",n,ms)
        record("search","Linear DP",n,ml)
    for n in ([1000,10000] if quick else [1000,10000,50000,100000,500000]):
        arr=[t.cpu_delta for t in random_cpu(n,seed)]
        a,ms=timed(lambda:max_subarray_dc(arr))
        b,ml=timed(lambda:kadane(arr))
        assert a==b
        record("cpu","Divide & Conquer",n,ms,max_sum=a.max_sum)
        record("cpu","Kadane",n,ml,max_sum=b.max_sum)
        _,sortms=timed(lambda:merge_sort(arr))
        record("telemetry","Merge Sort",n,sortms)
    fields=["module","algorithm","n","runtime_ms","edges","makespan_ms","average_wait_ms","revenue","accepted","gap_pct","max_sum"]
    with (out/"benchmark.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    return rows

BOUNDS={"n":lambda n:n,"n log n":lambda n:n*math.log2(n),"n²":lambda n:n*n}

def theoretical_bound(module,algo):
    if algo=="Linear DP": return "n²"
    if module=="graph" or algo in ("FCFS","Kadane"): return "n"
    return "n log n"

def plot_results(rows,out="results"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"axes.prop_cycle":plt.cycler(color=["#5B2A6E","#B57EDC","#8E6C8A"]),"font.family":"serif"})
    out=Path(out)
    for module in ["graph","batch","booking","search","cpu","telemetry"]:
        group=[r for r in rows if r["module"]==module]
        fig,ax=plt.subplots(figsize=(7.6,4.0))
        for alg in dict.fromkeys(r["algorithm"] for r in group):
            records=[r for r in group if r["algorithm"]==alg]
            sizes=[r["n"] for r in records]; times=[r["runtime_ms"] for r in records]
            line,=ax.plot(sizes,times,marker="o",label=alg)
            # Theoretical curve c*f(n), with c fitted on the largest size.
            name=theoretical_bound(module,alg); f=BOUNDS[name]
            ax.plot(sizes,[times[-1]*f(n)/f(sizes[-1]) for n in sizes],"--",color=line.get_color(),alpha=.6,label=f"{alg} : théorie O({'V+E' if module=='graph' else name})")
        ax.set(xscale="log",yscale="log",xlabel="Input size n",ylabel="Median runtime (ms)",title=f"{module.title()} — measured scaling")
        ax.grid(alpha=.25); ax.legend(fontsize=8); fig.tight_layout()
        fig.savefig(out/f"{module}.png",dpi=150); plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.6,4))
    for alg in ["FCFS","SJF","LJF"]:
        group=[r for r in rows if r["module"]=="batch" and r["algorithm"]==alg]
        ax.plot([r["n"] for r in group],[r["average_wait_ms"] for r in group],marker="o",label=alg)
    ax.set(xscale="log",yscale="log",xlabel="Jobs",ylabel="Average waiting (ms)",title="Batch scheduling quality"); ax.legend(); ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(out/"waiting.png",dpi=150); plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.6,4))
    for alg in ["Activity Selection","Weighted DP"]:
        group=[r for r in rows if r["module"]=="booking" and r["algorithm"]==alg]
        ax.plot([r["n"] for r in group],[r["revenue"] for r in group],marker="o",label=alg)
    ax.set(xscale="log",yscale="log",xlabel="Bookings",ylabel="Revenue (USD)",title="Revenue comparison"); ax.legend(); ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(out/"revenue.png",dpi=150); plt.close(fig)
