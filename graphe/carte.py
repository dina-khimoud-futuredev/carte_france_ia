import matplotlib.pyplot as plt

class Carte:
    def __init__(self, graphe, carte_loc="data/france.png"):
        self.graphe = graphe
        self.carte = plt.imread(carte_loc)
        self.hauteur = self.carte.shape[0]

    # On ajoute un paramètre ax pour dessiner dans le canvas PyQt
    def afficher(self, ax=None):
        if ax is None:
            ax = plt.gca()
        ax.imshow(self.carte)
        for n in self.graphe.dic_noeud.values():
            x1, y1 = n.position[0], n.position[1]
            for a in n.aretes:
                x2, y2 = a[0].position[0], a[0].position[1]
                ax.plot([x1, x2], [self.hauteur - y1, self.hauteur - y2], color="black", lw=1)
