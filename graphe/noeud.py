class Noeud:
    def __init__(self, num, nom, pos):
        self.numero = num
        self.chef_lieu = nom
        self.position = pos
        self.aretes = []

    def __repr__(self):
        return f"Noeud({self.numero}, {self.chef_lieu})"
