"""Trace la comparaison spatiale avant/apres navigation locale (graine 1, t = 20, 28, 36 s).

Produit une planche scientifique 2 x 3 conforme aux normes graphiques du rapport
(`docs/cahier-des-charges.md`, § 6 : axes nommes avec unites en metres, graduations
explicites, disques a l'echelle exacte `r = 0,2 m` et legende complete).

Usage :
    python docs/mesures/navigation-2026-11-17/tracer_avant_apres.py experiments/piscine.yaml \
        --sortie report/figures/fig10_navigation_avant_apres.png
"""

from __future__ import annotations

import argparse
from multiprocessing import Pool
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PatchCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch, Rectangle

from viscocrowd.io.configuration import lire_configuration
from viscocrowd.scenarios.piscine import (
    EAU,
    FRANCHISSEMENT,
    PLAGE,
    ParametresPiscine,
    simuler_piscine,
)

INSTANTS = (20.0, 28.0, 36.0)
COULEURS_ETATS = {
    EAU: ("#1c7ed6", "Nageur (eau)"),
    FRANCHISSEMENT: ("#f59f00", "Franchissement (rebord/échelle)"),
    PLAGE: ("#c92a2a", "Baigneur sur la plage"),
}


def _simuler_cas(tache: tuple[str, dict, int]) -> tuple[str, object]:
    nom, params, graine = tache
    return nom, simuler_piscine(ParametresPiscine(**params, graine=graine))


def tracer_planche(source_yaml: Path, sorties: list[Path], graine: int = 1) -> None:
    base = lire_configuration(source_yaml)["parametres"] | {"duree": 40.0}
    taches = [
        ("reference", base, graine),
        ("navigation", base | {"navigation": {}}, graine),
    ]
    with Pool(processes=2) as pool:
        resultats = dict(pool.map(_simuler_cas, taches))

    piscine = resultats["reference"].parametres.piscine
    rayon = resultats["reference"].parametres.rayon
    longueur = piscine.longueur_emprise
    largeur = piscine.largeur_emprise
    (x_porte, y_bas), (_, y_haut) = piscine.porte
    b = piscine.bassin
    lm = piscine.largeur_mouillee

    fig, axes = plt.subplots(
        2,
        len(INSTANTS),
        figsize=(12.2, 5.6),
        sharex=True,
        sharey=True,
        facecolor="white",
    )

    lignes = (
        ("reference", "Référence\n(guidage seul)"),
        ("navigation", "Navigation locale\n(Moussaïd et al.)"),
    )
    for idx_ligne, (cle, etiquette_ligne) in enumerate(lignes):
        r = resultats[cle]
        for idx_col, instant in enumerate(INSTANTS):
            ax = axes[idx_ligne, idx_col]
            ax.set_facecolor("white")

            # Murs de l'enceinte ouverts a la porte
            ax.plot(
                [x_porte, longueur, 0.0, 0.0, longueur, x_porte],
                [y_haut, largeur, largeur, 0.0, 0.0, y_bas],
                color="#343a40",
                lw=1.4,
                zorder=4,
            )
            ax.plot([x_porte, x_porte], [y_bas, y_haut], color="#2b8a3e", lw=3.2, zorder=5)

            # Bassin et bande mouillee
            ax.add_patch(
                Rectangle(
                    (b.x_min, b.y_min),
                    b.x_max - b.x_min,
                    b.y_max - b.y_min,
                    facecolor="#d0ebff",
                    edgecolor="#1971c2",
                    lw=0.9,
                    zorder=1,
                )
            )
            ax.add_patch(
                Rectangle(
                    (max(0.0, b.x_min - lm), max(0.0, b.y_min - lm)),
                    min(longueur, b.x_max + lm) - max(0.0, b.x_min - lm),
                    min(largeur, b.y_max + lm) - max(0.0, b.y_min - lm),
                    fill=False,
                    edgecolor="#1971c2",
                    linestyle="--",
                    lw=1.0,
                    zorder=2,
                )
            )

            k = int(np.argmin(np.abs(r.t - instant)))
            xk = r.x[k]
            ek = r.etats[k]
            for code_etat, (couleur, _) in COULEURS_ETATS.items():
                pts = xk[ek == code_etat]
                if pts.size:
                    cercles = [Circle((float(px), float(py)), rayon) for px, py in pts]
                    collection = PatchCollection(
                        cercles,
                        facecolor=couleur,
                        edgecolor="#212529",
                        linewidth=0.35,
                        alpha=0.92,
                        zorder=6,
                    )
                    ax.add_collection(collection)

            n_sortis = int(np.sum(r.sorties <= r.t[k]))
            ax.text(
                1.0,
                largeur - 1.7,
                f"sortis : {n_sortis}/{r.parametres.n_agents}",
                fontsize=7.8,
                color="#343a40",
                bbox={"facecolor": "white", "edgecolor": "0.82", "alpha": 0.88, "pad": 1.8},
                zorder=7,
            )

            ax.set_aspect("equal")
            ax.set_xlim(-0.8, longueur + piscine.profondeur_porte + 0.6)
            ax.set_ylim(-0.8, largeur + 0.8)
            ax.set_xticks([0, 10, 20, 30, 40, 48])
            ax.set_yticks([0, 5, 10, 15, 20])
            ax.tick_params(labelsize=8)

            if idx_ligne == 0:
                ax.set_title(f"$t = {instant:.0f}$ s", fontsize=10)
            if idx_ligne == 1:
                ax.set_xlabel("x (m)", fontsize=9)
            if idx_col == 0:
                ax.set_ylabel(f"{etiquette_ligne}\ny (m)", fontsize=8.8)

    poignees = [
        Patch(facecolor="#d0ebff", edgecolor="#1971c2", label="Bassin"),
        Line2D([0], [0], color="#1971c2", ls="--", lw=1.1, label=f"Limite mouillée ({lm:g} m)"),
        Line2D([0], [0], color="#2b8a3e", lw=3.0, label=f"Porte ({y_haut - y_bas:g} m)"),
    ] + [
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor=couleur,
            markeredgecolor="#212529",
            markersize=6.5,
            label=libelle,
        )
        for couleur, libelle in COULEURS_ETATS.values()
    ]

    fig.suptitle(
        f"Évacuation de la piscine (graine {graine}, 100 baigneurs) : "
        "disparition de l'artefact de file indienne avec la navigation locale",
        fontsize=10.5,
        y=0.98,
    )
    fig.legend(
        handles=poignees,
        loc="lower center",
        ncol=6,
        framealpha=0.95,
        facecolor="white",
        edgecolor="0.8",
        fontsize=8.2,
        bbox_to_anchor=(0.5, 0.005),
    )
    fig.tight_layout(rect=(0.0, 0.065, 1.0, 0.95))

    for destination in sorties:
        destination.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(destination, dpi=200)
    plt.close(fig)


def main() -> None:
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument("configuration", type=Path, help="chemin vers experiments/piscine.yaml")
    analyseur.add_argument(
        "--sortie",
        type=Path,
        action="append",
        required=True,
        help="PNG de sortie (repetable)",
    )
    analyseur.add_argument("--graine", type=int, default=1)
    args = analyseur.parse_args()
    tracer_planche(args.configuration, args.sortie, graine=args.graine)


if __name__ == "__main__":
    main()
