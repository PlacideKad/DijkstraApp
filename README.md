# Projet de graphes et d’optimisation

Application de bureau Python permettant de construire un graphe non orienté à
partir d’une matrice d’adjacence ou d’incidence, d’attribuer des poids aux
arêtes et de rechercher un plus court chemin avec l’algorithme de Dijkstra.

## Prérequis

- Python 3.10 ou supérieur
- PySide6
- NetworkX
- Matplotlib

Installer les dépendances avec :

```bash
python -m pip install PySide6 networkx matplotlib
```

## Lancer l’application

Depuis le dossier du projet, exécuter :

```bash
python main.py
```

## Construire un graphe

Choisir le type de matrice, régler le nombre de sommets (de 2 à 26), remplir
la matrice, puis cliquer sur **Créer le graphe**. Les sommets sont nommés de
`A` à `Z`. Les cellules vides sont interprétées comme `0`.

### Matrice d’adjacence

- La matrice est carrée : lignes et colonnes correspondent aux sommets.
- Elle doit être symétrique, car le graphe est non orienté.
- `0` signifie qu’il n’y a pas d’arête; une valeur strictement positive est le
  poids de l’arête.
- Les nombres décimaux peuvent être saisis avec un point ou une virgule.

### Matrice d’incidence

- Les lignes correspondent aux sommets et les colonnes aux arêtes (`e1`, `e2`, …).
- Chaque colonne doit contenir exactement deux `1`, indiquant les extrémités
  de l’arête. Les autres cellules de la colonne contiennent `0` ou restent vides.
- Saisir les poids dans le tableau **Poids des arêtes**, sous la colonne
  correspondante. Un poids laissé vide vaut `1`.
- Les arêtes parallèles sont acceptées.

Les poids doivent être strictement positifs lorsqu’une arête existe. Une valeur
nulle signifie qu’aucune arête n’est présente dans une matrice d’adjacence.

## Trouver le plus court chemin

Après avoir créé le graphe, saisir les lettres du sommet de départ et du sommet
d’arrivée (par exemple `A` et `D`), puis cliquer sur **Calculer le plus court
chemin**. L’interface affiche le chemin et sa distance totale. Elle signale
également les sommets inconnus et les cas où aucun chemin n’existe.

Les sommets du chemin calculé sont colorés en `#87401d` et ses arêtes en
`#9e6439`. Pour des arêtes parallèles, l’arête de poids minimal est mise en
évidence.

## Organisation du code

- `main.py` : point d’entrée de l’application.
- `incidence_graph/matrix_editor.py` : interface de saisie et validation des
  valeurs entrées dans les tableaux.
- `incidence_graph/graph_model.py` : validation des matrices et construction
  des graphes NetworkX pondérés.
- `incidence_graph/shortest_path.py` : résolution du plus court chemin par
  Dijkstra.
- `incidence_graph/graph_view.py` : dessin du graphe, des poids et du chemin
  sélectionné.
- `incidence_graph/window.py` : assemblage de la fenêtre et coordination des
  composants.
