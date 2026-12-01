"""Éditeur Qt des matrices d'adjacence et d'incidence."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QComboBox,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)


class MatrixEditor(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("menu")
        self.setStyleSheet(
            "QWidget#menu { background-color: #1e293b; border: 2px solid #334155; "
            "border-radius: 10px; }"
            "QLabel { color: white; border: none; padding: 6px; }"
        )
        layout = QVBoxLayout(self)
        self.title_label = QLabel("Matrice d'adjacence pondérée")
        self.title_label.setStyleSheet("font-size: 22px; font-weight: 700; padding: 10px;")
        layout.addWidget(self.title_label)

        layout.addWidget(QLabel("Type de matrice"))
        self.matrix_type = QComboBox()
        self.matrix_type.addItems(["Adjacence", "Incidence"])
        layout.addWidget(self.matrix_type)

        controls = QHBoxLayout()
        self.vertex_count = self._counter("Sommets", 2, 26, controls)
        self.edge_count = self._counter("Arêtes", 1, 50, controls)
        self.edge_count_group = controls.itemAt(1).layout()
        layout.addLayout(controls)

        self.table = QTableWidget(2, 2, self)
        self.table.setToolTip("Lignes : sommets. Colonnes : arêtes.")
        layout.addWidget(self.table, 1)

        self.weights_label = QLabel("Poids des arêtes (dans l'ordre des colonnes)")
        layout.addWidget(self.weights_label)
        self.weights_table = QTableWidget(1, 1, self)
        self.weights_table.setVerticalHeaderLabels(["Poids"])
        self.weights_table.setToolTip("Un poids strictement positif par arête.")
        layout.addWidget(self.weights_table)
        self._refresh_headers()

        self.create_button = QPushButton("Créer le graphe")
        self.create_button.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(self.create_button)

        path_controls = QHBoxLayout()
        self.start_vertex = QLineEdit()
        self.start_vertex.setPlaceholderText("Départ (ex. A)")
        self.start_vertex.setMaxLength(1)
        self.end_vertex = QLineEdit()
        self.end_vertex.setPlaceholderText("Arrivée (ex. D)")
        self.end_vertex.setMaxLength(1)
        path_controls.addWidget(self.start_vertex)
        path_controls.addWidget(self.end_vertex)
        layout.addLayout(path_controls)

        self.path_button = QPushButton("Calculer le plus court chemin")
        self.path_button.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(self.path_button)
        self.path_result = QLabel("Chemin : —")
        self.path_result.setWordWrap(True)
        layout.addWidget(self.path_result)
        self.vertex_count.valueChanged.connect(self._resize_table)
        self.edge_count.valueChanged.connect(self._resize_table)
        self.matrix_type.currentTextChanged.connect(self._matrix_type_changed)
        self._matrix_type_changed(self.matrix_type.currentText())

    @staticmethod
    def _counter(label: str, minimum: int, maximum: int, parent: QHBoxLayout) -> QSpinBox:
        group = QVBoxLayout()
        group.addWidget(QLabel(label))
        spin = QSpinBox()
        spin.setRange(minimum, maximum)
        group.addWidget(spin)
        parent.addLayout(group)
        return spin

    def _resize_table(self) -> None:
        vertices = self.vertex_count.value()
        self.table.setRowCount(vertices)
        self.table.setColumnCount(
            vertices if self.matrix_type.currentText() == "Adjacence" else self.edge_count.value()
        )
        self.weights_table.setColumnCount(self.edge_count.value())
        self._refresh_headers()

    def _matrix_type_changed(self, matrix_type: str) -> None:
        self.title_label.setText(
            "Matrice d'adjacence pondérée" if matrix_type == "Adjacence"
            else "Matrice d'incidence"
        )
        self.edge_count_group.setEnabled(matrix_type == "Incidence")
        incidence_mode = matrix_type == "Incidence"
        self.weights_label.setVisible(incidence_mode)
        self.weights_table.setVisible(incidence_mode)
        self._resize_table()

    def _refresh_headers(self) -> None:
        count = self.vertex_count.value()
        letters = [chr(ord("A") + i) for i in range(count)]
        self.table.setVerticalHeaderLabels(letters)
        if self.matrix_type.currentText() == "Adjacence":
            self.table.setHorizontalHeaderLabels(letters)
        else:
            self.table.setHorizontalHeaderLabels(
                [f"e{i + 1}" for i in range(self.edge_count.value())]
            )
        self.weights_table.setHorizontalHeaderLabels(
            [f"e{i + 1}" for i in range(self.edge_count.value())]
        )

    def _read_table(self, table: QTableWidget, *, incidence: bool = False) -> list[list[float]]:
        matrix: list[list[float]] = []
        for row in range(table.rowCount()):
            values = []
            for column in range(table.columnCount()):
                item = table.item(row, column)
                raw = item.text().strip() if item else ""
                if raw == "":
                    values.append(1.0 if table is self.weights_table else 0.0)
                else:
                    try:
                        value = float(raw.replace(",", "."))
                    except ValueError:
                        value = -1
                    if value < 0:
                        raise ValueError(
                            f"Valeur invalide à la ligne {row + 1}, colonne {column + 1} : "
                            "saisissez un nombre positif ou nul."
                        )
                    if incidence and value not in (0, 1):
                        raise ValueError("Une matrice d'incidence ne peut contenir que des 0 et des 1.")
                    values.append(value)
            matrix.append(values)
        return matrix

    def read_matrix(self) -> list[list[float]]:
        return self._read_table(
            self.table, incidence=self.matrix_type.currentText() == "Incidence"
        )

    def read_edge_weights(self) -> list[float]:
        return self._read_table(self.weights_table)[0]

    def show_error(self, message: str) -> None:
        QMessageBox.warning(self, "Matrice invalide", message)

    def show_path_result(self, message: str, *, error: bool = False) -> None:
        color = "#fca5a5" if error else "white"
        self.path_result.setStyleSheet(f"color: {color}; padding: 6px;")
        self.path_result.setText(message)
