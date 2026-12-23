# Guide de compréhension — CloudOptima

## 1. Le domaine
Un data center exécute des workloads. L'ordonnanceur prend des décisions à partir de contraintes et d'objectifs. Notre projet sépare quatre problèmes, résolus de manière indépendante ; ce n'est pas un véritable orchestrateur cloud.

## 2. Dépendances : Kahn et chemin critique
Exemple : A(2s) précède B(3s) et C(4s) ; B et C précèdent D(6s), qui précède E(2s).
- L'indegree est le nombre de prérequis restants.
- Initialiser la file avec A ; retirer A, mettre B et C en file ; retirer B puis C, mettre D en file ; D débloque E.
- Un tri topologique respecte chaque arête. Si la file est vide alors que des tâches restent, il existe un cycle. Le DFS du sous-graphe restant retrouve un cycle fermé, sans confondre les descendants bloqués avec les sommets du cycle.
- EST[v] = max(EST[u] + d[u]) pour chaque prédécesseur u ; une source commence à zéro. EFT[v] = EST[v] + d[v]. Le makespan est le plus grand EFT.
- D commence à max(2+3, 2+4)=6. E finit à 14. Remonter les parents ayant donné le maximum : E,D,C,A, puis inverser.
- Temps O(V+E), mémoire O(V+E) pour la liste d'adjacence, degrés, file et résultats. Avec suffisamment de ressources, aucune solution ne peut battre la longueur du chemin critique, et l'ordonnancement EST l'atteint.

## 3. Greedy : deux objectifs
Batch non préemptif, tous les jobs disponibles à t=0 : [8,2,5,1] secondes.
FCFS attend [0,8,10,15] donc 8.25s ; SJF [1,2,5,8] attend [0,1,3,8] donc 3s ; LJF [8,5,2,1] attend [0,8,13,15] donc 9s.
Preuve SJF : si deux jobs adjacents de durées a>b apparaissent dans cet ordre, permuter ces deux jobs réduit la somme des attentes de a-b, sans affecter les autres. Un ordre croissant est optimal. FCFS O(n) (ordre donné), SJF/LJF O(n log n) pour le tri, O(n) pour calculer l'attente et le turnaround (attente + durée).
Activity Selection : sélectionner l'intervalle qui finit le plus tôt, puis répéter sur les compatibles. Un optimum peut remplacer sa première réservation par celle qui finit le plus tôt sans perdre de compatibilité ; induction. O(n log n) via tri, puis scan linéaire. Optimal pour le nombre, pas pour le revenu.

## 4. Programmation dynamique : revenu maximal
Trier par fin :
| i | Client | Créneau | Revenu | p(i) | dp[i] |
|---|---|---|---|---|---|
| 0 | - | - | 0 | - | 0 |
| 1 | A | 8–10 | 50 | 0 | 50 |
| 2 | C | 10–11 | 40 | 1 | 90 |
| 3 | B | 9–12 | 300 | 0 | 300 |
| 4 | D | 11–13 | 60 | 2 | 300 |

État dp[i] : meilleur revenu sur les i premiers jobs triés. Une solution optimale exclut i ou inclut i et donc ne peut utiliser que le préfixe compatible p(i). Les deux choix couvrent toutes les possibilités :
dp[i] = max(dp[i-1], revenue[i] + dp[p(i)]).
p(i) est un indice 1-based, 0 signifie aucun job. Si on inclut i pendant la reconstruction, on saute à p(i) ; sinon on décrémente i. En cas d'égalité, l'implémentation exclut le job courant, ce qui donne quand même un optimum.
Tri O(n log n), n recherches O(log n), DP O(n), reconstruction O(n), mémoire O(n). Une recherche linéaire de p(i) peut prendre O(n) par réservation, soit O(n²) au pire.
Gap (%) = 100 × (revenu optimal − revenu Greedy) / revenu optimal. Convention : 0 si les deux revenus sont nuls.

## 5. Maximum Subarray
[-4,3,-1,5,-2,4,-7,2] → [3,-1,5,-2,4] = 9, indices 1 à 5 inclus.
D&C : résoudre la moitié gauche et droite, calculer le meilleur suffixe gauche plus le meilleur préfixe droit en O(T), choisir le meilleur des trois. Tout sous-tableau appartient à un de ces trois cas. T(n)=2T(n/2)+O(n) donc O(n log n), pile O(log n), pas de copie de sous-tableaux.
Kadane : meilleur segment finissant à i : max(a[i], a[i]+current). Le meilleur global est le maximum de tous les current. O(T), espace supplémentaire O(1). Un tableau tout négatif donne le plus grand élément, pas zéro. En cas d'égalité, les deux versions préfèrent le début le plus tôt puis la fin la plus tôt.

Merge Sort : scinder, trier récursivement, fusionner deux listes triées par un parcours linéaire stable. O(T log T) temps, O(T) mémoire. Pour agréger plusieurs journaux, sommer les deltas aux timestamps communs, trier chronologiquement, puis classer par delta décroissant.

## 6. Soutenance : questions
1. Pourquoi un DAG ? Les cycles empêchent un ordre de précédence valide.
2. Pourquoi utiliser un tri topologique ? Il garantit le calcul des prédécesseurs avant leurs successeurs.
3. Pourquoi le makespan n'est-il pas la somme des durées ? Les tâches indépendantes peuvent s'exécuter en parallèle.
4. Pourquoi SJF n'est-il pas universel ? Son optimalité démontrée suppose l'arrivée simultanée, durées connues et une ressource.
5. Une solution avec plus de réservations est-elle plus rentable ? Non : A,C,D rapportent 150 USD ; B seul rapporte 300.
6. Pourquoi binary search ? Les fins sont triées : chaque test élimine la moitié du domaine.
7. Comment vérifier la reconstruction ? Tester la compatibilité et la somme des revenus, comparer à une recherche exhaustive sur petits cas.
8. Pourquoi deux algorithmes CPU ? Même résultat attendu, mais coûts différents ; on compare les performances expérimentalement.
9. Que mesurent les benchmarks ? Temps de calcul en ms, hors génération/lecture ; médiane de trois répétitions.
10. C'est du Machine Learning ? Non : optimisation exacte d'objectifs bien définis, utile notamment pour les pipelines ML.

## 7. Démonstration conseillée
Lancer le dashboard. Montrer le Gantt et le chemin critique, injecter un cycle, comparer les temps d'attente, les deux solutions de réservation, puis le burst. Afficher les courbes mesurées et expliquer pourquoi elles suivent (approximativement) les complexités théoriques. Montrer la CLI et les tests. Utiliser les noms du groupe et vos propres mesures si vous refaites l'expérience.
