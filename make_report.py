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
navy=HexColor("#2B2230"); blue=HexColor("#6B3F7E"); muted=HexColor("#7A6E80"); pale=HexColor("#EADCF0")
style=ParagraphStyle("body",fontName="Times-Roman",fontSize=11.5,leading=15.5,textColor=navy)
def paragraph(txt,x,y,w=W-96):
    p=Paragraph(txt,style); _,h=p.wrap(w,H); p.drawOn(c,x,y-h); return y-h-12
def heading(txt,y):
    c.setFillColor(blue); c.setFont("Times-Bold",13); c.drawString(48,y,txt); return y-16
def base(num,title,sub):
    c.setFillColor(blue); c.setFont("Times-Bold",18); c.drawString(48,H-60,title)
    c.setFillColor(muted); c.setFont("Times-Italic",11); c.drawString(48,H-77,sub)
    c.setStrokeColor(blue); c.setLineWidth(.8); c.line(48,H-86,W-48,H-86)
    c.setFont("Times-Roman",9); c.drawString(48,25,"CloudOptima - Projet 3 - ENSEM"); c.drawRightString(W-48,25,str(num))
    return H-112
def table(data,y,widths):
    t=Table(data,colWidths=widths,repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),pale),("GRID",(0,0),(-1,-1),.5,HexColor("#B79AC4")),("TEXTCOLOR",(0,0),(-1,-1),navy),("FONTNAME",(0,0),(-1,0),"Times-Bold"),("FONTNAME",(0,1),(-1,-1),"Times-Roman"),("FONTSIZE",(0,0),(-1,-1),10),("BOTTOMPADDING",(0,0),(-1,-1),6),("TOPPADDING",(0,0),(-1,-1),4),("ALIGN",(1,1),(-1,-1),"RIGHT")]))
    _,h=t.wrap(W-96,H); t.drawOn(c,48,y-h); return y-h-16
def plot(name,y,height=240):
    c.drawImage(str(R/f"{name}.png"),48,y-height,width=W-96,height=height,preserveAspectRatio=True,anchor="c")
    return y-height-12
def get(module,algo,n):
    return next(r for r in rows if r["module"]==module and r["algorithm"]==algo and int(r["n"])==n)
def ms(module,algo,n): return float(get(module,algo,n)["runtime_ms"])
def page(): c.showPage()

# Page de titre : logo officiel ajouté s'il existe à la racine (logo_ensem.png ou .jpg).
logo=next((ROOT/f"logo_ensem.{e}" for e in ("png","jpg") if (ROOT/f"logo_ensem.{e}").exists()),None)
y=H-40
if logo:
    c.drawImage(str(logo),W/2-90,y-60,width=180,height=60,preserveAspectRatio=True,anchor="c",mask="auto")
    y-=72
c.setFillColor(muted); c.setFont("Times-Roman",11); c.drawCentredString(W/2,y-12,"ENSEM Casablanca - Génie Logiciel & Digitalisation")
c.setFillColor(blue); c.setFont("Times-Bold",28); c.drawCentredString(W/2,y-48,"CloudOptima")
c.setFillColor(navy); c.setFont("Times-Italic",13); c.drawCentredString(W/2,y-68,"Ordonnancement de tâches et optimisation des ressources Cloud")
c.setFont("Times-Roman",11); c.drawCentredString(W/2,y-86,"Rapport d’analyse et benchmarks - Projet 3")
c.setStrokeColor(blue); c.setLineWidth(.8); c.line(W/2-70,y-98,W/2+70,y-98)
c.setFillColor(muted); c.setFont("Times-Roman",9); c.drawString(48,25,"CloudOptima - Projet 3 - ENSEM"); c.drawRightString(W-48,25,"1")
y-=116
y=paragraph("<b>Groupe :</b> Halima Osman, Aya Mesbahi, Manna Ettahiri<br/><b>Code source :</b> <link href='https://github.com/osmanshk7-sudo/cloudoptima' color='#6B3F7E'>https://github.com/osmanshk7-sudo/cloudoptima</link>",48,y)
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
y=plot("waiting",y,240)
y=table([["n","Attente FCFS (ms)","Attente SJF (ms)","Attente LJF (ms)"]]+[[str(n)]+[f"{float(get('batch',a,n)['average_wait_ms']):,.0f}".replace(","," ") for a in ("FCFS","SJF","LJF")] for n in [100,1000,10000,50000]],y,[95,130,130,144])
y=paragraph("SJF donne la plus faible attente moyenne pour toutes les tailles testées, devant FCFS et LJF.",48,y)
page()

y=base(4,"Réservations et revenus","Activity Selection comparé à la programmation dynamique")
y=plot("revenue",y,240)
y=table([["n","Greedy USD","DP USD","Perte Greedy (%)"]]+[[str(n),get("booking","Activity Selection",n)["revenue"],get("booking","Weighted DP",n)["revenue"],f"{float(get('booking','Activity Selection',n)['gap_pct']):.2f}"] for n in [100,1000,10000,50000]],y,[95,130,130,144])
y=paragraph("Le gain financier de DP se manifeste pour tous les jeux mesurés ; la perte dépend de la distribution.",48,y)
page()

