"""Recalcule les verdicts de la campagne finale M7 depuis les bilans de ce dossier.

Criteres : docs/superpowers/plans/2026-12-06-campagne-finale-m7.md (avec #222) et
docs/criteres-acceptation.md (§ 2 a 4), ecrits avant le calcul.

Usage : python verifier.py [dossier]      (par defaut : le dossier de ce script)

- Critere 1 (§ 3) : test de signe exact bilateral ; graines a |D| < 1e-9 s ecartees ; sur les n
  restantes, detecte si au plus une contraire pour n = 9 ou 10, aucune pour n = 8 ; pas de
  conclusion si n < 8.
- Critere 2 : moy(D a dt) depasse |moy(D a dt/2) - moy(D a dt)| et |moy(D a dt/4) - moy(D a dt)|,
  lus dans m9-dt.
- Pertinence : 0,3 s sur t50, 0,5 s sur t100.
- M9 (§ 2) : l'ecart moyen apparie entre dt et dt/2 (et dt/4) reste sous l'erreur standard,
  entre graines pour une grandeur brute, de D lui-meme pour un ecart.
- E0 (§ 4) : ecart moyen absolu de J_s a Seyfried <= 10 % sur N = 40 et N = 20. Les sorties
  d'etalonner-goulot donnent J_s au centieme : l'ecart est recalcule sur ces valeurs arrondies.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np

DOSSIER = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
PERTINENCE = {"t50": 0.3, "t100": 0.5}


def bilan(chemin):
    return json.loads((DOSSIER / chemin).read_text(encoding="utf-8"))


def deltas(b, valeur, mesure):
    k = b["mesures"].index(mesure)
    for p in b["points"]:
        if math.isclose(p["valeur"], valeur):
            paires = zip(p["mouille"], p["temoin"], strict=True)
            return np.array([m[k] - t[k] for m, t in paires])
    raise KeyError(valeur)


def brutes(b, valeur, mesure):
    k = b["mesures"].index(mesure)
    p = next(p for p in b["points"] if math.isclose(p["valeur"], valeur))
    return np.array([m[k] for m in p["mouille"]])


def signe(d):
    nz = d[np.abs(d) >= 1e-9]
    n, pos = nz.size, int(np.sum(nz > 0))
    q = min(pos, n - pos)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(q + 1)) / 2**n) if n else 1.0
    if n < 8:
        return n, pos, p, "pas de conclusion (n < 8)"
    return n, pos, p, "detecte" if q <= (0 if n == 8 else 1) else "non detecte"


def ligne(d):
    n, pos, p, v = signe(d)
    sens = pos if d.mean() >= 0 else n - pos
    return (
        f"{d.mean():+.3f} ± {d.std(ddof=1):.3f} s, "
        f"{sens}/{n} du signe de la moyenne, p = {p:.3f} -> {v}"
    )


def provenance():
    print("== Provenance des bilans JSON")
    vus = set()
    for f in sorted(DOSSIER.rglob("*.json")):
        if f.parent.name == "journaux":
            continue
        c = json.loads(f.read_text(encoding="utf-8"))["contexte"]
        vus.add((c["code"]["commit"], c["code"]["modifications_locales"], c["sources_sha256"]))
    for commit, modif, sha in vus:
        print(f"  commit {commit}, modifications_locales = {modif}, sources {sha[:12]}")
    print(f"  {len(vus)} provenance(s) distincte(s)")


def e0():
    print("\n== E0 : ecart moyen absolu de J_s a Seyfried (critere sur N = 40 et N = 20)")
    for n in (60, 40, 20):
        lignes = (DOSSIER / f"finale/e0-n{n}.txt").read_text(encoding="utf-8").splitlines()
        table = [x.split() for x in lignes if x.strip()[:4].replace(".", "").isdigit()]
        ecarts = [float(t[2]) / float(t[-1]) - 1 for t in table]
        regimes = " ".join(t[1] for t in table)
        moyen = np.mean(np.abs(ecarts))
        if n == 60:
            verdict = "(ajustement de T, non juge)"
        else:
            verdict = "rempli" if moyen <= 0.10 else "NON rempli"
        detail = ", ".join(f"{e:+.1%}" for e in ecarts)
        print(f"  N = {n} : {moyen:.1%} ({detail}) ; regimes e/b/i/n {regimes} -> {verdict}")


def principale():
    print("\n== e1-e2 (comparaison principale), graine par graine :", end=" ")
    print("e3-frottement-marche, valeur 0,2")
    b, dt = bilan("finale/e3-frottement-marche.json"), bilan("finale/m9-dt.json")
    for m in ("t50", "t90", "t100"):
        d = deltas(b, 0.2, m)
        print(f"  D{m} : {ligne(d)}")
        if m in PERTINENCE:
            ref = deltas(dt, 0.01, m).mean()
            effets = [abs(deltas(dt, v, m).mean() - ref) for v in (0.005, 0.0025)]
            c2 = "rempli" if all(abs(ref) > e for e in effets) else "NON rempli"
            pertinent = "oui" if abs(d.mean()) > PERTINENCE[m] else "non"
            print(
                f"        critere 2 : D a dt = {ref:+.3f} ; effet dt/2 = {effets[0]:.3f}, "
                f"dt/4 = {effets[1]:.3f} -> {c2} ; "
                f"pertinent (> {PERTINENCE[m]} s) : {pertinent}"
            )


def navigation():
    print("\n== e1-e2-navigation, graine par graine : lecture-navigation (meme comparaison)")
    b = bilan("lecture-navigation/e1-e2-navigation-graines.json")
    for m in ("t50", "t90", "t100"):
        print(f"  D{m} : {ligne(deltas(b, 0.2, m))}" + ("  (non juge, #222)" if m != "t50" else ""))


def balayage(chemin):
    b = bilan(chemin)
    graines = f"graines {b['graines'][0]} a {b['graines'][-1]}"
    print(f"\n== {chemin} ({b['parametre']}, fixes {b['fixes']}, {graines})")
    for p in b["points"]:
        cellules = []
        for m in ("t50", "t100"):
            d = deltas(b, p["valeur"], m)
            n, pos, pv, _ = signe(d)
            moyenne = f"{d.mean():+.3f} ± {d.std(ddof=1):.3f}"
            cellules.append(f"D{m} {moyenne} ({pos}/{n} > 0, p = {pv:.3f})")
        print(f"  {p['valeur']:>7} : " + " ; ".join(cellules))


def m9(chemin):
    b = bilan(chemin)
    print(
        f"\n== {chemin} : ecart moyen apparie au pas de reference {b['points'][0]['valeur']} s, "
        "en erreurs standard (critere : < 1)"
    )
    ref = b["points"][0]["valeur"]
    for p in b["points"][1:]:
        for m in ("t50", "t90", "t100", "debit"):
            a, c = brutes(b, ref, m), brutes(b, p["valeur"], m)
            da, dc = deltas(b, ref, m), deltas(b, p["valeur"], m)
            rb = abs(c.mean() - a.mean()) / (a.std(ddof=1) / math.sqrt(a.size))
            rd = abs(dc.mean() - da.mean()) / (da.std(ddof=1) / math.sqrt(da.size))
            drapeau = "" if max(rb, rd) < 1 else "  <- NON rempli"
            print(
                f"  dt {p['valeur']:<6} {m:6s} brute {c.mean() - a.mean():+.3f} ({rb:.2f} ES) ; "
                f"D {da.mean():+.3f} -> {dc.mean():+.3f} ({rd:.2f} ES){drapeau}"
            )


if __name__ == "__main__":
    provenance()
    e0()
    principale()
    navigation()
    for nom in (
        "e3-frottement-marche",
        "e3-temps-espacement",
        "e3-relaxation",
        "e3-vitesse-mouille",
        "e4-largeur-porte",
        "e4-population",
        "e4-mouille-porte-saturee",
        "e4-adherence-porte-saturee",
        "e4-temoin-inertie",
    ):
        balayage(f"finale/{nom}.json")
    m9("finale/m9-dt.json")
    m9("finale/m9-dt-effet.json")
    print("\n######## Confirmation sur les graines 11 a 20")
    for nom in ("e3-frottement-marche", "e4-mouille-porte-saturee"):
        balayage(f"finale-11-20/{nom}.json")
