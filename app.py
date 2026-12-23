"""Run: python -m streamlit run app.py"""
from pathlib import Path
from tempfile import TemporaryDirectory
import altair as alt
import pandas as pd
import streamlit as st
from cloudoptima.models import tasks_csv,bookings_csv,batch_csv,telemetry_csv
from cloudoptima.graph import schedule
from cloudoptima.greedy import batch_schedule,activity_selection
from cloudoptima.weighted import weighted_schedule,revenue_gap
from cloudoptima.telemetry import max_subarray_dc,kadane,aggregate_and_rank
from cloudoptima.generate import random_dag,random_bookings,random_batch,random_cpu

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title="CloudOptima",page_icon="☁️",layout="wide")
st.markdown("""
<style>
[data-testid="stMetric"] {border:1px solid #e2e8f0; border-radius:12px; padding:16px;}
[data-testid="stSidebar"] {border-right:1px solid #e2e8f0;}
</style>
""",unsafe_allow_html=True)
st.sidebar.title("☁ CloudOptima")
st.sidebar.caption("ENSEM • GLD | Algorithmic Engineering")
page=st.sidebar.radio("Navigation",["Overview","Workflow scheduler","Batch scheduling","Revenue optimizer","CPU monitoring","Benchmarks"])
st.sidebar.divider()
st.sidebar.caption("Simulation locale · données synthétiques")
st.sidebar.caption("Pr. Khalid BOUKHDIR | Projet 3")

def source(name,reader,generator,minimum=1):
    mode=st.radio("Source des données",["Exemple fourni","Générer","Importer CSV"],horizontal=True,key=name)
    if mode=="Générer":
        n=st.number_input("Nombre de lignes",minimum,50000,100,step=1,key=name+"n")
        seed=st.number_input("Graine aléatoire",0,999999,42,key=name+"seed")
        return generator(int(n),int(seed))
    if mode=="Importer CSV":
        file=st.file_uploader("Sélectionner le fichier CSV",type="csv",key=name+"file")
        if file is None: st.info("Importez le CSV pour continuer."); st.stop()
        with TemporaryDirectory() as d:
            p=Path(d)/name; p.write_bytes(file.getvalue())
            return reader(p)
    return reader(ROOT/"data"/name)

def gantt(table,start,end,label):
    if len(table)>100:
        st.caption("Aperçu : 100 premières lignes pour préserver la lisibilité.")
        table=table.head(100)
    chart=alt.Chart(table).mark_bar(cornerRadius=3).encode(x=alt.X(start+":Q",title="Temps"),x2=end+":Q",y=alt.Y(label+":N",sort=None),color=alt.Color("status:N",title="Statut"),tooltip=list(table.columns)).properties(height=min(650,35+len(table)*24))
    st.altair_chart(chart,use_container_width=True)

