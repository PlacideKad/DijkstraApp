"""Widget Matplotlib intégré à Qt pour afficher le graphe."""

import networkx as nx
from collections.abc import Sequence
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtWidgets import QVBoxLayout, QWidget


class GraphView(QWidget):
    NODE_COLOR = "#214175"
    PATH_NODE_COLOR = "#87401d"
    PATH_EDGE_COLOR = "#9e6439"
    EDGE_COLOR = "#cbd5e1"
    BACKGROUND_COLOR = "#1e293b"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.figure = Figure(figsize=(8, 8), facecolor=self.BACKGROUND_COLOR)
        self.canvas = FigureCanvasQTAgg(self.figure)
        layout = QVBoxLayout(self)
        layout.addWidget(self.canvas)

    def set_graph(
        self, graph: nx.Graph, highlighted_path: Sequence[int] | None = None
    ) -> None:
        self.figure.clear()
        axes = self.figure.add_subplot(111)
        axes.set_facecolor(self.BACKGROUND_COLOR)
        positions = nx.spring_layout(graph, seed=7)
        labels = {node: chr(ord("A") + node) for node in graph.nodes}
        path_nodes = set(highlighted_path or ())
        path_pairs = {
            frozenset((left, right))
            for left, right in zip(highlighted_path or (), (highlighted_path or ())[1:])
        }
        node_colors = [
            self.PATH_NODE_COLOR if node in path_nodes else self.NODE_COLOR
            for node in graph.nodes
        ]
        edge_colors = self._edge_colors(graph, path_pairs)
        nx.draw(
            graph,
            positions,
            ax=axes,
            labels=labels,
            with_labels=True,
            node_color=node_colors,
            edge_color=edge_colors,
            width=2.5,
            node_size=1400,
            font_size=12,
            font_color="white",
        )
        if graph.is_multigraph():
            self._draw_multigraph_weights(axes, graph, positions)
        else:
            edge_labels = {
                (u, v): self._format_weight(data.get("weight", 1))
                for u, v, data in graph.edges(data=True)
            }
            nx.draw_networkx_edge_labels(
                graph,
                positions,
                edge_labels=edge_labels,
                ax=axes,
                font_color="#fbbf24",
                font_size=10,
                rotate=False,
                bbox={"alpha": 0.75, "color": self.BACKGROUND_COLOR, "pad": 1},
            )
        self.figure.tight_layout()
        self.canvas.draw()

    def _edge_colors(self, graph: nx.Graph, path_pairs: set[frozenset[int]]) -> list[str]:
        if graph.is_multigraph():
            colors = []
            for u, v, key, data in graph.edges(keys=True, data=True):
                pair = frozenset((u, v))
                parallel_edges = graph[u][v]
                minimum_key = min(
                    parallel_edges,
                    key=lambda edge_key: parallel_edges[edge_key].get("weight", 1),
                )
                on_path = pair in path_pairs and key == minimum_key
                colors.append(self.PATH_EDGE_COLOR if on_path else self.EDGE_COLOR)
            return colors
        return [
            self.PATH_EDGE_COLOR if frozenset((u, v)) in path_pairs else self.EDGE_COLOR
            for u, v in graph.edges()
        ]

    @staticmethod
    def _format_weight(weight: float) -> str:
        return str(int(weight)) if float(weight).is_integer() else str(weight)

    def _draw_multigraph_weights(self, axes, graph, positions) -> None:
        edge_groups: dict[tuple[int, int], list[tuple[int, float]]] = {}
        for u, v, key, data in graph.edges(keys=True, data=True):
            pair = (min(u, v), max(u, v))
            edge_groups.setdefault(pair, []).append((key, data.get("weight", 1)))

        for (u, v), edges in edge_groups.items():
            x1, y1 = positions[u]
            x2, y2 = positions[v]
            dx, dy = x2 - x1, y2 - y1
            length = (dx * dx + dy * dy) ** 0.5 or 1
            perpendicular = (-dy / length, dx / length)
            for index, (_, weight) in enumerate(edges):
                offset = (index - (len(edges) - 1) / 2) * 0.12
                x = (x1 + x2) / 2 + perpendicular[0] * offset
                y = (y1 + y2) / 2 + perpendicular[1] * offset
                axes.text(
                    x, y, self._format_weight(weight), color="#fbbf24", fontsize=10,
                    ha="center", va="center",
                    bbox={"alpha": 0.8, "color": self.BACKGROUND_COLOR, "pad": 1},
                )
