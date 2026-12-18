"""M8, troisieme volet : diagramme fondamental en ecoulement libre sur la plage (#124).

Question posee avant le calcul (feuille de route, tache B2) :
Comment la relation vitesse-densite v(rho) se comporte-t-elle sur la plage ouverte de la
piscine, loin de la porte (ou la foule marche sans etre retenue par le goulot), sur sol sec
contre carrelage mouille jusqu'a la porte (`largeur_mouillee = 20 m`), et comment se situe-t-elle
face a Weidmann (1993) ?

Protocole fige avant la mesure :
  - Salle de Voronoi convexe : `recul = 18.0 m`, soit `x in [30.0, 48.0] m`, `y in [0.0, 20.5] m`
    (a plus d'un metre des points de reintroduction du bord droit du bassin, `x = 28.0 m`).
  - Zone de mesure : `x in [34.0, 42.0] m`, `y in [5.0, 15.5] m` (rectangle de 8 x 10,5 m centre
    sur les deux flux issus des coins du bassin, a 6 m en amont du mur de la porte et a 4 m des
    bords de la salle de Voronoi, hors de toute approximation d'ouverture).
  - Graines : 1 a 10, pas d'echantillonnage 0,1 s (`pas_mesure = 10`), classes de 0,25 pers/m^2.
  - Trois comparaisons appariees sec contre mouille sur toute la plage (`largeur_mouillee = 20 m`) :
      1. `reference` : carrelage mouille de reference (`frottement_marche = 0.20`,
         `a_max_eff = 1.34 m/s^2` contre `3.94 m/s^2` sur le sec) ;
      2. `glissant_a1` : sol tres glissant (`a_max = 1.0 m/s^2`, `frottement_marche = 0.0`) ;
      3. `navigation` : `experiments/variantes/navigation.yaml` avec `largeur_mouillee = 20 m`
         (flux 2D etale au lieu des deux files indiennes du champ eikonal).

Usage :
    python docs/mesures/diagramme-plage-libre-2026-12-18/mesurer.py
"""

from __future__ import annotations

import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from viscocrowd.io.configuration import lire_configuration
from viscocrowd.observables import weidmann
from viscocrowd.observables.densite import Rectangle
from viscocrowd.scenarios.balayage_piscine import _appliquer, temoin
from viscocrowd.scenarios.campagne import arrondir, contexte, ecrire_json
from viscocrowd.scenarios.diagramme_goulot import serie_voronoi
from viscocrowd.scenarios.diagramme_piscine import agreger, salle_porte
from viscocrowd.scenarios.piscine import SORTI, ParametresPiscine, simuler_piscine
from viscocrowd.viz.figures import figure_diagramme_piscine

RACINE = Path(__file__).resolve().parents[3]
DOSSIER = Path(__file__).resolve().parent
GRAINES = list(range(1, 11))
RECUL = 18.0
ZONE = Rectangle(34.0, 42.0, 5.0, 15.5)
PAS_MESURE = 10
PAS_CLASSE = 0.25


def _preparer_configurations() -> dict[str, tuple[dict, dict]]:
    ref = lire_configuration(RACINE / "experiments/piscine.yaml")["parametres"]
    nav = lire_configuration(RACINE / "experiments/variantes/navigation.yaml")["parametres"]

    ref_m20 = _appliquer(ref, "largeur_mouillee", 20.0)
    a1_m20 = _appliquer(
        _appliquer(_appliquer(ref, "largeur_mouillee", 20.0), "adherence_mouille", 1.0),
        "frottement_marche",
        0.0,
    )
    nav_m20 = _appliquer(nav, "largeur_mouillee", 20.0)

    return {
        "reference": (ref_m20, temoin(ref_m20)),
        "glissant_a1": (a1_m20, temoin(a1_m20)),
        "navigation": (nav_m20, temoin(nav_m20)),
    }


def _simuler_une(tache: tuple[str, str, int, dict]) -> tuple[str, str, int, object, float]:
    cas, sol, graine, params = tache
    p = ParametresPiscine(**params, graine=graine)
    salle = salle_porte(p.piscine, RECUL)
    if not salle.contient(ZONE):
        raise ValueError("la zone de mesure n'est pas incluse dans la salle")
    r = simuler_piscine(p)
    restes = int(np.sum(r.etats[-1] != SORTI))
    if restes:
        raise ValueError(f"{cas}, {sol}, graine {graine} : {restes} non sortis")
    serie = serie_voronoi(r.t, r.x, salle, ZONE, debut=0.0, pas_mesure=PAS_MESURE)
    return cas, sol, graine, serie, r.violation_paroi_max()


