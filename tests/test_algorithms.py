import itertools
import random
import tempfile
import unittest
from pathlib import Path
from cloudoptima.models import Task,Booking,BatchJob,Telemetry,tasks_csv,bookings_csv,telemetry_csv
from cloudoptima.graph import schedule,DependencyCycle
from cloudoptima.greedy import batch_schedule,activity_selection
from cloudoptima.weighted import weighted_schedule,predecessor_binary,predecessor_linear,revenue_gap
from cloudoptima.telemetry import max_subarray_dc,kadane,merge_sort,aggregate_and_rank,Burst
from cloudoptima.generate import random_dag,random_bookings,generate_all

class GraphTests(unittest.TestCase):
    def test_critical_path(self):
        r=schedule([Task("A",2),Task("B",3,("A",)),Task("C",4,("A",)),Task("D",6,("B","C")),Task("E",2,("D",))])
        self.assertEqual((r.makespan,r.critical_path),(14,["A","C","D","E"]))
        self.assertEqual(r.est["D"],6)
    def test_empty(self): self.assertEqual(schedule([]).makespan,0)
    def test_disconnected(self): self.assertEqual(schedule([Task("A",1),Task("B",5)]).critical_path,["B"])
    def test_actual_cycle(self):
        with self.assertRaises(DependencyCycle) as exc: schedule([Task("A",1,("B",)),Task("B",1,("A",)),Task("C",1,("B",))])
        self.assertEqual(exc.exception.cycle[0],exc.exception.cycle[-1])
        self.assertEqual(set(exc.exception.cycle),{"A","B"})
    def test_self_cycle(self):
        with self.assertRaises(DependencyCycle): schedule([Task("X",1,("X",))])
    def test_bad_dependency(self):
        with self.assertRaises(ValueError): schedule([Task("A",1,("missing",))])
    def test_bad_duration(self):
        with self.assertRaises(ValueError): schedule([Task("A",0)])
    def test_generated(self):
        tasks=random_dag(300)
        r=schedule(tasks); pos={u:i for i,u in enumerate(r.order)}
        self.assertTrue(all(pos[p]<pos[t.task_id] and r.eft[p]<=r.est[t.task_id] for t in tasks for p in t.dependencies))
        with self.assertRaises(DependencyCycle): schedule(random_dag(20,cycle=True))
    def test_long_chain(self):
        tasks=[Task(str(i),1,(str(i-1),) if i else ()) for i in range(3000)]
        self.assertEqual(schedule(tasks).makespan,3000)

class GreedyTests(unittest.TestCase):
    def test_batch(self):
        jobs=[BatchJob(str(i),d) for i,d in enumerate([8,2,5,1])]
        self.assertEqual([batch_schedule(jobs,s).average_wait_ms for s in ["FCFS","SJF","LJF"]],[8.25,3,9])
    def test_empty_batch(self): self.assertEqual(batch_schedule([]).average_wait_ms,0)
    def test_sjf_exhaustive(self):
        jobs=[BatchJob(str(i),d) for i,d in enumerate([3,7,1,4,2])]
        opt=min(batch_schedule(list(p),"FCFS").average_wait_ms for p in itertools.permutations(jobs))
        self.assertEqual(batch_schedule(jobs).average_wait_ms,opt)
    def test_bad_booking(self):
        with self.assertRaises(ValueError): activity_selection([Booking("A",2,2,1)])

def compatible(jobs):
    ordered=sorted(jobs,key=lambda j:j.start_time)
    return all(a.end_time<=b.start_time for a,b in zip(ordered,ordered[1:]))

class WeightedTests(unittest.TestCase):
    def test_example(self):
        jobs=[Booking("A",8,10,50),Booking("B",9,12,300),Booking("C",10,11,40),Booking("D",11,13,60)]
        opt=weighted_schedule(jobs)
        self.assertEqual(opt.total_revenue,300); self.assertEqual([j.job_id for j in opt.accepted],["B"])
        self.assertEqual(revenue_gap(150,300),50)
    def test_empty(self): self.assertEqual(weighted_schedule([]).total_revenue,0)
    def test_touching(self): self.assertEqual(weighted_schedule([Booking("A",0,1,3),Booking("B",1,2,4)]).total_revenue,7)
    def test_zero(self): self.assertEqual(revenue_gap(0,0),0)
    def test_search(self):
        f=[1,2,2,5,9]
        for i in range(len(f)+1):
            for s in range(11): self.assertEqual(predecessor_binary(f,s,i),predecessor_linear(f,s,i))
    def test_exhaustive_random(self):
        for seed in range(20):
            jobs=random_bookings(9,seed)
            feasible=[subset for n in range(10) for subset in itertools.combinations(jobs,n) if compatible(subset)]
            opt=weighted_schedule(jobs)
            self.assertEqual(opt.total_revenue,max(sum(j.revenue_usd for j in s) for s in feasible))
            self.assertEqual(len(activity_selection(jobs)),max(map(len,feasible)))
            self.assertTrue(compatible(opt.accepted))
            self.assertEqual(sum(j.revenue_usd for j in opt.accepted),opt.total_revenue)
            self.assertEqual(opt.total_revenue,weighted_schedule(jobs,"linear").total_revenue)

class TelemetryTests(unittest.TestCase):
    def test_example(self): self.assertEqual(kadane([-4,3,-1,5,-2,4,-7,2]),Burst(1,5,9))
    def test_negative(self): self.assertEqual(max_subarray_dc([-5,-1,-3]),Burst(1,1,-1))
    def test_tie(self): self.assertEqual(kadane([0,0]),Burst(0,0,0))
    def test_empty(self):
        for fn in [kadane,max_subarray_dc]:
            with self.assertRaises(ValueError): fn([])
    def test_exhaustive_random(self):
        r=random.Random(7)
        for n in range(1,35):
            a=[r.randint(-5,5) for _ in range(n)]
            brute=max((Burst(i,j,sum(a[i:j+1])) for i in range(n) for j in range(i,n)),key=lambda x:(x.max_sum,-x.start_idx,-x.end_idx))
            self.assertEqual(kadane(a),brute); self.assertEqual(max_subarray_dc(a),brute)
    def test_merge_sort(self):
        self.assertEqual(merge_sort([4,0,-1,4]),[-1,0,4,4])
        self.assertEqual(merge_sort([(1,"a"),(0,"b"),(1,"c")],key=lambda x:x[0]),[(0,"b"),(1,"a"),(1,"c")])
    def test_shards(self):
        ordered,rank=aggregate_and_rank([[Telemetry(0,2),Telemetry(1,1)],[Telemetry(0,-4),Telemetry(2,9)]])
        self.assertEqual(ordered,[Telemetry(0,-2),Telemetry(1,1),Telemetry(2,9)])
        self.assertEqual(rank[0],Telemetry(2,9))

class IOTests(unittest.TestCase):
    def test_incomplete_row(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"tasks.csv"
            p.write_text("task_id,duration_ms,dependencies\nA,5\n",encoding="utf-8")
            with self.assertRaises(ValueError): tasks_csv(p)
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            generate_all(d)
            self.assertEqual(schedule(tasks_csv(Path(d)/"dag_tasks.csv")).makespan,14000)
            self.assertEqual(weighted_schedule(bookings_csv(Path(d)/"bookings.csv")).total_revenue,300)
            self.assertEqual(len(telemetry_csv(Path(d)/"cpu_deltas.csv")),8)

if __name__=="__main__": unittest.main()
