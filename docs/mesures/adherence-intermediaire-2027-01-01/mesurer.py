"""Adherences de 2 a 3,3 m/s^2 devant la porte saturee : le freinage a-t-il un seuil ?

Question (relecture de #244) : le rapport annonce que la regulation sature des que
Pi_frein = U / (2 T a_max) depasse 1, soit a_max < U / (2 T) = 2,87 m/s^2, mais aucun calcul
n'existait entre 2 et 3,3 m/s^2. Le protocole et les previsions du README sont fixes avant le
calcul.

Chaque evacuation donne les instants de sortie, le debit et la duree ecretee par regime dans la
zone de la porte (1,8 x 2,0 m, `observables.ecretage`).

    OPENBLAS_NUM_THREADS=1 python docs/mesures/adherence-intermediaire-2027-01-01/mesurer.py
"""

from __future__ import annotations

import os
import time
from multiprocessing import Pool
from pathlib import Path

from viscocrowd.io.configuration import lire_configuration
from viscocrowd.observables.ecretage import REGIMES_ECRETAGE, analyser_ecretage
from viscocrowd.scenarios.balayage_piscine import appliquer_fixes, temoin
from viscocrowd.scenarios.campagne import contexte, ecrire_json
from viscocrowd.scenarios.diagramme_piscine import zone_porte
from viscocrowd.scenarios.goulot import debit_seyfried
from viscocrowd.scenarios.piscine import ParametresPiscine, simuler_piscine

RACINE = Path(__file__).resolve().parents[3]
DOSSIER = Path(__file__).resolve().parent
FIXES = {"largeur_porte": 0.8, "largeur_mouillee": 20.0, "frottement_marche": 0.0}
ADHERENCES = (1.0, 2.0, 2.25, 2.5, 2.75, 3.0, 3.3)
GRAINES = tuple(range(1, 21))  # 1 a 10 : mesure ; 11 a 20 : confirmation
CONTROLE_DT = (2.5, 3.0)  # relances a Dt/2 sur les graines 1 a 10
MESURES = ("t50", "t100", "debit", "presence", *REGIMES_ECRETAGE)


def _evaluer(tache: tuple[str, float, int, dict]) -> tuple[str, float, int, list[float]]:
    sol, dt, graine, parametres = tache
    p = ParametresPiscine(**(parametres | {"dt": dt}), graine=graine)
    r = simuler_piscine(p)
    r.projection.verifier_convergence()
    bilan = analyser_ecretage(r, zone=zone_porte(p.piscine), pas=0.25)
    valeurs = [
        r.temps_evacuation(0.5),
        r.temps_evacuation(1.0),
        debit_seyfried(r.sorties, p.piscine.largeur_porte),
        bilan.duree_plage,
        *(bilan.duree_ecretee[regime] for regime in REGIMES_ECRETAGE),
    ]
    return sol, dt, graine, [round(float(v), 6) for v in valeurs]


def main() -> None:
    debut = time.perf_counter()
    reference = lire_configuration(RACINE / "experiments/piscine.yaml")["parametres"]
    base = appliquer_fixes(reference, FIXES)
    sols = {"sec": temoin(base)} | {
        str(a): appliquer_fixes(base, {"adherence_mouille": a}) for a in ADHERENCES
    }
    dt = reference["dt"]
    taches = [(sol, dt, g, p) for sol, p in sols.items() for g in GRAINES]
    taches += [
        (sol, dt / 2, g, sols[sol]) for sol in ("sec", *map(str, CONTROLE_DT)) for g in GRAINES[:10]
    ]
    avant = contexte()
    with Pool(processes=max(1, (os.cpu_count() or 4) - 4)) as bassin:
        bruts = bassin.map(_evaluer, taches, chunksize=1)

    points: dict[str, dict[str, list]] = {}
    for sol, pas, _, valeurs in bruts:
        points.setdefault(str(pas), {}).setdefault(sol, []).append(valeurs)
    ecrire_json(
        DOSSIER / "bilan.json",
        {
            "version": 1,
            "contexte": avant,
            "fixes": FIXES,
            "graines": list(GRAINES),
            "mesures": list(MESURES),
            "unites": ["s", "s", "pers/(m.s)", "pers.s", "pers.s", "pers.s", "pers.s"],
            "points": points,
        },
    )
    print(f"{len(taches)} evacuations en {time.perf_counter() - debut:.0f} s")


if __name__ == "__main__":
    main()
