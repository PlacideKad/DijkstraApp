"""Point d'entrée de l'application."""

import sys

from PySide6.QtWidgets import QApplication

from incidence_graph.window import MainWindow


def main() -> int:
  app = QApplication(sys.argv)
  window = MainWindow()
  window.showMaximized()
  return app.exec()


if __name__ == "__main__":
  raise SystemExit(main())
