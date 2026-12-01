"""Algorithme de Dijkstra pour les graphes pondérés de l'application."""

from heapq import heappop, heappush

import networkx as nx


def _vertex_from_label(label: str, graph: nx.Graph) -> int:
    normalized = label.strip().upper()
    if len(normalized) != 1 or not ("A" <= normalized <= "Z"):
        raise ValueError("Saisissez une lettre entre A et Z pour chaque sommet.")
    vertex = ord(normalized) - ord("A")
    if vertex not in graph:
        raise ValueError(f"Le sommet {normalized} n'existe pas dans le graphe.")
    return vertex


def dijkstra(graph: nx.Graph, start_label: str, end_label: str) -> tuple[list[str], float]:
    """Retourne le chemin de poids minimal et sa distance totale."""
    start = _vertex_from_label(start_label, graph)
    end = _vertex_from_label(end_label, graph)

    distances = {node: float("inf") for node in graph.nodes}
    previous: dict[int, int] = {}
    distances[start] = 0
    queue: list[tuple[float, int]] = [(0, start)]

    while queue:
        current_distance, current = heappop(queue)
        if current_distance != distances[current]:
            continue
        if current == end:
            break

        for neighbor, edge_data in graph.adj[current].items():
            if graph.is_multigraph():
                weight = min(data.get("weight", 1) for data in edge_data.values())
            else:
                weight = edge_data.get("weight", 1)
            candidate = current_distance + weight
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                previous[neighbor] = current
                heappush(queue, (candidate, neighbor))

    if distances[end] == float("inf"):
        raise ValueError(f"Aucun chemin ne relie {start_label.strip().upper()} à {end_label.strip().upper()}.")

    path = [end]
    while path[-1] != start:
        path.append(previous[path[-1]])
    path.reverse()
    labels = [chr(ord("A") + node) for node in path]
    return labels, distances[end]
