"""Validation de matrice et conversion vers NetworkX."""

from collections.abc import Sequence
from math import isfinite

import networkx as nx


class IncidenceMatrixError(ValueError):
    """Matrice d'incidence invalide ou colonne qui ne représente pas une arête."""


def _validated_rows(matrix: Sequence[Sequence[float]]) -> list[list[float]]:
    rows = [list(row) for row in matrix]
    if not rows:
        raise IncidenceMatrixError("La matrice doit contenir au moins un sommet.")
    edge_count = len(rows[0])
    if any(len(row) != edge_count for row in rows):
        raise IncidenceMatrixError("Toutes les lignes doivent avoir la même longueur.")
    if any(not isinstance(value, (int, float)) or not isfinite(value) or value < 0
           for row in rows for value in row):
        raise IncidenceMatrixError("Les valeurs doivent être des nombres positifs ou nuls.")
    return rows


def graph_from_adjacency(matrix: Sequence[Sequence[float]]) -> nx.Graph:
    """Construit un graphe non orienté pondéré depuis une matrice d'adjacence."""
    rows = _validated_rows(matrix)
    if any(len(row) != len(rows) for row in rows):
        raise IncidenceMatrixError(
            "Une matrice d'adjacence doit avoir autant de colonnes que de lignes."
        )
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            if rows[i][j] != rows[j][i]:
                raise IncidenceMatrixError(
                    "La matrice d'adjacence doit être symétrique pour un graphe non orienté."
                )
    graph = nx.Graph()
    graph.add_nodes_from(range(len(rows)))
    for i in range(len(rows)):
        for j in range(i, len(rows)):
            weight = rows[i][j]
            if weight > 0:
                graph.add_edge(i, j, weight=weight)
    return graph


def graph_from_incidence(
    matrix: Sequence[Sequence[float]], weights: Sequence[float] | None = None
) -> nx.MultiGraph:
    """Construit un graphe non orienté; chaque colonne doit contenir deux 1.

    Les lignes représentent les sommets et les colonnes les arêtes. Un
    MultiGraph conserve les arêtes parallèles, contrairement à Graph.
    """
    rows = _validated_rows(matrix)
    edge_count = len(rows[0])
    if any(value not in (0, 1) for row in rows for value in row):
        raise IncidenceMatrixError("La matrice d'incidence ne peut contenir que des 0 et des 1.")
    edge_weights = list(weights) if weights is not None else [1.0] * edge_count
    if len(edge_weights) != edge_count:
        raise IncidenceMatrixError("Il faut saisir un poids pour chaque arête.")
    if any(not isinstance(weight, (int, float)) or not isfinite(weight) or weight <= 0
           for weight in edge_weights):
        raise IncidenceMatrixError("Chaque poids doit être un nombre strictement positif.")

    graph = nx.MultiGraph()
    graph.add_nodes_from(range(len(rows)))
    for edge_index in range(edge_count):
        endpoints = [row_index for row_index, row in enumerate(rows) if row[edge_index]]
        if len(endpoints) != 2:
            raise IncidenceMatrixError(
                f"La colonne {edge_index + 1} doit contenir exactement deux 1 "
                "(les deux extrémités de l'arête)."
            )
        graph.add_edge(*endpoints, weight=edge_weights[edge_index])
    return graph
