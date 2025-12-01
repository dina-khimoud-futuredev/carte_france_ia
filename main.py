from PyQt6.QtWidgets import QApplication
from ui.mainwindow import MainWindow
from graphe.graphe import Graphe

import sys

def main():
    app = QApplication(sys.argv)

    g = Graphe()
    window = MainWindow(g)
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
