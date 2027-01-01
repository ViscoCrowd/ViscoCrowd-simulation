"""Verification directe du deblocage des arches figees de #166 par bruit d'Ornstein-Uhlenbeck.

Dans `docs/mesures/faster-is-slower-2026-11-17/sans-regulation-panique-1.json` (`n_agents = 150`,
`largeur_porte = 0,8 m`, `dt = 0,005 s`, `facteur_vitesse = 1,0`, `temps_espacement: null`), le
temoin sec se fige definitivement sur deux graines sur cinq (`20262029` : 42 non sortis ;
`20262030` : 50 non sortis). On relance ces cinq memes populations avec et sans fluctuations
dynamiques (`bruit_marche: {amplitude: 0.15, correlation: 0.5}`).

Usage :
    python docs/mesures/auto-mouillage-et-deblocage-2026-12-18/verifier_arches_bloquees.py
"""

from __future__ import annotations

import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from viscocrowd.io.configuration import lire_configuration
from viscocrowd.observables.bouchage import resumer
from viscocrowd.scenarios.balayage_piscine import _appliquer, temoin
from viscocrowd.scenarios.campagne import contexte, ecrire_json
from viscocrowd.scenarios.piscine import SORTI, ParametresPiscine, simuler_piscine

RACINE = Path(__file__).resolve().parents[3]
DOSSIER = Path(__file__).resolve().parent
GRAINES = [20262027, 20262028, 20262029, 20262030, 20262031]


def _simuler(tache: tuple[str, int, dict]) -> tuple[str, int, dict]:
    cas, graine, params = tache
    r = simuler_piscine(ParametresPiscine(**params, graine=graine))
    non_sortis = int(np.sum(r.etats[-1] != SORTI))
    bouchage = resumer(r.sorties, seuil_bouchon=1.0)
    t100 = float(r.temps_evacuation(1.0)) if non_sortis == 0 else None
    return cas, graine, {"non_sortis": non_sortis, "t100": t100, "bouchage": bouchage}


def main() -> None:
    t0 = time.perf_counter()
    base = lire_configuration(
        RACINE / "docs/mesures/faster-is-slower-2026-11-17/piscine-sans-regulation.yaml"
    )["parametres"]
    sec = temoin(
        _appliquer(
            _appliquer(_appliquer(base, "largeur_porte", 0.8), "n_agents", 150),
            "dt",
            0.005,
        )
    ) | {"facteur_vitesse": 1.0}

    cas_params = {
        "deterministe": sec | {"bruit_marche": None},
        "bruit_0p15": sec | {"bruit_marche": {"amplitude": 0.15, "correlation": 0.5}},
    }
    taches = [(cas, g, p) for cas, p in cas_params.items() for g in GRAINES]
    with Pool(processes=min(len(taches), max(1, (os.cpu_count() or 4) - 2))) as pool:
        bruts = pool.map(_simuler, taches)

    ctx = contexte()
    code = ctx["code"]
    lignes = [
        "Verification sur les graines bloquees de #166 (temoin sec, N=150, b=0,8 m, panique=1,0)\n",
        f"Commit : {code['commit']} (modifications_locales={code['modifications_locales']})\n",
    ]
    bilan: dict[str, list[dict]] = {}
    for cas in cas_params:
        lots = [d | {"graine": g} for c, g, d in bruts if c == cas]
        bilan[cas] = lots
        lignes.append(f"\n== {cas} ==")
        for d in lots:
            t100_txt = f"{d['t100']:.2f} s" if d["t100"] is not None else "BLOQUE"
            lignes.append(
                f"  graine {d['graine']} : non_sortis={d['non_sortis']:>2d}, t100={t100_txt:<10}, "
                f"max_intervalle={d['bouchage']['max']:.2f} s"
            )

    ecrire_json(
        DOSSIER / "arches_bloquees.json",
        {"version": 1, "contexte": ctx, "graines": GRAINES, "resultats": bilan},
    )
    lignes.append(f"\nTemps d'execution : {time.perf_counter() - t0:.1f} s\n")
    texte = "\n".join(lignes)
    print(texte, end="")
    (DOSSIER / "arches_bloquees.txt").write_text(texte, encoding="utf-8")


if __name__ == "__main__":
    main()
