"""Recalcule le critère du § 2 (pas de temps) depuis m9-dt-porte-saturee.json.

    python docs/mesures/m9-porte-saturee-2026-12-09/verifier.py

Pour chaque grandeur, écart apparié moyen entre Δt/2 et Δt, en erreurs standard de la
grandeur au pas de référence : brute (mouillé) et Δ = mouillé - témoin sec. Critère : < 1.
"""

import json
import math
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent


def series(bilan, valeur, mesure):
    k = bilan["mesures"].index(mesure)
    point = next(p for p in bilan["points"] if math.isclose(p["valeur"], valeur))
    mouille = np.array([m[k] for m in point["mouille"]])
    temoin = np.array([t[k] for t in point["temoin"]])
    return mouille, mouille - temoin


def main():
    bilan = json.loads((ICI / "m9-dt-porte-saturee.json").read_text(encoding="utf-8"))
    code = bilan["contexte"]["code"]
    print(f"commit {code['commit']}, modifications_locales = {code['modifications_locales']}")
    print(f"fixes {bilan['fixes']}, graines {bilan['graines']}")
    ref, fin = (p["valeur"] for p in bilan["points"])
    for mesure in ("t50", "t90", "t100", "debit"):
        brute_ref, delta_ref = series(bilan, ref, mesure)
        brute_fin, delta_fin = series(bilan, fin, mesure)
        for nom, a, b in (("brute", brute_ref, brute_fin), ("D", delta_ref, delta_fin)):
            es = a.std(ddof=1) / math.sqrt(a.size)
            ecart = (b - a).mean()
            verdict = "rempli" if abs(ecart) / es < 1 else "NON rempli"
            print(
                f"  {mesure:5s} {nom:5s} {a.mean():+8.3f} -> {b.mean():+8.3f} "
                f"(ecart {ecart:+.3f}, {abs(ecart) / es:.2f} ES) {verdict}"
            )
    _, d50 = series(bilan, fin, "t50")
    _, d100 = series(bilan, fin, "t100")
    n50, n100 = int(np.sum(d50 > 0)), int(np.sum(d100 > 0))
    print(f"  a dt/2 : Dt50 > 0 sur {n50}/10, Dt100 > 0 sur {n100}/10")


if __name__ == "__main__":
    main()