def main() -> None:
    t0 = time.perf_counter()
    configs = _preparer_configurations()
    taches = []
    for cas, (p_mouille, p_sec) in configs.items():
        for g in GRAINES:
            taches.append((cas, "mouille", g, p_mouille))
            taches.append((cas, "sec", g, p_sec))

    n_proc = min(len(taches), max(1, (os.cpu_count() or 4) - 2))
    with Pool(processes=n_proc) as pool:
        resultats = pool.map(_simuler_une, taches)

    lignes_sortie: list[str] = []
    ctx = contexte()
    violation_max = max(v for *_, v in resultats)
    code = ctx["code"]
    entete = (
        f"M8 — Ecoulement libre sur la plage : zone [{ZONE.x_min:g}, {ZONE.x_max:g}] x "
        f"[{ZONE.y_min:g}, {ZONE.y_max:g}] m, recul {RECUL:g} m\n"
        f"Commit : {code['commit']} (modifications_locales={code['modifications_locales']})\n"
        f"Violation paroi max sur 60 evacuations : {violation_max:.3e} m\n"
    )
    print(entete, end="")
    lignes_sortie.append(entete)

    bilan_global = {
        "version": 1,
        "contexte": ctx,
        "graines": GRAINES,
        "recul": RECUL,
        "zone": [ZONE.x_min, ZONE.x_max, ZONE.y_min, ZONE.y_max],
        "pas_mesure": PAS_MESURE,
        "pas_classe": PAS_CLASSE,
        "violation_paroi_max": violation_max,
        "cas": {},
    }

    titres_figures = {
        "reference": (
            "Écoulement libre sur la plage (zone 34-42 x 5-15,5 m), 10 graines\n"
            "référence (mouillé sur 20 m, $a_{max,eff} = 1,34$ m/s² contre sec $3,94$ m/s²)",
            "diagramme_plage_libre_reference",
        ),
        "glissant_a1": (
            "Écoulement libre sur la plage (zone 34-42 x 5-15,5 m), 10 graines\n"
            "sol très glissant ($a_{max} = 1,0$ m/s² sur 20 m, RCOF = 0)",
            "diagramme_plage_libre_a1",
        ),
        "navigation": (
            "Écoulement libre sur la plage (zone 34-42 x 5-15,5 m), 10 graines\n"
            "navigation locale de Moussaïd et al. (mouillé sur 20 m)",
            "diagramme_plage_libre_navigation",
        ),
    }

    for cas in configs:
        series = {(sol, g): serie for c, sol, g, serie, _ in resultats if c == cas}
        classes = agreger(series, PAS_CLASSE)
        sec, mouille = classes["sec"], classes["mouille"]
        bloc = [
            f"\n== Cas : {cas} (points sec={int(np.sum(sec.effectifs))}, "
            f"mouille={int(np.sum(mouille.effectifs))}) ==",
            f"{'rho':>6} {'pts sec':>8} {'v sec':>15} {'pts mouille':>12} "
            f"{'v mouille':>15} {'v Weidmann':>11} {'1.5*Weid':>10}",
        ]
        for k in np.flatnonzero(sec.effectifs + mouille.effectifs):
            rho = 0.5 * (sec.bornes[k] + sec.bornes[k + 1])
            vw = float(weidmann.vitesse(rho))
            bloc.append(
                f"{rho:>6.2f} {sec.effectifs[k]:>8d} "
                f"{sec.vitesse[k]:>7.3f} ± {sec.ecart_vitesse[k]:<5.3f} "
                f"{mouille.effectifs[k]:>12d} "
                f"{mouille.vitesse[k]:>7.3f} ± {mouille.ecart_vitesse[k]:<5.3f} "
                f"{vw:>11.3f} {1.5 * vw:>10.3f}"
            )
        texte_bloc = "\n".join(bloc) + "\n"
        print(texte_bloc, end="")
        lignes_sortie.append(texte_bloc)

        titre_fig, nom_fig = titres_figures[cas]
        figure_diagramme_piscine(classes, titre_fig, DOSSIER, nom=nom_fig)

        bilan_global["cas"][cas] = {
            "points": {
                "sec": int(np.sum(sec.effectifs)),
                "mouille": int(np.sum(mouille.effectifs)),
            },
            "classes": {
                sol: {nom: arrondir(valeurs, 4) for nom, valeurs in vars(c).items()}
                for sol, c in classes.items()
            },
        }

    ecrire_json(DOSSIER / "bilan.json", bilan_global)
    duree = time.perf_counter() - t0
    fin = f"\nTemps d'execution : {duree:.1f} s\n"
    print(fin, end="")
    lignes_sortie.append(fin)
    (DOSSIER / "sortie.txt").write_text("".join(lignes_sortie), encoding="utf-8")


if __name__ == "__main__":
    main()
