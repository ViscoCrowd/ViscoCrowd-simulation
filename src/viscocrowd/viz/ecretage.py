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

from viscocrowd.observables.ecretage import (
    REGIMES_ECRETAGE,
    BilanEcretage,
    _extraire_piscine,
    analyser_ecretage,
)

COULEURS_REGIMES = {
    "relance": (0.88, 0.22, 0.27),  # rouge : relance longitudinalement ecretee
    "freinage": (0.20, 0.56, 0.92),  # bleu  : freinage longitudinal ecrete
    "virage": (0.96, 0.72, 0.18),  # ambre : virage lateral ecrete
}

COULEURS_REGIMES_RAPPORT = {
    "relance": (0.80, 0.15, 0.19),
    "freinage": (0.11, 0.43, 0.77),
    "virage": (0.86, 0.55, 0.05),
}

STYLES_ECRETAGE = ("ui", "rapport")


def _couche_rgba(
    bilan: BilanEcretage, palette: dict[str, tuple[float, float, float]], alpha_base: float
) -> tuple[np.ndarray, int, int]:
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
            rgba[masque, :3] = palette[nom]
            rgba[masque, 3] = alpha_base + (0.95 - alpha_base) * echelle.T[masque]
    return rgba, nx, ny


def _figure_ecretage_rapport(donnees, bilan: BilanEcretage, pas: float) -> object:
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch, Rectangle

    _, _, _, _, params = _extraire_piscine(donnees)
    piscine = params.piscine
    longueur = piscine.longueur_emprise
    largeur = piscine.largeur_emprise
    (x_porte, y_bas), (_, y_haut) = piscine.porte

    fig, ax = plt.subplots(figsize=(9.6, 5.2), facecolor="white")
    ax.set_facecolor("white")

    # Murs d'enceinte ouverts au droit de la porte
    ax.plot(
        [x_porte, longueur, 0.0, 0.0, longueur, x_porte],
        [y_haut, largeur, largeur, 0.0, 0.0, y_bas],
        color="#343a40",
        lw=1.8,
        zorder=4,
    )
    ax.plot([x_porte, x_porte], [y_bas, y_haut], color="#2b8a3e", lw=4.0, zorder=5)

    b = piscine.bassin
    ax.add_patch(
        Rectangle(
            (b.x_min, b.y_min),
            b.x_max - b.x_min,
            b.y_max - b.y_min,
            facecolor="#a5d8ff",
            edgecolor="#1971c2",
            alpha=0.55,
            lw=1.1,
            zorder=1,
        )
    )
    for obs in piscine.obstacles:
        ax.add_patch(
            Rectangle(
                (obs.x_min, obs.y_min),
                obs.x_max - obs.x_min,
                obs.y_max - obs.y_min,
                facecolor="#e9ecef",
                edgecolor="#868e96",
                lw=0.9,
                zorder=2,
            )
        )

    lm = piscine.largeur_mouillee
    x0_m = max(0.0, b.x_min - lm)
    y0_m = max(0.0, b.y_min - lm)
    x1_m = min(longueur, b.x_max + lm)
    y1_m = min(largeur, b.y_max + lm)
    toute_mouillee = (
        x0_m <= 1e-9 and y0_m <= 1e-9 and x1_m >= longueur - 1e-9 and y1_m >= largeur - 1e-9
    )
    if not toute_mouillee:
        ax.add_patch(
            Rectangle(
                (x0_m, y0_m),
                x1_m - x0_m,
                y1_m - y0_m,
                fill=False,
                edgecolor="#1971c2",
                linestyle="--",
                lw=1.3,
                zorder=2,
            )
        )

    rgba, nx, ny = _couche_rgba(bilan, COULEURS_REGIMES_RAPPORT, alpha_base=0.34)
    ax.imshow(
        rgba,
        origin="lower",
        extent=(0.0, nx * pas, 0.0, ny * pas),
        zorder=3,
        interpolation="nearest",
    )

    poignees = [
        Patch(facecolor="#a5d8ff", edgecolor="#1971c2", alpha=0.6, label="Bassin"),
        Line2D([0], [0], color="#2b8a3e", lw=3.5, label=f"Porte ({y_haut - y_bas:.2g} m)"),
    ]
    if not toute_mouillee:
        poignees.append(
            Line2D(
                [0],
                [0],
                color="#1971c2",
                ls="--",
                lw=1.3,
                label=f"Limite mouillée ({lm:g} m)",
            )
        )
    for nom in REGIMES_ECRETAGE:
        poignees.append(
            Patch(
                facecolor=COULEURS_REGIMES_RAPPORT[nom],
                label=f"{nom} : {bilan.duree_ecretee[nom]:.1f} pers·s "
                f"({bilan.impulsion_perdue[nom]:.1f} pers·m/s)",
            )
        )

    sol_txt = "plage mouillée" if toute_mouillee else f"bande mouillée {lm:g} m"
    ax.set_aspect("equal")
    ax.set_xlim(-0.8, longueur + piscine.profondeur_porte + 0.6)
    ax.set_ylim(-0.8, largeur + 0.8)
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title(
        f"Accélérations écrêtées ({params.n_agents} agents, {sol_txt}, pas {pas:g} m) — "
        f"total {bilan.duree_ecretee_totale:.1f} pers·s "
        f"({100.0 * bilan.fraction_ecretee:.1f} % de la marche sur plage)",
        fontsize=9.5,
    )
    ax.legend(
        handles=poignees,
        loc="upper right",
        framealpha=0.94,
        facecolor="white",
        edgecolor="0.75",
        fontsize=8,
    )
    fig.tight_layout()
    return fig


def figure_ecretage(
    donnees, pas: float = 0.25, *, style: str = "ui"
) -> tuple[object, BilanEcretage]:
    """Figure matplotlib de la carte des accelerations ecretees par regime."""
    if style not in STYLES_ECRETAGE:
        raise ValueError(f"style inconnu {style!r}, attendu parmi {STYLES_ECRETAGE}")

    bilan = analyser_ecretage(donnees, pas=pas)
    if style == "rapport":
        return _figure_ecretage_rapport(donnees, bilan, pas), bilan

    from matplotlib.patches import Patch

    from viscocrowd.ui.relecture_piscine import LecteurPiscine

    lecteur = LecteurPiscine(donnees, interactif=False)
    figure, ax = lecteur.figure, lecteur.ax
    for disque in lecteur.disques:
        disque.set_visible(False)
    for texte in (lecteur.temps, lecteur.compteur, lecteur.effectifs):
        texte.set_text("")
    for legende in list(figure.legends):
        legende.remove()
    lecteur.sous_titre.set_text("ÉVACUATION PISCINE  /  ACCÉLÉRATIONS ÉCRÊTÉES")

    rgba, nx, ny = _couche_rgba(bilan, COULEURS_REGIMES, alpha_base=0.28)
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
    commande.add_argument(
        "--style",
        choices=STYLES_ECRETAGE,
        default="ui",
        help="habillage graphique : 'ui' (relecture) ou 'rapport' (fond blanc scientifique)",
    )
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
        figure, bilan = figure_ecretage(
            lire_trajectoire(args.archive), pas=args.pas, style=args.style
        )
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
