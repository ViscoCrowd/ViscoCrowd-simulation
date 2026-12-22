"""Le bruit d'Ornstein-Uhlenbeck empeche-t-il les arches definitives ? Graines 1 a 10.

Pourquoi, ecrit avant le calcul. `verifier_arches_bloquees.py` (18 decembre) visait les graines
bloquees de #166, mais avec le code actuel aucune ne se bloque plus sans bruit : il ne pouvait
pas montrer de deblocage. #226 a trouve trois evacuations incompletes sur la reference actuelle,
sans regulation, a panique 1 : sec graines 1 et 7, mouille graine 10. On reprend ce cas.

Protocole : celui de #226 (`faster-is-slower-2026-12-08/mesurer.py`), serie « sans », panique 1 :
`experiments/piscine.yaml`, `temps_espacement: null`, porte de 0,8 m, 150 baigneurs,
dt = 0,005 s, duree 180 s, graines 1 a 10, mouille et temoin sec. Amplitudes du bruit : 0, 0,10
et 0,20 m/s (celles du volet B du 18 decembre), correlation 0,5 s, borne a 3 sigma.

Lecture, fixee avant le calcul (exploratoire, § 3 de `criteres-acceptation.md`) :
  Controle. A sigma = 0, on doit retrouver les trois incompletes de #226.
  Q1. Evacuations incompletes sur 20, par amplitude. Paires (graine, sol) discordantes entre
      sigma = 0 et sigma > 0, test de signe exact ; moins de 8 discordantes : on ne conclut pas.
  Q2. Plus long intervalle entre sorties, apparie a sigma = 0 sur les paires ou les deux
      evacuations sont completes, meme test (n >= 8 requis, critere 1 du § 3).
  Description : interruptions de plus de 10 s qui finissent par ceder, P(Delta > 1 s).
  Le bruit agit des le depart, donc une evacuation bruitee n'est pas la meme arche « debloquee ».

Usage, depuis la racine du depot (arbre propre) :
    OPENBLAS_NUM_THREADS=1 python docs/mesures/bruit-arches-2026-12-22/mesurer.py [--processus 20]
    python docs/mesures/bruit-arches-2026-12-22/mesurer.py --analyser
"""

from __future__ import annotations

import argparse
import json
import math
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from viscocrowd.geometry.projection import ProjectionNonConvergee
from viscocrowd.io.configuration import lire_configuration
from viscocrowd.observables.bouchage import intervalles_sorties
from viscocrowd.scenarios.balayage_piscine import appliquer_fixes, temoin
from viscocrowd.scenarios.campagne import contexte, ecrire_json
from viscocrowd.scenarios.piscine import ParametresPiscine, simuler_piscine

DOSSIER = Path(__file__).resolve().parent
RACINE = DOSSIER.parents[2]
GRAINES = tuple(range(1, 11))
AMPLITUDES = (0.0, 0.10, 0.20)
SOLS = ("sec", "mouille")
FIXES = {"largeur_porte": 0.8, "n_agents": 150, "dt": 0.005, "facteur_vitesse": 1.0}
INCOMPLETES_226 = {("sec", 1), ("sec", 7), ("mouille", 10)}


def simuler(cas: tuple[dict, str, float, int]) -> dict:
    p, sol, amplitude, graine = cas
    entete = {"sol": sol, "amplitude": amplitude, "graine": graine}
    try:
        r = simuler_piscine(
            ParametresPiscine(**p, graine=graine), archiver_tous=math.ceil(p["duree"] / p["dt"])
        )
        r.projection.verifier_convergence()
    except ProjectionNonConvergee as erreur:
        return entete | {"statut": "non_convergee", "erreur": str(erreur)}
    restants = int(np.sum(~np.isfinite(r.sorties)))
    return entete | {
        "statut": "incomplete" if restants else "complete",
        "non_sortis": restants,
        "violation_paroi": r.violation_paroi_max(),
        "sorties": [float(s) if math.isfinite(s) else None for s in r.sorties],
    }


def signe(d: np.ndarray) -> str:
    """Test de signe exact bilateral ; |d| < 1e-9 est une egalite, ecartee."""
    d = d[np.abs(d) >= 1e-9]
    n, pos = d.size, int(np.sum(d > 0))
    q = min(pos, n - pos)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(q + 1)) / 2**n) if n else 1.0
    return f"plus {pos}/{n}, moins {n - pos}/{n}, p = {p:.3f}" + (
        " ; n < 8, pas de conclusion" if n < 8 else ""
    )


