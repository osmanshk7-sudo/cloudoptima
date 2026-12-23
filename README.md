# CloudOptima ☁
**Cloud Data Center Task Scheduler & Resource Optimizer**  
Projet 3 — Algorithms & Complexity — Pr. Khalid BOUKHDIR  
ENSEM Casablanca · Génie Logiciel & Digitalisation · 2026–2027

> Simulateur éducatif d'optimisation algorithmique. Ne pilote pas de véritables serveurs.

## Problématique
Comment planifier des workflows Cloud dépendants, réduire le temps d'attente des jobs, sélectionner les réservations non chevauchantes de revenu maximal et identifier les périodes de hausse nette de charge CPU, tout en conservant des algorithmes efficaces à grande échelle ?

## Démarrage Windows / VS Code
1. Extraire le ZIP (clic droit → Extraire tout). Ouvrir le dossier **CloudOptima** dans VS Code (File → Open Folder).
2. Installer Python 3.11 ou 3.12 si nécessaire, ainsi que l'extension Microsoft Python pour VS Code. Ouvrir Terminal → New Terminal.
3. Vérifier que le terminal se trouve à côté de main.py. Exécuter ces commandes PowerShell une par une :

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py all
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Le dashboard s'ouvre habituellement sur http://localhost:8501. Sinon ouvrir l'adresse affichée dans le terminal. Ctrl+C arrête le serveur. Le chemin direct vers python.exe évite les restrictions PowerShell sur Activate.ps1. Si la commande py n'existe pas, essayer python -m venv .venv. Sélectionner .venv dans VS Code avec Ctrl+Shift+P → Python: Select Interpreter.

Sous Linux/macOS, remplacer le chemin .\.venv\Scripts\python.exe par .venv/bin/python et créer l'environnement avec python3 -m venv .venv.

## CLI
Les exemples CSV sont fournis. Le moteur, la génération et les tests ne nécessitent que la bibliothèque standard Python. Les graphiques du benchmark requièrent matplotlib ; le dashboard nécessite les dépendances ci-dessus.

```powershell
.\.venv\Scripts\python.exe main.py --help
.\.venv\Scripts\python.exe main.py graph
.\.venv\Scripts\python.exe main.py graph --file data/dag_cycle.csv
.\.venv\Scripts\python.exe main.py batch
.\.venv\Scripts\python.exe main.py bookings --file data/bookings_50000.csv
.\.venv\Scripts\python.exe main.py cpu
.\.venv\Scripts\python.exe main.py rank data/cpu_deltas.csv --top 5
.\.venv\Scripts\python.exe main.py rank data/cpu_server_a.csv data/cpu_server_b.csv --top 3
.\.venv\Scripts\python.exe main.py generate --full --seed 42
.\.venv\Scripts\python.exe main.py benchmark --quick --output results/quick
.\.venv\Scripts\python.exe main.py benchmark
```

Un cycle produit une erreur explicite avec le chemin fermé et un code de sortie 2 (comportement attendu). Le benchmark intégral remplace les résultats dans le dossier results ; conserver une copie si vous voulez comparer plusieurs machines.

## Architecture
- cloudoptima/models.py : modèles structurés et lecture CSV.
- cloudoptima/graph.py : Kahn, DFS itératif de diagnostic, EST/EFT, makespan, chemin critique.
- cloudoptima/greedy.py : FCFS/SJF/LJF, Activity Selection.
- cloudoptima/weighted.py : DP, recherche binaire faite à la main, baseline linéaire, reconstruction.
- cloudoptima/telemetry.py : Maximum Subarray D&C, Kadane, Merge Sort stable, agrégation de shards.
- cloudoptima/generate.py : datasets avec graine déterministe et cycle injectable.
- cloudoptima/benchmark.py : mesures, vérifications et figures.
- main.py : CLI ; app.py : interface Streamlit.
- tests/ : tests unitaires et validations exhaustives.
- data/ : exemples + jeux de données synthétiques larges.
- results/ : résultats mesurés, graphiques et journal de tests.
- Rapport_Benchmark.pdf : explications, preuves et résultats.
- GUIDE_ALGORITHMES.md : guide de révision et préparation de soutenance.

## Données
Les durées de tâches et de jobs sont des entiers positifs en ms. Les réservations utilisent des créneaux entiers abstraits [start_time, end_time) et des revenus entiers non négatifs en USD ; deux réservations peuvent se toucher. Dépendances séparées par un point-virgule. CPU : timestamp entier strictement croissant dans chaque fichier et delta signé. Les séries n'ont pas de charge initiale. Tous les CSV sont synthétiques, sans données client réelles.

Le générateur complet fournit les réservations n=100, 1000, 10000, 50000, un DAG de 10000 tâches, une série CPU de 500000 observations, un exemple cyclique et des démos lisibles.

## Résultats de la démo
- Graphe : chemin A → C → D → E et makespan 14 000 ms.
- Batch : FCFS 8250 ms, SJF 3000 ms, LJF 9000 ms d'attente moyenne.
- Greedy réserve A, C, D (150 USD), contre B (300 USD) pour DP ; gap 50 %.
- CPU : indices 1 à 5 inclus, somme 9, identique pour D&C et Kadane.

## Hypothèses et limites
Le DAG suppose des ressources parallèles suffisantes ; le makespan est donc la borne optimale sous contraintes de précédence seules. Le batch suppose tous les jobs disponibles à t=0 sur un seul CPU sans préemption (FCFS = ordre du fichier). Les réservations occupent une seule ressource exclusive. La charge CPU est une variation nette cumulée, pas la charge absolue ni une alerte SLA. Aucune allocation réelle, VM, GPU, prévision ML ou gestion distribuée n'est implémentée ; l'agrégation multi-fichier simule des journaux de plusieurs serveurs. Le dashboard limite les Gantt à 100 lignes et échantillonne les courbes longues pour l'affichage, sans limiter les calculs.

## Vérifier le dashboard et régénérer le rapport

```powershell
.\.venv\Scripts\python.exe tests/dashboard_smoke.py
.\.venv\Scripts\python.exe make_report.py
```
Le smoke test parcourt les six pages, vérifie l’affichage du cycle et le mode de génération du DAG. Le rapport fourni correspond aux mesures originales ; actualiser le protocole et les informations de machine si vous répétez le benchmark.

## GitHub
Créer un dépôt vide (sans README préinitialisé), puis dans le terminal :
```powershell
git init
git add .
git commit -m "Implement CloudOptima scheduling engine"
git branch -M main
git remote add origin https://github.com/VOTRE_COMPTE/cloudoptima.git
git push -u origin main
```
Remplacer VOTRE_COMPTE ; le dépôt n'a pas été publié à votre place. Personnaliser les noms du groupe, lire le code, reproduire les mesures sur votre PC, puis valider les modalités de remise avec le professeur. Le cahier des charges indique individuel ou binôme ; confirmer avec lui si votre groupe compte davantage de personnes.
