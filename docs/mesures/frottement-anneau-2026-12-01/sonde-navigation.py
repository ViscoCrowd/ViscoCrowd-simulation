"""Sonde hors protocole : le frottement de marche change-t-il l'anneau avec la navigation ?

Lancee le 1er decembre 2026 au commit ab68f33, hors du depot et sans contexte enregistre
(voir README.md). Meme code que celui qui a tourne, mis en forme par Ruff.

Usage, depuis la racine du depot :
    python docs/mesures/frottement-anneau-2026-12-01/sonde-navigation.py
"""

import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from viscocrowd.io.configuration import lire_configuration
from viscocrowd.model.milieu import Milieu, ParametresMilieu, avec_frottement_marche
from viscocrowd.scenarios.anneau import parametres_anneau, simuler_anneau

C = lire_configuration(Path("experiments/anneau.yaml"))
SEC = ParametresMilieu(**C["parametres"]["sec"])
REDUIT = avec_frottement_marche({Milieu.SEC: SEC}, 0.20)[Milieu.SEC]


def cas(t):
    n, tau, g = t
    out = []
    for sec in (SEC, REDUIT):
        p = parametres_anneau(
            C,
            n_agents=n,
            graine=g,
            temps_espacement=None,
            navigation={"temps_anticipation": tau},
            duree=40.0,
            debut_mesure=20.0,
            sec=sec,
        )
        out.append(simuler_anneau(p))
    return (
        n,
        tau,
        g,
        out[0].vitesse_moyenne,
        out[1].vitesse_moyenne,
        bool(np.array_equal(out[0].vitesse, out[1].vitesse)),
    )


if __name__ == "__main__":
    t0 = time.perf_counter()
    taches = [(n, tau, g) for n in (226, 113, 19) for tau in (0.5, 0.2) for g in (1, 2)]
    with Pool() as pool:
        res = pool.map(cas, taches, chunksize=1)
    for n, tau, g, a, b, ident in sorted(res):
        print(
            f"N={n:>3} tau={tau} graine={g} v sans={a:.6f} v avec={b:.6f} "
            f"dv={b - a:+.2e} identique={ident}"
        )
    print(f"duree {time.perf_counter() - t0:.0f} s")
