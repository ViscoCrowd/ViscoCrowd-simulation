"""Validation de `frottement_marche` (#201) : E0 contre Seyfried, et piscine mouille - sec.

1. E0 (`goulot.yaml`, T = 0,35 s), sans et avec frottement 0,20 : N = 20, 40, 60, largeurs 0,8
   a 1,2 m, graines 1 a 10. Critere des criteres d'acceptation (§ 4) : ecart moyen absolu de
   J_s a Seyfried <= 10 % sur N = 40 et N = 20.
2. Piscine (`piscine.yaml`, reference), frottement 0,20 et 0,25, mouille contre temoin sec,
   graines 1 a 10, au pas de temps du YAML et a dt/2 (critere 2 du § 3).

Usage, depuis la racine du depot (lance le 30 novembre depuis le commit 2ee0133, alors hors
du depot ; seule cette notice a change) :

    python docs/mesures/frottement-marche-2026-11-30/mesurer.py experiments/goulot.yaml
        experiments/piscine.yaml docs/mesures/frottement-marche-2026-11-30/bilan.json

Les deux YAML doivent etre ceux d'avant cette PR (sans `frottement_marche`) : le script
fixe lui-meme le frottement, et `None` dans E0 designe le modele sans frottement.
"""

import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from viscocrowd.io.configuration import lire_configuration
from viscocrowd.scenarios.balayage_piscine import mesurer, temoin
from viscocrowd.scenarios.campagne import contexte
from viscocrowd.scenarios.goulot import parametres_goulot, reference_seyfried, simuler_goulot
from viscocrowd.scenarios.piscine import ParametresPiscine

GOULOT = lire_configuration(Path(sys.argv[1]))
PISCINE = lire_configuration(Path(sys.argv[2]))["parametres"]
GRAINES = range(1, 11)


def e0(t):
    frot, n, b, g = t
    p = parametres_goulot(
        GOULOT | {"graine": g}, n_agents=n, largeur_goulot=b, frottement_marche=frot
    )
    r = simuler_goulot(p)
    return {
        "banc": "E0",
        "frottement": frot,
        "n": n,
        "b": b,
        "graine": g,
        "statut": r.statut,
        "debit": r.debit_specifique if r.statut == "ecoulement" else None,
    }


def piscine(t):
    frot, dt_facteur, sol, g = t
    p = PISCINE | {"frottement_marche": frot, "dt": PISCINE["dt"] * dt_facteur}
    if sol == "sec":
        p = temoin(p)
    m = mesurer(ParametresPiscine(**p, graine=g))
    return {
        "banc": "piscine",
        "frottement": frot,
        "dt_facteur": dt_facteur,
        "sol": sol,
        "graine": g,
        **m,
    }


def lancer(t):
    return e0(t[1:]) if t[0] == "E0" else piscine(t[1:])


def p_signe(e):
    e = e[np.abs(e) >= 1e-9]
    n, k = e.size, int(np.sum(e > 0))
    if n == 0:
        return 1.0
    q = min(k, n - k)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(q + 1)) / 2**n)


if __name__ == "__main__":
    debut = time.perf_counter()
    taches = [
        ("P", f, d, s, g)
        for d in (0.5, 1.0)
        for f in (0.2, 0.25)
        for s in ("mouille", "sec")
        for g in GRAINES
    ]
    taches += [
        ("E0", f, n, b, g)
        for f in (None, 0.2)
        for n in (60, 40, 20)
        for b in (0.8, 0.9, 1.0, 1.1, 1.2)
        for g in GRAINES
    ]
    with Pool(6) as pool:
        res = pool.map(lancer, taches, chunksize=1)
    Path(sys.argv[3]).write_text(
        json.dumps({"contexte": contexte(), "resultats": res}, indent=1), encoding="utf-8"
    )
    print("E0 : ecart moyen absolu de J_s a Seyfried (moyenne sur les ecoulements)")
    for f in (None, 0.2):
        for n in (60, 40, 20):
            ecarts, bouch = [], 0
            for b in (0.8, 0.9, 1.0, 1.1, 1.2):
                lot = [
                    r
                    for r in res
                    if r["banc"] == "E0" and (r["frottement"], r["n"], r["b"]) == (f, n, b)
                ]
                ok = [r["debit"] for r in lot if r["debit"] is not None]
                bouch += len(lot) - len(ok)
                ecarts.append(np.mean(ok) / reference_seyfried(n, b) - 1)
            print(
                f"  frottement {f}, N={n}: {np.mean(np.abs(ecarts)):.1%} "
                f"({', '.join(f'{e:+.0%}' for e in ecarts)}), non-ecoulements {bouch}/50"
            )
    print("Piscine : mouille - temoin sec")
    for f in (0.2, 0.25):
        for d in (1.0, 0.5):
            lot = {
                (r["sol"], r["graine"]): r
                for r in res
                if r["banc"] == "piscine" and r["frottement"] == f and r["dt_facteur"] == d
            }
            for k in ("t50", "t90", "t100", "debit"):
                e = np.array([lot[("mouille", g)][k] - lot[("sec", g)][k] for g in GRAINES])
                print(
                    f"  RCOF {f}, dt x{d}, {k}: {e.mean():+.3f} ± {e.std(ddof=1):.3f} "
                    f"({int(np.sum(e > 0))}/10 > 0, p_signe {p_signe(e):.3f})"
                    f"  [mouille {np.mean([lot[('mouille', g)][k] for g in GRAINES]):.2f}]"
                )
    print(f"duree {(time.perf_counter() - debut) / 60:.0f} min")
