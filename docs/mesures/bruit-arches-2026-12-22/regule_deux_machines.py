"""La serie regulee de #226, calculee sous macOS arm64, se retrouve-t-elle sur cette machine ?

Panique 1,5, porte de 0,8 m, 150 baigneurs, dt = 0,005 s, regulation T = 0,35 s, graines 1 a 10,
mouille et temoin sec : 20 evacuations comparees a `faster-is-slower-2026-12-08/bilan.json`.

Usage, depuis la racine du depot (arbre propre) :
    OPENBLAS_NUM_THREADS=1 python docs/mesures/bruit-arches-2026-12-22/regule_deux_machines.py
"""

from __future__ import annotations

import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from viscocrowd.io.configuration import lire_configuration
from viscocrowd.scenarios.balayage_piscine import appliquer_fixes, temoin
from viscocrowd.scenarios.campagne import contexte
from viscocrowd.scenarios.piscine import ParametresPiscine, simuler_piscine

DOSSIER = Path(__file__).resolve().parent
RACINE = DOSSIER.parents[2]
FIXES = {"largeur_porte": 0.8, "n_agents": 150, "dt": 0.005, "facteur_vitesse": 1.5}
INSTANTS = {"t50": 0.5, "t90": 0.9, "t100": 1.0}


def simuler(cas: tuple[dict, str, int]) -> tuple[str, int, dict]:
    p, sol, graine = cas
    r = simuler_piscine(ParametresPiscine(**p, graine=graine), archiver_tous=2000)
    return sol, graine, {nom: float(r.temps_evacuation(f)) for nom, f in INSTANTS.items()}


def main() -> None:
    ici = contexte()
    bilan = json.loads(
        (DOSSIER.parent / "faster-is-slower-2026-12-08/bilan.json").read_text(encoding="utf-8")
    )
    la_bas = {
        (r["sol"], r["graine"]): r
        for r in bilan["resultats"]
        if r["serie"] == "avec" and r["panique"] == FIXES["facteur_vitesse"]
    }
    mouille = appliquer_fixes(
        lire_configuration(RACINE / "experiments/piscine.yaml")["parametres"], FIXES
    )
    cas = [
        (p, sol, g)
        for sol, p in (("sec", temoin(mouille)), ("mouille", mouille))
        for g in range(1, 11)
    ]
    with Pool(20) as pool:
        lignes = {(s, g): t for s, g, t in pool.map(simuler, cas, chunksize=1)}
    texte = [
        f"commit {ici['code']['commit']}, "
        f"modifications_locales = {ici['code']['modifications_locales']}",
        f"ici {ici['plateforme']}, #226 {bilan['contexte']['plateforme']}",
    ]
    for nom in INSTANTS:
        a = {k: np.array([lignes[k, g][nom] for g in range(1, 11)]) for k in ("sec", "mouille")}
        b = {k: np.array([la_bas[k, g][nom] for g in range(1, 11)]) for k in ("sec", "mouille")}
        ecart = np.abs(np.concatenate([a[k] - b[k] for k in a]))
        texte.append(
            f"{nom:<4} ecart max {ecart.max():.4f} s, median {np.median(ecart):.4f} s ; moyennes "
            + ", ".join(f"{k} {a[k].mean():.2f} contre {b[k].mean():.2f}" for k in a)
        )
        da, db = a["mouille"] - a["sec"], b["mouille"] - b["sec"]
        texte.append(
            f"     mouille - sec : {da.mean():+.2f} +- {da.std(ddof=1):.2f} ici, "
            f"{db.mean():+.2f} +- {db.std(ddof=1):.2f} dans #226"
        )
    contenu = "\n".join(texte) + "\n"
    (DOSSIER / "regule_deux_machines.txt").write_text(contenu, encoding="utf-8", newline="\n")
    print(contenu, end="")


if __name__ == "__main__":
    main()
