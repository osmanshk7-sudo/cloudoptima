"""Regenerate the PDF from results/benchmark.csv and its plots."""
from pathlib import Path
import csv, platform
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import ParagraphStyle
from xml.sax.saxutils import escape

ROOT=Path(__file__).resolve().parent
R=ROOT/"results"
rows=list(csv.DictReader((R/"benchmark.csv").open(encoding="utf-8")))
path=ROOT/"Rapport_Benchmark.pdf"
c=canvas.Canvas(str(path),pagesize=A4)
W,H=A4
navy=HexColor("#14233C"); blue=HexColor("#2463EB"); muted=HexColor("#52647A"); pale=HexColor("#EFF4FC")
style=ParagraphStyle("body",fontName="Helvetica",fontSize=10.6,leading=15.2,textColor=navy)
def paragraph(txt,x,y,w=W-96):
    p=Paragraph(txt,style); _,h=p.wrap(w,H); p.drawOn(c,x,y-h); return y-h-12
def heading(txt,y):
    c.setFillColor(blue); c.setFont("Helvetica-Bold",13); c.drawString(48,y,txt); return y-16
def base(num,title,sub):
    c.setFillColor(navy); c.rect(0,H-114,W,114,fill=1,stroke=0)
    c.setFillColor(HexColor("#84B3FF")); c.setFont("Helvetica-Bold",10); c.drawString(48,H-32,"CLOUDOPTIMA  /  ENSEM GLD")
    c.setFillColor(white); c.setFont("Helvetica-Bold",23); c.drawString(48,H-65,title)
    c.setFont("Helvetica",11); c.drawString(48,H-88,sub)
    c.setFillColor(muted); c.setFont("Helvetica",9); c.drawString(48,25,"Pr. Khalid BOUKHDIR  |  Projet 3 - Algorithms & Complexity"); c.drawRightString(W-48,25,str(num))
    return H-142
def table(data,y,widths):
    t=Table(data,colWidths=widths,repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),navy),("TEXTCOLOR",(0,0),(-1,0),white),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTNAME",(0,1),(-1,-1),"Helvetica"),("FONTSIZE",(0,0),(-1,-1),9),("ROWBACKGROUNDS",(0,1),(-1,-1),[pale,white]),("BOTTOMPADDING",(0,0),(-1,-1),8),("TOPPADDING",(0,0),(-1,-1),8),("ALIGN",(1,1),(-1,-1),"RIGHT")]))
    _,h=t.wrap(W-96,H); t.drawOn(c,48,y-h); return y-h-16
def plot(name,y,height=240):
    c.drawImage(str(R/f"{name}.png"),48,y-height,width=W-96,height=height,preserveAspectRatio=True,anchor="c")
    return y-height-12
def get(module,algo,n):
    return next(r for r in rows if r["module"]==module and r["algorithm"]==algo and int(r["n"])==n)
def ms(module,algo,n): return float(get(module,algo,n)["runtime_ms"])
def page(): c.showPage()

y=base(1,"Rapport d’analyse et benchmarks","Cloud Data Center Task Scheduler & Resource Optimizer")
y=heading("Problématique",y)
y=paragraph("Comment ordonnancer des tâches dépendantes, réduire le temps d’attente des jobs, optimiser les revenus de réservations incompatibles et localiser les hausses nettes de charge CPU, tout en conservant des coûts algorithmiques maîtrisés ?",48,y)
y=heading("Périmètre et hypothèses",y)
y=paragraph("Simulation Python, jeux synthétiques (graine 42), workflows à parallélisme suffisant, jobs non préemptifs disponibles à t=0 sur un CPU et réservations exclusives [début, fin). Les deltas CPU ne représentent pas des niveaux absolus de charge. Les algorithmes sont implémentés sans solveur externe.",48,y)
y=heading("Complexité théorique",y)
y=table([["Algorithme","Temps","Mémoire supplémentaire"],["Kahn + chemin critique","O(V+E)","O(V+E)"],["FCFS / SJF / LJF","O(n) / O(n log n)","O(n)"],["Activity Selection","O(n log n)","O(n)"],["Weighted DP + binary search","O(n log n)","O(n)"],["Weighted DP + scan linéaire","O(n²) au pire","O(n)"],["Maximum Subarray D&C","O(T log T)","O(log T)"],["Kadane","O(T)","O(1)"],["Merge Sort","O(T log T)","O(T)"]],y,[255,115,129])
y=heading("Protocole",y)
y=paragraph("Médiane de 3 appels à time.perf_counter(), en millisecondes, hors génération et lecture CSV ; tri, validation et reconstruction inclus. Mesures enregistrées dans results/benchmark.csv. Python 3.12.16, Linux x86_64 (environnement de développement). La durée dépend de la machine, de la charge système et de la mémoire.",48,y)
page()

