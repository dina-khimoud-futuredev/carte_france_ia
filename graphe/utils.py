import numpy as np

def distance_km(ville1, ville2):
    dx = ville1.position[0] - ville2.position[0]
    dy = ville1.position[1] - ville2.position[1]
    return 1.9 * np.sqrt(dx**2 + dy**2)



def demander_depart_arrivee(graphe):
    print("Liste des départements disponibles :", list(graphe.dic_noeud.keys()))

    while True:
        try:
            dep = int(input("Numéro du département de départ : "))
            arr = int(input("Numéro du département d'arrivée : "))

            if dep not in graphe.dic_noeud:
                print(" Le département de départ n'existe pas.")
                continue

            if arr not in graphe.dic_noeud:
                print(" Le département d'arrivée n'existe pas.")
                continue

            return graphe.dic_noeud[dep], graphe.dic_noeud[arr]

        except ValueError:
            print(" Merci d’entrer un numéro valide.")




def chercher_ville_par_nom(graphe, nom):
    for n in graphe.dic_noeud.values():
        if n.chef_lieu.lower() == nom.lower():
            return n
    return None
