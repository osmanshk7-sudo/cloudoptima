"""CLI entry point: python main.py --help."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path
from cloudoptima.models import tasks_csv,bookings_csv,batch_csv,telemetry_csv
from cloudoptima.graph import schedule
from cloudoptima.greedy import batch_schedule,activity_selection
from cloudoptima.weighted import weighted_schedule,revenue_gap
from cloudoptima.telemetry import max_subarray_dc,kadane,aggregate_and_rank
from cloudoptima.generate import generate_all
from cloudoptima.benchmark import run_benchmarks,plot_results

def main(argv=None):
    p=argparse.ArgumentParser(description="CloudOptima | Cloud workload scheduling simulator")
    sub=p.add_subparsers(dest="command",required=True)
    for name,default in [("graph","dag_tasks.csv"),("batch","batch_jobs.csv"),("bookings","bookings.csv"),("cpu","cpu_deltas.csv")]:
        s=sub.add_parser(name)
        s.add_argument("--file",default=f"data/{default}")
    g=sub.add_parser("generate"); g.add_argument("--output",default="data"); g.add_argument("--seed",type=int,default=42); g.add_argument("--full",action="store_true")
    r=sub.add_parser("rank"); r.add_argument("files",nargs="+"); r.add_argument("--top",type=int,default=10)
    b=sub.add_parser("benchmark"); b.add_argument("--output",default="results"); b.add_argument("--quick",action="store_true"); b.add_argument("--seed",type=int,default=42)
    a=sub.add_parser("all"); a.add_argument("--data",default="data")
    args=p.parse_args(argv)
    def run(name,file):
        if name=="graph": return asdict(schedule(tasks_csv(file)))
        if name=="batch": return [asdict(batch_schedule(batch_csv(file),s)) for s in ("FCFS","SJF","LJF")]
        if name=="bookings":
            jobs=bookings_csv(file); gr=activity_selection(jobs); dp=weighted_schedule(jobs)
            rev=sum(j.revenue_usd for j in gr)
            return {"greedy":{"accepted":[asdict(j) for j in gr],"revenue":rev},"optimal":{"accepted":[asdict(j) for j in dp.accepted],"revenue":dp.total_revenue},"gap_pct":revenue_gap(rev,dp.total_revenue)}
        series=telemetry_csv(file); data=[r.cpu_delta for r in series]; dc=max_subarray_dc(data); kd=kadane(data)
        return {"divide_conquer":asdict(dc),"kadane":asdict(kd),"start_timestamp":series[dc.start_idx].timestamp,"end_timestamp":series[dc.end_idx].timestamp,"agree":dc==kd}
    try:
        if args.command=="generate":
            generate_all(args.output,args.seed,args.full); result={"generated":args.output,"full":args.full}
        elif args.command=="benchmark":
            rows=run_benchmarks(args.output,args.quick,args.seed); plot_results(rows,args.output); result={"measurements":len(rows),"directory":args.output}
        elif args.command=="rank":
            if args.top<0: raise ValueError("--top must be >= 0")
            ordered,rank=aggregate_and_rank([telemetry_csv(f) for f in args.files],args.top)
            result={"timestamps":len(ordered),"top":[asdict(t) for t in rank]}
        elif args.command=="all":
            result={n:run(n,Path(args.data)/f) for n,f in [("graph","dag_tasks.csv"),("batch","batch_jobs.csv"),("bookings","bookings.csv"),("cpu","cpu_deltas.csv")]}
        else: result=run(args.command,args.file)
        print(json.dumps(result,indent=2))
        return 0
    except (ValueError,KeyError,OSError) as e:
        p.exit(2,f"Error: {e}\n")
if __name__=="__main__":
    raise SystemExit(main())