y=base(2,"Ordonnancement des workflows","Graphes orientés et chemin critique")
y=paragraph("Kahn utilise les degrés entrants et une file. Chaque sommet entre une fois dans la file et chaque arête est examinée une fois. En cas de blocage, un DFS itératif sur les sommets restants retrouve un cycle fermé, toujours en O(V+E). Pour chaque arc u vers v, EST[v] est mis à jour avec EST[u]+durée[u]. Le plus grand EFT donne le makespan ; les parents reconstruisent le chemin critique.",48,y)
y=plot("graph",y,240)
y=table([["V","E (fan=2)","ms","E (fan=8)","ms"]]+[[str(n),get("graph","Kahn+CP fan=2",n)["edges"],f"{ms('graph','Kahn+CP fan=2',n):.3f}",get("graph","Kahn+CP fan=8",n)["edges"],f"{ms('graph','Kahn+CP fan=8',n):.3f}"] for n in [100,1000,10000,50000]],y,[95,105,97,105,97])
y=paragraph("Le coût augmente avec V et E. Les courbes ne sont pas parfaitement linéaires : accès mémoire, allocations Python et environnement partagé influencent les temps. Cela ne contredit pas la borne asymptotique.",48,y)
y=paragraph("<b>Démo :</b> A-B/C-D-E, chemin critique A-C-D-E, makespan 14 000 ms. Un cycle T0-T1-T0 est rejeté avec le cycle explicite.",48,y)
page()

y=base(3,"Batch jobs et réservations","Stratégies gloutonnes et optimisation des revenus")
y=paragraph("SJF minimise la somme des attentes : échanger deux tâches adjacentes a>b réduit la somme de a-b. Activity Selection choisit la fin la plus tôt ; un échange avec le premier intervalle d'un optimum préserve la faisabilité et le nombre de réservations. Ce dernier objectif ne garantit pas le revenu maximal.",48,y)
y=plot("waiting",y,170)
y=plot("revenue",y,170)
y=table([["n","Greedy USD","DP USD","Perte Greedy (%)"]]+[[str(n),get("booking","Activity Selection",n)["revenue"],get("booking","Weighted DP",n)["revenue"],f"{float(get('booking','Activity Selection',n)['gap_pct']):.2f}"] for n in [100,1000,10000,50000]],y,[95,130,130,144])
y=paragraph("SJF est meilleur que FCFS et LJF pour toutes les tailles testées. Le gain financier de DP se manifeste pour tous les jeux mesurés ; la perte dépend de la distribution.",48,y)
page()

y=base(4,"DP et recherche dichotomique","Weighted Interval Scheduling")
y=paragraph("Après un tri des n intervalles par fin, p(i) est le dernier intervalle compatible. La solution optimale sur i jobs exclut i ou l'inclut et se limite alors au préfixe p(i). Récurrence : dp[i] = max(dp[i-1], revenu[i] + dp[p(i)]), dp[0] = 0. La reconstruction remonte i-1 ou p(i).",48,y)
y=paragraph("La recherche dichotomique divise par deux l'intervalle des indices candidats : O(log n) par job, O(n log n) au total. Le tri est également O(n log n), le remplissage et la reconstruction O(n). Une recherche linéaire sur des intervalles tous incompatibles examine 0+1+...+(n-1) indices, soit O(n²).",48,y)
y=plot("search",y,235)
y=table([["n","Binary DP (ms)","Linear DP (ms)","Ratio"]]+[[str(n),f"{ms('search','Binary DP',n):.3f}",f"{ms('search','Linear DP',n):.3f}",f"{ms('search','Linear DP',n)/ms('search','Binary DP',n):.1f}x"] for n in [100,500,1000,3000,5000]],y,[95,135,135,134])
y=paragraph("Cas volontairement défavorable au scan linéaire : toutes les réservations se chevauchent. Les deux versions retournent le même revenu, mais pas le même coût de recherche.",48,y)
page()

