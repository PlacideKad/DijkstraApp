"""Fenêtre principale et coordination entre l'éditeur et la vue du graphe."""

from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QWidget

from .graph_model import graph_from_adjacency, graph_from_incidence
from .graph_view import GraphView
from .matrix_editor import MatrixEditor


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Projet Dijkstra")
        container = QWidget(self)
        layout = QHBoxLayout(container)
        self.setCentralWidget(container)

        self.graph_view = GraphView(container)
        self.graph_view.setStyleSheet(
            "background-color: #1e293b; border: 2px solid #334155; border-radius: 10px;"
        )
        self.editor = MatrixEditor(container)
        layout.addWidget(self.graph_view, 5)
        layout.addWidget(self.editor, 2)

        self.editor.create_button.clicked.connect(self.create_graph)
        self.graph_view.set_graph(graph_from_adjacency([[0, 0], [0, 0]]))

    def create_graph(self) -> None:
        try:
            matrix = self.editor.read_matrix()
            if self.editor.matrix_type.currentText() == "Adjacence":
                graph = graph_from_adjacency(matrix)
            else:
                graph = graph_from_incidence(matrix, self.editor.read_edge_weights())
        except ValueError as error:
            self.editor.show_error(str(error))
            return
        self.graph_view.set_graph(graph)
