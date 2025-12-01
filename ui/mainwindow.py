from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QCompleter, QComboBox, QListWidget
)
from PyQt6.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from graphe.utils import chercher_ville_par_nom, distance_km
from graphe.carte import Carte
import difflib

class MplCanvas(FigureCanvasQTAgg):
    def __init__(self):
        self.fig = Figure(figsize=(6, 6))
        self.fig.patch.set_facecolor('#e0f2ff')  
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor('#e0f2ff')
        super().__init__(self.fig)

class MainWindow(QMainWindow):
    def __init__(self, graphe):
        super().__init__()

        self.graphe = graphe
        self.setWindowTitle("Carte de France - Chemin optimal")
        self.setGeometry(100, 50, 1100, 650)

        # --- Style moderne ---
        self.setStyleSheet("""
            QWidget {
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 14px;
            }
            QLineEdit, QComboBox, QListWidget {
                background-color: #f7fbff;
                padding: 6px;
                border-radius: 6px;
                border: 1px solid #a3c2ff;
            }
            QPushButton {
                background-color: #80b3ff;
                color: black;  /* texte noir */
                padding: 12px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #3399ff;
            }
            QLabel {
                font-weight: bold;
                color: #1a1a1a;
            }
            QMainWindow {
                background-color: #dceeff;
            }
        """)

        # Widget central
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout()
        central.setLayout(layout)

        # --- Partie gauche : contrôles ---
        left_panel = QVBoxLayout()
        left_panel.setSpacing(10)
        left_widget = QWidget()
        left_widget.setLayout(left_panel)
        left_widget.setStyleSheet("""
            background-color: #cfe7ff;
            border-radius: 12px;
            padding: 20px;
        """)
        layout.addWidget(left_widget, 1)

        left_panel.addStretch()

        # Ville de départ
        left_panel.addWidget(QLabel("Ville de départ :"))
        self.depart_input = QLineEdit()
        completer_dep = QCompleter(self.get_villes())
        completer_dep.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.depart_input.setCompleter(completer_dep)
        left_panel.addWidget(self.depart_input)

        # Ville d'arrivée
        left_panel.addWidget(QLabel("Ville d'arrivée :"))
        self.arrivee_input = QLineEdit()
        completer_arr = QCompleter(self.get_villes())
        completer_arr.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.arrivee_input.setCompleter(completer_arr)
        left_panel.addWidget(self.arrivee_input)

        # Algorithme
        left_panel.addWidget(QLabel("Algorithme :"))
        self.algo_cb = QComboBox()
        self.algo_cb.addItems(["Dijkstra", "A*"])
        left_panel.addWidget(self.algo_cb)

        # Bouton calcul avec texte noir
        self.btn = QPushButton("🔍 Calculer le chemin")
        self.btn.clicked.connect(self.calculer)
        left_panel.addWidget(self.btn)

        # Distance totale
        self.distance_label = QLabel("")
        left_panel.addWidget(self.distance_label)

        # Liste des villes traversées
        left_panel.addWidget(QLabel("Villes traversées :"))
        self.villes_list = QListWidget()
        left_panel.addWidget(self.villes_list)

        left_panel.addStretch()

        # --- Partie droite : carte ---
        self.canvas = MplCanvas()
        layout.addWidget(self.canvas, 3)

        # Afficher la carte initiale
        self.afficher_carte_initiale()

    # --- Méthodes ---
    def get_villes(self):
        return [n.chef_lieu for n in self.graphe.dic_noeud.values()]

    def corriger_nom(self, nom):
        villes = self.get_villes()
        res = difflib.get_close_matches(nom, villes, n=1)
        return res[0] if res else None

    def afficher_carte_initiale(self):
        self.canvas.ax.clear()
        self.canvas.ax.axis('off')
        carte = Carte(self.graphe, carte_loc="data/france.png")
        carte.afficher(ax=self.canvas.ax)
        self.canvas.draw()

    def calculer(self):
        depart_nom = self.depart_input.text().strip()
        arrivee_nom = self.arrivee_input.text().strip()

        depart = chercher_ville_par_nom(self.graphe, depart_nom)
        arrivee = chercher_ville_par_nom(self.graphe, arrivee_nom)

        if not depart:
            suggestion = self.corriger_nom(depart_nom)
            if suggestion:
                QMessageBox.information(
                    self, "Correction",
                    f"La ville '{depart_nom}' n'existe pas. Vous vouliez dire '{suggestion}' ?"
                )
                depart_nom = suggestion
                depart = chercher_ville_par_nom(self.graphe, depart_nom)
            else:
                QMessageBox.warning(self, "Erreur", f"La ville '{depart_nom}' n'existe pas !")
                return

        if not arrivee:
            suggestion = self.corriger_nom(arrivee_nom)
            if suggestion:
                QMessageBox.information(
                    self, "Correction",
                    f"La ville '{arrivee_nom}' n'existe pas. Vous vouliez dire '{suggestion}' ?"
                )
                arrivee_nom = suggestion
                arrivee = chercher_ville_par_nom(self.graphe, arrivee_nom)
            else:
                QMessageBox.warning(self, "Erreur", f"La ville '{arrivee_nom}' n'existe pas !")
                return

        # Algorithme choisi
        algo = self.algo_cb.currentText()
        if algo == "Dijkstra":
            result = self.graphe.dijkstra(depart, arrivee)
        elif algo == "A*":
            result = self.graphe.astar(depart, arrivee)
        else:
            QMessageBox.warning(self, "Erreur", "Algorithme inconnu")
            return

        if result is None:
            QMessageBox.warning(self, "Erreur", "Aucun chemin trouvé.")
            return

        distances, prec = result
        chemin = self.graphe.reconstruire_chemin(prec, depart, arrivee)

        if not chemin:
            QMessageBox.warning(self, "Erreur", "Aucun chemin trouvé.")
            return

        # Distance totale
        total_distance = sum(distance_km(chemin[i], chemin[i + 1]) for i in range(len(chemin) - 1))
        self.distance_label.setText(f"Distance totale : {total_distance:.2f} km")

        # Liste des villes traversées
        self.villes_list.clear()
        for noeud in chemin:
            self.villes_list.addItem(noeud.chef_lieu)

        # Affichage graphique
        self.canvas.ax.clear()
        carte = Carte(self.graphe, carte_loc="data/france.png")
        carte.afficher(ax=self.canvas.ax)

        x = [n.position[0] for n in chemin]
        y = [carte.hauteur - n.position[1] for n in chemin]
        self.canvas.ax.plot(x, y, lw=3, color="red")
        self.canvas.draw()
