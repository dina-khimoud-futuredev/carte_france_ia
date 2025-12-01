from .noeud import Noeud
from .utils import distance_km

class Graphe:
    def __init__(self):
        self.dic_noeud = {}
        self.lire_villes()
        self.lire_routes()

    def lire_villes(self, chemin="data/villes.dat"):
        with open(chemin, 'r') as f:
            for line in f:
                try:
                    dep, nom, x, y = line.strip().split(";")
                    self.dic_noeud[int(dep)] = Noeud(int(dep), nom, [int(x), int(y)])
                except ValueError:
                    continue

    def lire_routes(self, chemin="data/routes.dat"):
        with open(chemin, 'r') as f:
            for line in f:
                try:
                    values = line.strip().split(";")
                    ville = self.dic_noeud[int(values[0])]
                    for voisin in values[1:]:
                        v = self.dic_noeud[int(voisin)]
                        ville.aretes.append([v, distance_km(ville, v)])
                except ValueError:
                    continue

    def dijkstra(self, depart, arrivee):
        E = {depart}
        d = {noeud: float('inf') for noeud in self.dic_noeud.values()}
        prec = {noeud: None for noeud in self.dic_noeud.values()}
        d[depart] = 0
        noeuds_visites = 0

        while E:
            u = min(E, key=lambda noeud: d[noeud])
            if u == arrivee:
                print(f"Nombre de nœuds visités par Dijkstra : {noeuds_visites}")
                return d, prec
            E.remove(u)
            noeuds_visites += 1
            for voisin, dist in u.aretes:
                alt = d[u] + dist
                if alt < d[voisin]:
                    d[voisin] = alt
                    prec[voisin] = u
                    E.add(voisin)
        print(f"Nombre de nœuds visités par Dijkstra : {noeuds_visites}")
        return None

    def astar(self, depart, arrivee):
        E = {depart}
        d = {noeud: float('inf') for noeud in self.dic_noeud.values()}
        f = {noeud: float('inf') for noeud in self.dic_noeud.values()}
        prec = {noeud: None for noeud in self.dic_noeud.values()}
        d[depart] = 0
        f[depart] = distance_km(depart, arrivee)
        noeuds_visites = 0

        while E:
            u = min(E, key=lambda noeud: f[noeud])
            noeuds_visites += 1
            if u == arrivee:
                print(f"Nombre de nœuds visités par A* : {noeuds_visites}")
                return d, prec
            E.remove(u)
            for voisin, dist in u.aretes:
                alt = d[u] + dist
                if alt < d[voisin]:
                    d[voisin] = alt
                    f[voisin] = d[voisin] + distance_km(voisin, arrivee)
                    prec[voisin] = u
                    E.add(voisin)
        print(f"Nombre de nœuds visités par A* : {noeuds_visites}")
        return None

    def reconstruire_chemin(self, prec, depart, arrivee):
        chemin = []
        noeud = arrivee
        while noeud is not None:
            chemin.insert(0, noeud)
            noeud = prec[noeud]
        return chemin if chemin and chemin[0] == depart else []
