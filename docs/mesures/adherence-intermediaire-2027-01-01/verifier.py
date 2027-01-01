"""Recalcule les chiffres de ce dossier depuis `bilan.json`.

    python docs/mesures/adherence-intermediaire-2027-01-01/verifier.py

Ecarts apparies mouille - sec par lot de graines, duree ecretee devant la porte, effet de Dt/2 et
comparaison aux trois adherences communes avec la campagne finale.
"""

import json
import math
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
FINALE = ICI.parent / "campagne-finale-2026-12-08/finale/e4-adherence-porte-saturee.json"
U, TAU, T = 1.5 * 1.34, 0.5, 0.35


def signe(d):
    """Graines positives, graines non nulles et p du test de signe exact bilateral."""
    non_nuls = d[np.abs(d) >= 1e-9]
    n, positifs = non_nuls.size, int(np.sum(non_nuls > 0))
    q = min(positifs, n - positifs)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(q + 1)) / 2**n) if n else 1.0
    return positifs, n, p


def main():
    bilan = json.loads((ICI / "bilan.json").read_text(encoding="utf-8"))
    code = bilan["contexte"]["code"]
    print(f"commit {code['commit'][:7]}, modifications_locales = {code['modifications_locales']}")
    k = {nom: i for i, nom in enumerate(bilan["mesures"])}
    points = {
        float(dt): {sol: np.array(v) for sol, v in sols.items()}
        for dt, sols in bilan["points"].items()
    }
    pas = points[0.01]
    sec = pas["sec"]
    adherences = [float(a) for a in pas if a != "sec"]
    print(f"evacuations incompletes : {sum(int(np.isinf(v).sum()) for v in pas.values())}")

    for lot, tranche in (("1 a 10", slice(0, 10)), ("11 a 20", slice(10, 20))):
        print(f"\n== graines {lot} : ecart apparie mouille - sec")
        for a in adherences:
            d = pas[str(a)][tranche] - sec[tranche]
            textes = []
            for nom in ("t50", "t100"):
                v = d[:, k[nom]]
                positifs, n, p = signe(v)
                textes.append(
                    f"D{nom} {v.mean():+6.2f} ± {v.std(ddof=1):.2f} ({positifs}/{n}, p = {p:.3f})"
                )
            perte = 100 * d[:, k["debit"]].mean() / sec[tranche][:, k["debit"]].mean()
            print(f"  {a:4.2f} m/s2 : {' ; '.join(textes)} ; debit {perte:+5.1f} %")

    print("\n== zone de la porte, graines 1 a 20 : duree ecretee (pers.s), moyenne ± ecart-type")
    for sol, v in pas.items():
        relance, freinage = v[:, k["relance"]], v[:, k["freinage"]]
        total = (relance + freinage + v[:, k["virage"]]).mean()
        part = 100 * freinage.mean() / total if total else 0.0
        nombres = ""
        if sol != "sec":
            a = float(sol)
            perte = (U - a * TAU) ** 2 / (2 * a * U)
            nombres = f"Pi_rel {U / (TAU * a):.2f}, Pi_frein {U / (2 * T * a):.2f}, "
            nombres += f"perte par relance {perte:.3f} s ; "
        print(
            f"  {sol:>4} : {nombres}relance {relance.mean():6.2f} ± {relance.std(ddof=1):.2f} ; "
            f"freinage {freinage.mean():6.2f} ± {freinage.std(ddof=1):.2f} "
            f"({int(np.sum(freinage > 0))}/20 graines, {part:.1f} %) ; "
            f"presence {v[:, k['presence']].mean():.1f}"
        )

    print("\n== Dt/2 - Dt, graines 1 a 10 (erreur standard de l'ecart mouille - sec)")
    fin = points[0.005]
    for sol in (s for s in fin if s != "sec"):
        for nom in ("t50", "t100", "debit"):
            gros = (pas[sol] - sec)[:10, k[nom]]
            petit = (fin[sol] - fin["sec"])[:, k[nom]]
            es = gros.std(ddof=1) / math.sqrt(10)
            print(
                f"  {sol} D{nom:5s} {gros.mean():+.3f} -> {petit.mean():+.3f} "
                f"(effet {petit.mean() - gros.mean():+.3f}, erreur standard {es:.3f})"
            )
        effet = fin[sol][:, k["freinage"]].mean() - pas[sol][:10, k["freinage"]].mean()
        print(f"  {sol} freinage ecrete : effet {effet:+.3f} pers.s")

    finale = json.loads(FINALE.read_text(encoding="utf-8"))
    print("\n== ecart maximal a la campagne finale, graines 1 a 10")
    for point in finale["points"]:
        for cle, ici in (("mouille", pas[str(float(point["valeur"]))]), ("temoin", sec)):
            autre = np.array(point[cle])
            for nom in ("t50", "t100", "debit"):
                e = np.abs(autre[:, finale["mesures"].index(nom)] - ici[:10, k[nom]]).max()
                print(f"  {point['valeur']} {cle:7s} {nom:5s} {e:.1e}")


if __name__ == "__main__":
    main()
