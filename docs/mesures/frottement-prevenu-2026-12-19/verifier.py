"""Recalcule les chiffres de ce dossier depuis les bilans JSON.

    python docs/mesures/frottement-prevenu-2026-12-19/verifier.py

Pour chaque bilan : ecart apparie mouille - temoin sec sur t50, t100 et le debit, decompte de
graines et p du test de signe exact bilateral (docs/criteres-acceptation.md, § 3). Balayages
exploratoires : on decrit le decompte, sans dire l'effet detecte.
"""

import json
import math
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent


def signe(d):
    """Graines positives, graines non nulles et p du test de signe exact bilateral."""
    non_nuls = d[np.abs(d) >= 1e-9]
    n, positifs = non_nuls.size, int(np.sum(non_nuls > 0))
    q = min(positifs, n - positifs)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(q + 1)) / 2**n) if n else 1.0
    return positifs, n, p


def main():
    for nom in ("reference", "porte-saturee", "relaxation"):
        bilan = json.loads((ICI / f"{nom}.json").read_text(encoding="utf-8"))
        contexte = bilan["contexte"]
        code = contexte["code"]
        print(
            f"== {nom} : {bilan['parametre']}, fixes {bilan['fixes']}, graines {bilan['graines']}\n"
            f"   commit {code['commit'][:7]}, modifications_locales = "
            f"{code['modifications_locales']}, sources {contexte['sources_sha256'][:12]}"
        )
        for point in bilan["points"]:
            mouille, temoin = np.array(point["mouille"]), np.array(point["temoin"])
            non_sortis = bilan["mesures"].index("non_sortis")
            restants = int(mouille[:, non_sortis].sum() + temoin[:, non_sortis].sum())
            print(f"   {point['valeur']} (non sortis : {restants})")
            for mesure in ("t50", "t100", "debit"):
                k = bilan["mesures"].index(mesure)
                d = mouille[:, k] - temoin[:, k]
                positifs, n, p = signe(d)
                print(
                    f"     D{mesure:5s} {d.mean():+.3f} ± {d.std(ddof=1):.3f} "
                    f"({positifs}/{n} > 0, p = {p:.3f}), "
                    f"{100 * d.mean() / temoin[:, k].mean():+.1f} % du sec"
                )


if __name__ == "__main__":
    main()
