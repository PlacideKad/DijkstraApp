from PySide6.QtWidgets import QApplication, QWidget, QGridLayout, QVBoxLayout, QHBoxLayout, QPushButton, QMainWindow, QLabel, QSpinBox, QTableWidget
from PySide6.QtCore import Qt, QObject, Signal
import sys
import networkx as nx
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
import numpy as np

class State(QObject):
  changed=Signal(object)

  def __init__(self, init_value):
    super().__init__()
    self._value=init_value

  def set(self, new_value):
    self._value=new_value
    self.changed.emit(new_value)

  def get(self):
    return self._value

app=QApplication(sys.argv)
window=QMainWindow()
window.setWindowTitle("Projet Dijkstra")

main_container=QWidget()
main_container_layout=QHBoxLayout()
main_container.setLayout(main_container_layout)
window.setCentralWidget(main_container)
graph_visualisation_container=QWidget()
main_container_layout.addWidget(graph_visualisation_container,5)
graph_visualisation_container.setStyleSheet("""
  QWidget {
    background-color: #1e293b;
    border: 2px solid #334155;
    border-radius: 10px;
  }
""")

user_board_container=QWidget()
main_container_layout.addWidget(user_board_container,2)
user_board_container.setStyleSheet("""
  QWidget#menu{
    background-color: #1e293b;
    border: 2px solid #334155;
    border-radius: 10px;
  }
""")
user_board_container.setObjectName("menu")


user_board_layout=QVBoxLayout()
user_board_container.setLayout(user_board_layout)

title=QLabel("Insérer une matrice d'incidence")
title.setStyleSheet("""
  QLabel {
    font-size: 24px;
    font-weight: 700;
    color: white;
    padding: 10px;
    border:none
  }
""")
user_board_layout.addWidget(title,1)

nb_sommets_widget=QWidget()
nb_sommets_widget.setStyleSheet("""
  QWidget#sommets{
    border: 2px solid #334155;
    border-radius: 10px;
  }
""")
nb_sommets_widget.setObjectName("sommets")
nb_sommets_layout=QVBoxLayout()
nb_sommets_widget.setLayout(nb_sommets_layout)

label_nb_sommet=QLabel("Nombre de sommets")
nb_sommets_layout.addWidget(label_nb_sommet,1)
label_nb_sommet.setStyleSheet("""
  QLabel {
    font-size: 14px;
    font-weight: 200;
    color: white;
    padding: 10px;
    border:none
  }
""")
nb_sommet=QSpinBox()
nb_sommet.setMinimum(2)
nb_sommet.setMaximum(26)
nb_sommet.setFixedSize(50,30)
nb_sommets_layout.addWidget(nb_sommet)

user_board_layout.addWidget(nb_sommets_widget,1)

lettres=["A","B","C","D","E","F","G","H","I","J",
         "K","L","M","N","O","P","Q","R","S","T",
         "U","V","W","X","Y","Z"]


counter=State(2)
tableau_widget=QTableWidget(counter.get(),counter.get(),user_board_container)
tableau_widget.setHorizontalHeaderLabels(lettres[0:counter.get()])
tableau_widget.setVerticalHeaderLabels(lettres[0:counter.get()])

def update_counter(val):
  counter.set(int(val))

def update_table(val):
  tableau_widget.setRowCount(val)
  tableau_widget.setColumnCount(val)
  tableau_widget.setVerticalHeaderLabels(lettres[0:val])
  tableau_widget.setHorizontalHeaderLabels(lettres[0:val])
nb_sommet.textChanged.connect(update_counter)
counter.changed.connect(update_table)
user_board_layout.addWidget(tableau_widget,5)

validation_zone=QWidget(user_board_container)
user_board_layout.addWidget(validation_zone,1)
valider=QPushButton("Créer le graphe",validation_zone)
valider.setFixedSize(300,60)
valider.setCursor(Qt.CursorShape.PointingHandCursor)
validation_zone_layout=QGridLayout()
validation_zone.setLayout(validation_zone_layout)
validation_zone_layout.addWidget(valider,1,1,Qt.AlignmentFlag.AlignVCenter)

user_board_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
user_board_layout.addWidget(QWidget(),1)

matrice_incidente=State([[0,0],[0,0]])

def update_matrice_incidente():
  res=[]
  for i in range(tableau_widget.rowCount()):
    row=[]
    for j in range(tableau_widget.columnCount()):
      el=tableau_widget.item(i,j)
      if el is not None:
        if el.text().strip()=='':
          row.append(0)
          continue
        if not el.text().isdigit():
          print(f"Valeures non numerique insérée dans la matrice incidente\nLigne{i+1} Colonne {i+1} : {el.text()} ")
          return
        if int(el.text()) not in (0,1):
          print(f"Valeures incorrecte insérée dans la matrice incidente\nLigne {i+1}, Colonne {j+1} : {el.text()}")
          return
        row.append(int(el.text()))
      else:
        row.append(0)
    res.append(row)
  matrice_incidente.set(res)
valider.clicked.connect(update_matrice_incidente)

def construire_graphe(matrice):
  np_matrix=np.array(matrice)
  G=nx.from_numpy_array(np_matrix)
  return G

class GraphWidget(QWidget):
  def __init__(self, graphe,parent=None):
    super().__init__(parent)
    self.figure=Figure(figsize=(8,8))
    self.canvas= FigureCanvasQTAgg(self.figure)
    layout=QVBoxLayout(self)
    layout.addWidget(self.canvas)
    self.afficher_graphe(graphe)

  def afficher_graphe(self,graphe):
    ax=self.figure.add_subplot(111)
    ax.clear()
    positions=nx.spring_layout(graphe)
    mapping_labels={node:f"{lettres[node]}" for node in graphe.nodes()}
    nx.draw(
      graphe,
      positions,
      ax=ax,
      labels=mapping_labels,
      with_labels=True,
      node_color="#1e293b",
      width=2.5,
      node_size=1400,
      font_size=12,
      font_color="white"
    )
    self.canvas.draw()

  def update(self, new_graphe):
    self.figure.clear()
    ax=self.figure.add_subplot(111)
    positions=nx.spring_layout(new_graphe)
    mapping_labels={node:f"{lettres[node]}" for node in new_graphe.nodes()}

    nx.draw(
      new_graphe,
      positions,
      labels=mapping_labels,
      ax=ax,
      with_labels=True,
      node_color="#214175",
      width=2.5,
      node_size=1400,
      font_size=12,
      font_color="white"
    )
    self.canvas.draw()

G=construire_graphe(matrice_incidente.get())
graph_widget=GraphWidget(G,graph_visualisation_container)

def update_graph(M):
  G=construire_graphe(M)
  graph_widget.update(G)

matrice_incidente.changed.connect(update_graph)

graph_layout=QHBoxLayout()
graph_visualisation_container.setLayout(graph_layout)
graph_layout.addWidget(graph_widget)
graph_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
window.showMaximized()
window.show()
sys.exit(app.exec())
