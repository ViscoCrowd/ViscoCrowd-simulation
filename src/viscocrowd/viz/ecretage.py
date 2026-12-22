"""Carte des accelerations ecretees : ou et pourquoi l'adherence du sol limite la foule.

Cette vue superpose au plan de la piscine les zones ou les agents de la plage ont demande
une acceleration `|a_voulue| > a_max` que le sol n'a pas pu fournir (`observables.ecretage`).
Trois couleurs distinguent le mecanisme dominant dans chaque case :
  - rouge  : RELANCE (repartir de l'arret ou reaccelerer dans la file) ;
  - bleu   : FREINAGE (ralentir derriere un meneur plus lent) ;
  - ambre  : VIRAGE (contourner un coin du bassin ou converger vers la porte).

L'intensite (opacite) croit avec la duree cumulee d'ecretage dans la case (en pers·s), et
le cartouche affiche la repartition exacte entre relance, freinage et virage.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from viscocrowd.observables.ecretage import REGIMES_ECRETAGE, BilanEcretage, analyser_ecretage

COULEURS_REGIMES = {
    "relance": (0.88, 0.22, 0.27),  # rouge : relance longitudinalement ecretee
    "freinage": (0.20, 0.56, 0.92),  # bleu  : freinage longitudinal ecrete
    "virage": (0.96, 0.72, 0.18),  # ambre : virage lateral ecrete
}


def figure_ecretage(donnees, pas: float = 0.25) -> tuple[object, BilanEcretage]:
    """Figure matplotlib de la carte des accelerations ecretees par regime."""
    from matplotlib.patches import Patch

    from viscocrowd.ui.relecture_piscine import LecteurPiscine

    bilan = analyser_ecretage(donnees, pas=pas)
    lecteur = LecteurPiscine(donnees, interactif=False)
    figure, ax = lecteur.figure, lecteur.ax
    for disque in lecteur.disques:
        disque.set_visible(False)
    for texte in (lecteur.temps, lecteur.compteur, lecteur.effectifs):
        texte.set_text("")
    for legende in list(figure.legends):
        legende.remove()
    lecteur.sous_titre.set_text("ÉVACUATION PISCINE  /  ACCÉLÉRATIONS ÉCRÊTÉES")

    empilees = np.stack([bilan.cartes[nom] for nom in REGIMES_ECRETAGE], axis=-1)
    total_case = np.sum(empilees, axis=-1)
    nx, ny = total_case.shape
    rgba = np.zeros((ny, nx, 4), dtype=float)
    actives = total_case > 0.0
    if np.any(actives):
        dominant = np.argmax(empilees, axis=-1)
        echelle = np.log1p(total_case / max(float(np.percentile(total_case[actives], 50)), 1e-3))
        echelle /= max(float(np.max(echelle)), 1e-9)
        for code, nom in enumerate(REGIMES_ECRETAGE):
            masque = (actives & (dominant == code)).T
            rgba[masque, :3] = COULEURS_REGIMES[nom]
            rgba[masque, 3] = 0.28 + 0.64 * echelle.T[masque]

    ax.imshow(
        rgba,
        origin="lower",
        extent=(0.0, nx * pas, 0.0, ny * pas),
        zorder=3,
        interpolation="nearest",
    )
    ax.grid(False)

    poignees = [
        Patch(
            facecolor=COULEURS_REGIMES[nom],
            label=f"{nom} : {bilan.duree_ecretee[nom]:.1f} pers·s "
            f"({bilan.impulsion_perdue[nom]:.1f} pers·m/s)",
        )
        for nom in REGIMES_ECRETAGE
    ]
    ax.legend(
        handles=poignees,
        loc="upper right",
        framealpha=0.88,
        facecolor="#131c24",
        edgecolor="#2d3e4f",
        labelcolor="#e6edf3",
        fontsize=8.5,
    )
    lecteur.compteur.set_text(
        f"écrêté : {bilan.duree_ecretee_totale:.1f} pers·s "
        f"({100.0 * bilan.fraction_ecretee:.1f} % de la marche sur plage)"
    )
    return figure, bilan


def ajouter_commande(sous) -> None:
    commande = sous.add_parser(
        "ecretage",
        help="carte des accelerations ecretees par l'adherence (relance, freinage, virage)",
    )
    commande.add_argument(
        "archive", type=Path, help="archive NPZ complete d'une simulation piscine"
    )
    commande.add_argument("--image", type=Path, required=True, help="PNG a creer")
    commande.add_argument("--pas", type=float, default=0.25, help="cote d'une case, en m")
    commande.set_defaults(fonction=commande_ecretage)


def commande_ecretage(args) -> int:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from viscocrowd.io.trajectoires import lire_trajectoire

    figure = None
    try:
        if args.image.exists() or args.image.suffix.lower() != ".png":
            raise ValueError(f"choisir un nouveau fichier .png : {args.image}")
        figure, bilan = figure_ecretage(lire_trajectoire(args.archive), pas=args.pas)
        args.image.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(args.image, dpi=160)
        print(
            f"Écrêtage total : {bilan.duree_ecretee_totale:.2f} pers·s "
            f"({100.0 * bilan.fraction_ecretee:.2f} % de la plage) — "
            f"relance {bilan.duree_ecretee['relance']:.2f}, "
            f"freinage {bilan.duree_ecretee['freinage']:.2f}, "
            f"virage {bilan.duree_ecretee['virage']:.2f} pers·s"
        )
        print(f"Image : {args.image}")
        return 0
    except (OSError, ValueError) as erreur:
        print(f"Carte d'ecretage refusee : {erreur}", file=sys.stderr)
        return 1
    finally:
        if figure is not None:
            plt.close(figure)