try:
    if page=="Overview":
        st.title("Cloud Workload Scheduler")
        st.caption("Planifier les workflows, réduire les attentes et optimiser les revenus d'un data center.")
        w=schedule(tasks_csv(ROOT/"data/dag_tasks.csv"))
        b=batch_schedule(batch_csv(ROOT/"data/batch_jobs.csv"))
        d=weighted_schedule(bookings_csv(ROOT/"data/bookings.csv"))
        k=kadane([r.cpu_delta for r in telemetry_csv(ROOT/"data/cpu_deltas.csv")])
        cols=st.columns(4)
        for c,label,val in zip(cols,["Makespan (démo)","Attente SJF (démo)","Revenu optimal (démo)","Burst CPU (démo)"],[f"{w.makespan/1000:g} s",f"{b.average_wait_ms/1000:g} s",f"${d.total_revenue}",f"+{k.max_sum}"]): c.metric(label,val)
        st.subheader("Les quatre moteurs")
        a,b=st.columns(2)
        with a:
            st.info("**Workflow scheduler**\n\nKahn, validation des dépendances, chemin critique.")
            st.info("**Revenue optimizer**\n\nWeighted Interval Scheduling, recherche dichotomique, reconstruction.")
        with b:
            st.info("**Batch scheduling**\n\nFCFS, SJF, LJF : mesurer le temps d'attente.")
            st.info("**CPU monitoring**\n\nMaximum Subarray, Kadane et Merge Sort.")
        st.caption("Hypothèses : ressources parallèles suffisantes pour les DAG, un CPU pour les jobs, une ressource exclusive pour les réservations.")
    elif page=="Workflow scheduler":
        st.title("Workflow & chemin critique")
        tasks=source("dag_tasks.csv",tasks_csv,random_dag)
        if st.checkbox("Tester un cycle (remplace les données par un DAG cyclique de démonstration)"):
            tasks=tasks_csv(ROOT/"data/dag_cycle.csv")
        res=schedule(tasks)
        a,b,c=st.columns(3); a.metric("Tâches",len(tasks)); b.metric("Dépendances",sum(len(t.dependencies) for t in tasks)); c.metric("Makespan",f"{res.makespan:,} ms")
        st.write("**Chemin critique :** "+" → ".join(res.critical_path[:100]))
        critical_ids=set(res.critical_path)
        table=pd.DataFrame([{"task":t,"start_ms":res.est[t],"end_ms":res.eft[t],"status":"Critique" if t in critical_ids else "Non critique"} for t in res.order],columns=["task","start_ms","end_ms","status"])
        if not table.empty: gantt(table,"start_ms","end_ms","task")
        st.subheader("Ordre topologique, EST et EFT"); st.dataframe(table)
    elif page=="Batch scheduling":
        st.title("Ordonnancement des jobs")
        st.caption("Un processeur, jobs disponibles à t = 0, sans préemption.")
        jobs=source("batch_jobs.csv",batch_csv,random_batch)
        results={s:batch_schedule(jobs,s) for s in ("FCFS","SJF","LJF")}
        stats=pd.DataFrame([{"strategy":s,"waiting_ms":r.average_wait_ms,"turnaround_ms":r.average_turnaround_ms} for s,r in results.items()])
        st.bar_chart(stats.set_index("strategy"))
        strategy=st.selectbox("Stratégie visualisée",list(results),index=1)
        r=results[strategy]; st.metric("Attente moyenne",f"{r.average_wait_ms:,.2f} ms")
        table=pd.DataFrame({"job":r.order,"start_ms":r.waiting_ms,"end_ms":r.finish_ms,"status":[strategy]*len(r.order)})
        if not table.empty: gantt(table,"start_ms","end_ms","job")
        st.dataframe(table)
    elif page=="Revenue optimizer":
        st.title("Optimisation des réservations")
        jobs=source("bookings.csv",bookings_csv,random_bookings)
        greedy=activity_selection(jobs); dp=weighted_schedule(jobs); gr=sum(j.revenue_usd for j in greedy)
        a,b,c=st.columns(3); a.metric("Revenu Greedy",f"${gr:,}"); b.metric("Revenu optimal",f"${dp.total_revenue:,}"); c.metric("Perte Greedy / optimum",f"{revenue_gap(gr,dp.total_revenue):.2f} %")
        st.bar_chart(pd.DataFrame({"Revenu USD":[gr,dp.total_revenue]},index=["Greedy","DP"]))
        st.write(f"Réservations acceptées : Greedy **{len(greedy)}** | DP **{len(dp.accepted)}**")
        choice=st.radio("Solution affichée",["DP optimale","Greedy"],horizontal=True)
        selected=dp.accepted if choice=="DP optimale" else greedy
        ids={j.job_id for j in selected}
        table=pd.DataFrame([{"job":j.job_id,"start":j.start_time,"end":j.end_time,"revenue_usd":j.revenue_usd,"status":"Acceptée" if j.job_id in ids else "Refusée"} for j in jobs],columns=["job","start","end","revenue_usd","status"])
        if not table.empty: gantt(table,"start","end","job")
        st.dataframe(table)
        st.download_button("Exporter cette sélection CSV",table[table.status=="Acceptée"].to_csv(index=False),"accepted_bookings.csv","text/csv")
    elif page=="CPU monitoring":
        st.title("Détection des pics de charge")
        series=source("cpu_deltas.csv",telemetry_csv,random_cpu)
        vals=[x.cpu_delta for x in series]
        kd=kadane(vals); dc=max_subarray_dc(vals)
        a,b,c=st.columns(3); a.metric("Somme nette maximale",kd.max_sum); b.metric("Début (index)",kd.start_idx); c.metric("Fin (index inclus)",kd.end_idx)
        st.success("Kadane et Divide & Conquer concordent.") if dc==kd else st.error("Résultats différents.")
        frame=pd.DataFrame({"timestamp":[x.timestamp for x in series],"delta":vals,"in_burst":[kd.start_idx<=i<=kd.end_idx for i in range(len(vals))]})
        # Plot bounded, uniformly sampled points and the actual interval endpoints.
        step=max(1,len(vals)//2000)
        idx=sorted(set(range(0,len(vals),step))|{kd.start_idx,kd.end_idx})
        chart=alt.Chart(frame.iloc[idx]).mark_line().encode(x="timestamp:Q",y="delta:Q",tooltip=["timestamp","delta"])
        bounds=pd.DataFrame({"start":[series[kd.start_idx].timestamp],"end":[series[kd.end_idx].timestamp]})
        band=alt.Chart(bounds).mark_rect(opacity=.15,color="#f59e0b").encode(x="start:Q",x2="end:Q")
        st.altair_chart(band+chart,use_container_width=True)
        st.caption("Zone orange : maximum de variation cumulée (pas la charge CPU absolue).")
        st.subheader("Top 10 des variations instantanées (Merge Sort)")
        _,rank=aggregate_and_rank([series],10)
        st.dataframe(pd.DataFrame(rank))
    else:
        st.title("Benchmarks expérimentaux")
        st.caption("Mesures réelles enregistrées sur l'environnement de développement, médiane de trois exécutions.")
        p=ROOT/"results/benchmark.csv"
        if p.exists():
            df=pd.read_csv(p); module=st.selectbox("Module",df.module.unique())
            subset=df[df.module==module]
            st.line_chart(subset,x="n",y="runtime_ms",color="algorithm")
            st.dataframe(subset)
            for extra in {"booking":["revenue","gap_pct"],"batch":["average_wait_ms"]}.get(module,[]):
                st.line_chart(subset,x="n",y=extra,color="algorithm")
            st.download_button("Exporter les mesures",p.read_bytes(),"benchmark.csv","text/csv")
        else: st.info("Lancez python main.py benchmark dans le terminal.")
except (ValueError,KeyError,OSError) as e:
    st.error(str(e))