def analyser(bilan: dict) -> str:
    runs = {(r["sol"], r["amplitude"], r["graine"]): r for r in bilan["evacuations"]}
    code = bilan["contexte"]["code"]
    violation = max(r.get("violation_paroi", 0.0) for r in runs.values())
    lignes = [
        f"commit {code['commit']}, modifications_locales = {code['modifications_locales']}",
        f"{len(runs)} evacuations, non convergees : "
        f"{sum(r['statut'] == 'non_convergee' for r in runs.values())}, "
        f"violation de paroi max {violation:.1e} m",
        "",
    ]
    incompletes = {k for k, r in runs.items() if r["statut"] == "incomplete"}
    trouvees = {(s, g) for s, a, g in incompletes if a == 0.0}
    lignes.append(
        f"Controle, incompletes a sigma = 0 : {sorted(trouvees)} ; "
        f"identiques a #226 : {trouvees == INCOMPLETES_226}"
    )

    def ecarts(sol: str, amplitude: float, graine: int) -> np.ndarray:
        sorties = runs[sol, amplitude, graine]["sorties"]
        return intervalles_sorties(np.array([math.nan if s is None else s for s in sorties]))

    lignes.append(
        "\nsol      sigma  incompletes (graine : restants)      max moyen*  >10 s*  P(>1 s)*"
    )
    for sol in SOLS:
        for a in AMPLITUDES:
            bloquees = [
                f"{g} : {runs[sol, a, g]['non_sortis']}"
                for g in GRAINES
                if (sol, a, g) in incompletes
            ]
            lots = [ecarts(sol, a, g) for g in GRAINES if (sol, a, g) not in incompletes]
            lignes.append(
                f"{sol:<8} {a:.2f}   {len(bloquees)}/10 {'(' + ', '.join(bloquees) + ')':<30} "
                f"{np.mean([x.max() for x in lots]):>8.2f} s "
                f"{sum(int(np.sum(x > 10)) for x in lots):>7d} "
                f"{100 * np.mean([np.mean(x > 1) for x in lots]):>8.2f} %"
            )
    lignes.append("* evacuations completes seulement")
    paires = [(s, g) for s in SOLS for g in GRAINES]
    for a in AMPLITUDES[1:]:
        lignes.append(f"\nsigma = {a:.2f} contre 0, 20 paires (graine, sol)")
        d = np.array(
            [int((s, a, g) in incompletes) - int((s, 0.0, g) in incompletes) for s, g in paires],
            dtype=float,
        )
        lignes.append(f"  Q1 incompletes : {signe(d)}")
        for s, g in sorted(INCOMPLETES_226):
            r = runs[s, a, g]
            lignes.append(
                f"     {s} graine {g} (bloquee sans bruit) : {r['statut']}, "
                f"{r['non_sortis']} restants, plus long intervalle {ecarts(s, a, g).max():.2f} s"
            )
        d = np.array(
            [
                ecarts(s, a, g).max() - ecarts(s, 0.0, g).max()
                for s, g in paires
                if (s, a, g) not in incompletes and (s, 0.0, g) not in incompletes
            ]
        )
        lignes.append(f"  Q2 plus long intervalle : {signe(d)}, mediane {np.median(d):+.2f} s")
    return "\n".join(lignes) + "\n"


def main() -> None:
    analyse = argparse.ArgumentParser()
    analyse.add_argument("--processus", type=int, default=20)
    analyse.add_argument("--analyser", action="store_true")
    args = analyse.parse_args()
    chemin = DOSSIER / "bilan.json"
    if not args.analyser:
        debut = time.perf_counter()
        ctx = contexte()
        base = lire_configuration(RACINE / "experiments/piscine.yaml")["parametres"]
        mouille = appliquer_fixes(base, FIXES) | {"temps_espacement": None}
        sols = {"sec": temoin(mouille), "mouille": mouille}
        taches = []
        for sol in SOLS:
            for a in AMPLITUDES:
                bruit = {"amplitude": a, "correlation": 0.5, "borne_sigma": 3.0} if a else None
                taches += [(sols[sol] | {"bruit_marche": bruit}, sol, a, g) for g in GRAINES]
        with Pool(args.processus) as pool:
            evacuations = pool.map(simuler, taches, chunksize=1)
        ecrire_json(
            chemin,
            {
                "version": 1,
                "contexte": ctx,
                "duree_calcul_s": round(time.perf_counter() - debut, 1),
                "evacuations": evacuations,
            },
        )
    texte = analyser(json.loads(chemin.read_text(encoding="utf-8")))
    (DOSSIER / "sortie.txt").write_text(texte, encoding="utf-8", newline="\n")
    print(texte, end="")


if __name__ == "__main__":
    main()