y=base(5,"DP et recherche dichotomique","Weighted Interval Scheduling")
y=paragraph("Après un tri des n intervalles par fin, p(i) est le dernier intervalle compatible. La solution optimale sur i jobs exclut i ou l'inclut et se limite alors au préfixe p(i). Récurrence : dp[i] = max(dp[i-1], revenu[i] + dp[p(i)]), dp[0] = 0. La reconstruction remonte i-1 ou p(i).",48,y)
y=paragraph("La recherche dichotomique divise par deux l'intervalle des indices candidats : O(log n) par job, O(n log n) au total. Le tri est également O(n log n), le remplissage et la reconstruction O(n). Une recherche linéaire sur des intervalles tous incompatibles examine 0+1+...+(n-1) indices, soit O(n²).",48,y)
y=plot("search",y,235)
y=table([["n","Binary DP (ms)","Linear DP (ms)","Ratio"]]+[[str(n),f"{ms('search','Binary DP',n):.3f}",f"{ms('search','Linear DP',n):.3f}",f"{ms('search','Linear DP',n)/ms('search','Binary DP',n):.1f}x"] for n in [100,500,1000,3000,5000]],y,[95,135,135,134])
y=paragraph("Cas volontairement défavorable au scan linéaire : toutes les réservations se chevauchent. Les deux versions retournent le même revenu, mais pas le même coût de recherche.",48,y)
page()

y=base(6,"Détection de surcharge","Maximum Subarray et Merge Sort")
y=paragraph("D&amp;C compare le meilleur segment gauche, droit et traversant. Ces trois cas couvrent tout sous-tableau. Le scan du suffixe et du préfixe coûte O(T), donc T(n)=2T(n/2)+O(n), d'où O(n log n). Kadane conserve le meilleur segment se terminant à i : max(a[i], a[i]+current), et le meilleur global, en O(T).",48,y)
y=plot("cpu",y,236)
y=table([["T","D&C (ms)","Kadane (ms)","Somme commune"]]+[[str(n),f"{ms('cpu','Divide & Conquer',n):.3f}",f"{ms('cpu','Kadane',n):.3f}",get("cpu","Kadane",n)["max_sum"]] for n in [1000,10000,50000,100000,500000]],y,[95,130,130,144])
ratio=ms("cpu","Divide & Conquer",500000)/ms("cpu","Kadane",500000)
y=paragraph(f"À 500 000 valeurs, Kadane est environ {ratio:.1f} fois plus rapide dans cette expérience. Les deux algorithmes donnent exactement le même intervalle et la même somme pour toutes les tailles testées.",48,y)
y=paragraph("Merge Sort fusionne les listes triées en temps linéaire à chaque niveau ; O(T log T) temps, O(T) mémoire. Les journaux multi-serveurs sont agrégés par timestamp, puis triés et classés par delta.",48,y)
page()

y=base(7,"Tri des journaux","Merge Sort : mesures et courbe théorique")
y=paragraph("La courbe en pointillés représente c·n log n, la constante c étant ajustée sur la plus grande taille mesurée. Les autres figures du rapport suivent la même convention.",48,y)
y=plot("telemetry",y,260)
y=table([["T","Merge Sort (ms)"]]+[[str(n),f"{ms('telemetry','Merge Sort',n):.3f}"] for n in [1000,10000,50000,100000,500000]],y,[250,249])
page()

y=base(8,"Validation et conclusion","Reproductibilité et limites")
y=heading("Validation fonctionnelle",y)
y=paragraph("28 tests unitaires réussis : DAG, cycles réels et auto-cycles, chaîne de 3 000 tâches, dépendance inconnue, ligne CSV incomplète ; stratégie SJF comparée aux permutations exhaustives ; optimum DP et nombre Greedy comparés à toutes les combinaisons faisables sur petits jeux ; D&amp;C et Kadane comparés à la force brute ; fusion stable, agrégation et lecture CSV.",48,y)
y=heading("Résultat de la démonstration",y)
y=table([["Indicateur","Résultat"],["Makespan du DAG","14 000 ms"],["Attente FCFS / SJF / LJF","8 250 / 3 000 / 9 000 ms"],["Greedy / DP","150 / 300 USD"],["Perte Greedy","50 %"],["Burst CPU (indices inclusifs)","1 à 5, somme 9"]],y,[270,229])
y=heading("Limites",y)
y=paragraph("Ce moteur simule des décisions ; il ne déploie pas de machines virtuelles, ne surveille pas de vrais serveurs et ne garantit pas les SLA réels. Les hypothèses simplifient le scheduling. Les datasets sont synthétiques. Les résultats de benchmark ne constituent pas une garantie de temps sur un autre PC.",48,y)
y=heading("Reproduire",y)
y=paragraph("Dans le dossier du projet : python main.py generate --full ; python -m unittest discover -s tests -v ; python main.py benchmark. Les figures et le CSV sont produits dans results/. Lancer python -m streamlit run app.py pour visualiser les modules. Voir README.md pour Windows et VS Code.",48,y)
y=heading("Source du cahier des charges",y)
y=paragraph("Pr. Khalid BOUKHDIR, Algorithmic Engineering Projects — 6 Comprehensive Specifications, Projet 3, pages 7 à 9. Les preuves et analyses s'appuient sur les algorithmes implémentés dans le projet.",48,y)
page()
c.save()
print(path)
