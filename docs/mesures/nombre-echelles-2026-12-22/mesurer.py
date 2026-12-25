"""Le nombre d'echelles change-t-il l'evacuation, et l'effet du mouille ? (E4, #59 § 3)

Protocole, ecrit avant le calcul. Reference `experiments/piscine.yaml` (100 baigneurs, porte de
1,2 m), graines 1 a 10, mouille et temoin sec apparies. `geometrie.echelles` = 0, 2, 4, 6 et 8 :
echelles reparties regulierement sur les deux grands cotes (#174), 100 evacuations.

Piege connu (#174) : n = 2 n'est pas la reference, dont les deux echelles sont a 0,9 du cote de
la porte. On compare donc les n entre eux, dans la meme famille de placement, jamais a la
reference.

Lecture, fixee avant le calcul (§ 3 de `criteres-acceptation.md`, exploratoire) :
  Q1. t50 et t100 sur le mouille, n contre 2 echelles, apparies par graine : test de signe
      exact ; detecte si n >= 8 graines non nulles et au plus une contraire (aucune si n = 8).
  Q2. Delta t50 et Delta t100 mouille - sec pour chaque n, meme test.
  Pertinence : 0,3 s sur t50, 0,5 s sur t100. Une evacuation incomplete arrete l'analyse.

Usage, depuis la racine du depot (arbre propre) :
    OPENBLAS_NUM_THREADS=1 python docs/mesures/nombre-echelles-2026-12-22/mesurer.py
    python docs/mesures/nombre-echelles-2026-12-22/mesurer.py --analyser
"""

from __future__ import annotations

import argparse
import json
import math
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from viscocrowd.io.configuration import lire_configuration
from viscocrowd.scenarios.balayage_piscine import appliquer_fixes, temoin
from viscocrowd.scenarios.campagne import contexte, ecrire_json
from viscocrowd.scenarios.piscine import ParametresPiscine, simuler_piscine

DOSSIER = Path(__file__).resolve().parent
RACINE = DOSSIER.parents[2]
GRAINES = tuple(range(1, 11))
NOMBRES = (0, 2, 4, 6, 8)
SOLS = ("sec", "mouille")


def simuler(cas: tuple[dict, int, str, int]) -> dict:
    p, n, sol, graine = cas
    r = simuler_piscine(ParametresPiscine(**p, graine=graine), archiver_tous=1000)
    r.projection.verifier_convergence()
    sites = r.franchissements[:, 1].astype(int)
    return {
        "echelles": n,
        "sol": sol,
        "graine": graine,
        "non_sortis": int(np.sum(~np.isfinite(r.sorties))),
        "t50": float(r.temps_evacuation(0.5)),
        "t100": float(r.temps_evacuation(1.0)),
        "par_echelle": int(sum(r.natures[s] == "echelle" for s in sites)),
        "violation_paroi": r.violation_paroi_max(),
    }


def verdict(d: np.ndarray, seuil: float) -> str:
    """Critere 1 du § 3, puis pertinence."""
    d = d[np.abs(d) >= 1e-9]
    n, pos = d.size, int(np.sum(d > 0))
    q = min(pos, n - pos)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(q + 1)) / 2**n) if n else 1.0
    if n < 8:
        lecture = "n < 8, pas de conclusion"
    elif q > (0 if n == 8 else 1):
        lecture = "critere 1 non rempli"
    else:
        lecture = "critere 1 rempli (exploratoire), " + (
            "pertinent" if abs(d.mean()) >= seuil else "sous le seuil"
        )
    return f"positif {pos}/{n}, p = {p:.3f} : {lecture}"


def analyser(bilan: dict) -> str:
    runs = {(r["echelles"], r["sol"], r["graine"]): r for r in bilan["evacuations"]}
    code = bilan["contexte"]["code"]
    incompletes = sum(r["non_sortis"] > 0 for r in runs.values())
    lignes = [
        f"commit {code['commit']}, modifications_locales = {code['modifications_locales']}",
        f"{len(runs)} evacuations, incompletes : {incompletes}, "
        f"violation de paroi max {max(r['violation_paroi'] for r in runs.values()):.1e} m",
    ]
    if incompletes:
        return "\n".join([*lignes, "evacuations incompletes : pas d'analyse"]) + "\n"

    def serie(n: int, sol: str, nom: str) -> np.ndarray:
        return np.array([runs[n, sol, g][nom] for g in GRAINES], dtype=float)

    def ms(x: np.ndarray) -> str:
        return f"{x.mean():6.2f} +- {x.std(ddof=1):4.2f}"

    lignes.append("\nMouille      t50 (s)          t100 (s)      sortis par une echelle (sur 100)")
    lignes += [
        f"  n = {n}   {ms(serie(n, 'mouille', 't50'))}   {ms(serie(n, 'mouille', 't100'))}   "
        f"{ms(serie(n, 'mouille', 'par_echelle'))}"
        for n in NOMBRES
    ]
    lignes.append("\nQ1. n echelles contre 2, sur le mouille")
    for n in NOMBRES:
        for nom, seuil in (("t50", 0.3), ("t100", 0.5)):
            if n != 2:
                d = serie(n, "mouille", nom) - serie(2, "mouille", nom)
                lignes.append(f"  n = {n}  {nom:<4} {ms(d)} s ; {verdict(d, seuil)}")
    lignes.append("\nQ2. mouille - sec")
    for n in NOMBRES:
        for nom, seuil in (("t50", 0.3), ("t100", 0.5)):
            d = serie(n, "mouille", nom) - serie(n, "sec", nom)
            lignes.append(f"  n = {n}  {nom:<4} {ms(d)} s ; {verdict(d, seuil)}")
    return "\n".join(lignes) + "\n"


def main() -> None:
    analyse = argparse.ArgumentParser()
    analyse.add_argument("--processus", type=int, default=20)
    analyse.add_argument("--analyser", action="store_true")
    args = analyse.parse_args()
    chemin = DOSSIER / "bilan.json"
    if not args.analyser:
        ctx = contexte()
        base = lire_configuration(RACINE / "experiments/piscine.yaml")["parametres"]
        cas = []
        for n in NOMBRES:
            mouille = appliquer_fixes(base, {"echelles": n})
            sols = {"sec": temoin(mouille), "mouille": mouille}
            cas += [(sols[s], n, s, g) for s in SOLS for g in GRAINES]
        with Pool(args.processus) as pool:
            evacuations = pool.map(simuler, cas, chunksize=1)
        ecrire_json(chemin, {"version": 1, "contexte": ctx, "evacuations": evacuations})
    texte = analyser(json.loads(chemin.read_text(encoding="utf-8")))
    (DOSSIER / "sortie.txt").write_text(texte, encoding="utf-8", newline="\n")
    print(texte, end="")


if __name__ == "__main__":
    main()
