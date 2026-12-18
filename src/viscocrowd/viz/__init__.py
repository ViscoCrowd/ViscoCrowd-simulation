"""Production des figures et des animations.

`COMMANDES` : modules de ce paquet qui ajoutent une commande a la CLI (`ajouter_commande`),
un par ligne, dans l'ordre alphabetique. Une nouvelle commande de visualisation ajoute
sa ligne ici, a sa place : deux PR ne touchent plus la meme ligne de `cli.py`, et un
test verifie que la liste correspond aux modules du paquet.

Ce fichier n'importe aucun module du paquet : `figures` impose le rendu hors ecran
(`matplotlib.use("Agg")`) des son import, et la CLI lit `COMMANDES` pour TOUTE commande.
L'importer ici fermait la fenetre de `rejouer`, `lancer` et `menu` (« affichage local
requis ») sur tous les postes, depuis #196.
"""

COMMANDES = (
    "attente",
    "bouchage",
    "diagramme_anime",
    "duel",
    "ecretage",
    "panique",
    "pose_longue",
    "pression",
    "trainee",
    "variantes",
)

__all__ = ["COMMANDES"]
