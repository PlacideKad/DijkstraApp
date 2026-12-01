"""Widget Matplotlib intégré à Qt pour afficher le graphe."""

import networkx as nx
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtWidgets import QVBoxLayout, QWidget


class GraphView(QWidget):
    NODE_COLOR = "#214175"
    BACKGROUND_COLOR = "#1e293b"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.figure = Figure(figsize=(8, 8), facecolor=self.BACKGROUND_COLOR)
        self.canvas = FigureCanvasQTAgg(self.figure)
        layout = QVBoxLayout(self)
        layout.addWidget(self.canvas)

    def set_graph(self, graph: nx.Graph) -> None:
        self.figure.clear()
        axes = self.figure.add_subplot(111)
        axes.set_facecolor(self.BACKGROUND_COLOR)
        positions = nx.spring_layout(graph, seed=7)
        labels = {node: chr(ord("A") + node) for node in graph.nodes}
        nx.draw(
            graph,
            positions,
            ax=axes,
            labels=labels,
            with_labels=True,
            node_color=self.NODE_COLOR,
            edge_color="#cbd5e1",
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