y=base(5,"Détection de surcharge","Maximum Subarray et Merge Sort")
y=paragraph("D&C compare le meilleur segment gauche, droit et traversant. Ces trois cas couvrent tout sous-tableau. Le scan du suffixe et du préfixe coûte O(T), donc T(n)=2T(n/2)+O(n), d'où O(n log n). Kadane conserve le meilleur segment se terminant à i : max(a[i], a[i]+current), et le meilleur global, en O(T).",48,y)
y=plot("cpu",y,236)
y=table([["T","D&C (ms)","Kadane (ms)","Somme commune"]]+[[str(n),f"{ms('cpu','Divide & Conquer',n):.3f}",f"{ms('cpu','Kadane',n):.3f}",get("cpu","Kadane",n)["max_sum"]] for n in [1000,10000,50000,100000,500000]],y,[95,130,130,144])
ratio=ms("cpu","Divide & Conquer",500000)/ms("cpu","Kadane",500000)
y=paragraph(f"À 500 000 valeurs, Kadane est environ {ratio:.1f} fois plus rapide dans cette expérience. Les deux algorithmes donnent exactement le même intervalle et la même somme pour toutes les tailles testées.",48,y)
y=paragraph("Merge Sort fusionne les listes triées en temps linéaire à chaque niveau ; O(T log T) temps, O(T) mémoire. Les journaux multi-serveurs sont agrégés par timestamp, puis triés et classés par delta. Les courbes de tri sont fournies dans results/telemetry.png.",48,y)
page()

y=base(6,"Validation et conclusion","Reproductibilité et limites")
y=heading("Validation fonctionnelle",y)
y=paragraph("27 tests unitaires réussis : DAG, cycles réels et auto-cycles, chaîne de 3 000 tâches, dépendance inconnue ; stratégie SJF comparée aux permutations exhaustives ; optimum DP et nombre Greedy comparés à toutes les combinaisons faisables sur petits jeux ; D&C et Kadane comparés à la force brute ; fusion stable, agrégation et lecture CSV.",48,y)
y=heading("Résultat de la démonstration",y)
y=table([["Indicateur","Résultat"],["Makespan du DAG","14 000 ms"],["Attente FCFS / SJF / LJF","8 250 / 3 000 / 9 000 ms"],["Greedy / DP","150 / 300 USD"],["Perte Greedy","50 %"],["Burst CPU (indices inclusifs)","1 à 5, somme 9"]],y,[270,229])
y=heading("Limites",y)
y=paragraph("Ce moteur simule des décisions ; il ne déploie pas de machines virtuelles, ne surveille pas de vrais serveurs et ne garantit pas les SLA réels. Les hypothèses simplifient le scheduling. Les datasets sont synthétiques. Les résultats de benchmark ne constituent pas une garantie de temps sur un autre PC.",48,y)
y=heading("Reproduire",y)
y=paragraph("Dans le dossier du projet : python main.py generate --full ; python -m unittest discover -s tests -v ; python main.py benchmark. Les figures et le CSV sont produits dans results/. Lancer python -m streamlit run app.py pour visualiser les modules. Voir README.md pour Windows et VS Code.",48,y)
y=heading("Source du cahier des charges",y)
y=paragraph("Pr. Khalid BOUKHDIR, Algorithmic Engineering Projects — 6 Comprehensive Specifications, Projet 3, pages 7 à 9. Les preuves et analyses s'appuient sur les algorithmes implémentés dans le projet. Noms du groupe à compléter avant remise.",48,y)
page()
c.save()
print(path)
