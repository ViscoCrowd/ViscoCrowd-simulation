"""#192 : confirmer sur les graines 11 a 20 les departs echelonnes (#187) et le choix du site
(#188), et mesurer l'hypothese tampon a porte saturee (#202, point 2).

Questions et criteres, ecrits avant le calcul (`criteres-acceptation.md`, § 3).

A. Departs echelonnes (#187). Configuration `experiments/variantes/reaction.yaml`, inchangee
   depuis #187 (porte de 0,8 m, plage mouillee jusqu'a la porte, a_max du mouille 1 m/s^2,
   sans frottement de marche), mediane du temps de reaction 1, 5, 10 et 20 s, mouille et
   temoin sec apparies, graines 11 a 20. Sur 1 a 10 (#187), Delta t90 (mouille - sec) baissait
   de 5,59 +- 5,95 s entre 1 et 10 s de mediane, sur 10 graines sur 10.
   Critere, fixe dans #192 (revue de #187, 23 novembre) : d = Delta t90(10 s) - Delta t90(1 s),
   graine par graine. L'attenuation est CONFIRMEE si
     1. d < 0 passe le critere 1 du § 3 (egalites |d| < 1e-9 s ecartees ; n >= 8 ; au plus une
        contraire pour n = 9 ou 10, aucune pour n = 8) ;
     2. |moyenne de d| depasse l'effet du pas sur d : |moy d(dt/2) - moy d(dt)|, mesure sur les
        memes graines a dt/2 = 0,005 s (medianes 1 et 10 seulement).
   On ne parle pas de tampon : c'est l'effet inertiel qui s'attenue quand la file se forme
   moins. Les lignes 5 et 20 s sont decrites, sans critere.

B. Choix du site (#188). Reference `experiments/piscine.yaml`, telle qu'elle est aujourd'hui
   (avec le frottement de marche de #214, absent de #188), mouillee, 100 baigneurs. Trois
   variantes : sans choix, choix local {portee 3, periode 1, marge 1} et maitre-nageur
   (mode coordonne, memes valeurs). Graines 1 a 20 : 1 a 10 refont le resultat exploratoire
   sur la reference actuelle, 11 a 20 servent de confirmation.
   Critere, sur les graines 11 a 20 : Delta t100 = t100(variante) - t100(sans), apparie, est
   CONFIRME s'il passe le critere 1 du § 3 et depasse l'effet du pas (meme regle que A, a
   dt/2 = 0,005 s, graines 11 a 20, les trois variantes). Sinon, on l'ecrit tel quel : l'effet
   reste sous le seuil de detection. Le mode coordonne n'a pas de source : meme confirme, il
   reste une illustration (#192).
   Decrit sans critere : t50, part des sorties par les echelles.

C. Hypothese tampon (#202, point 2), PREMIERE MESURE, donc exploratoire. Reference, porte de
   0,8 m saturee, 100 baigneurs, graines 1 a 10. Sans choix et avec choix local (et coordonne,
   en illustration), mouille et temoin sec apparies. La problematique pose que l'extraction
   repartie augmente le debit de la porte. On rapporte, avec leur decompte de graines et le
   test de signe :
     - Delta J_s (choix - sans), pour le mouille et pour le sec ;
     - l'interaction : [J_s(mouille) - J_s(sec)] avec choix, moins la meme chose sans choix.
   J_s : estimateur `debit_seyfried` du goulot E0, comme `balayer-piscine`.

Sens attendus, fixes avant le calcul : baisse de Delta t90 en A ; baisse de t100 en B (comme
dans #188) ; en C, hausse de J_s avec le choix et interaction positive (hypothese tampon), et
J_s du mouille sous celui du sec (effet inertiel de #137).
Les moyennes et l'effet du pas portent sur les valeurs finies : une evacuation incomplete
compte dans le test de signe (+inf), pas dans une moyenne, et elle est signalee.

Comptage a part : evacuations incompletes (au moins un baigneur dedans a 180 s, t = +inf, J_s
indefini) et projections non convergees, jamais retirees en silence.

Usage, depuis la racine du depot (arbre propre, la provenance est enregistree) :
    OPENBLAS_NUM_THREADS=1 python docs/mesures/confirmation-192-2026-12-08/mesurer.py \
        docs/mesures/confirmation-192-2026-12-08 [--processus 7]
Relire seulement l'analyse :
    python docs/mesures/confirmation-192-2026-12-08/mesurer.py --analyser \
        docs/mesures/confirmation-192-2026-12-08/bilan.json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

REFERENCE = Path("experiments/piscine.yaml")
REACTION = Path("experiments/variantes/reaction.yaml")
DT_DEMI = 0.005  # s, la moitie du pas de reference (0,01 s)
MEDIANES = (1.0, 5.0, 10.0, 20.0)
CHOIX = {
    "sans": None,
    "local": {"portee": 3.0, "periode": 1.0, "marge": 1.0, "mode": "local"},
    "coordonne": {"portee": 3.0, "periode": 1.0, "marge": 1.0, "mode": "coordonne"},
}
GRAINES_EXPLO = tuple(range(1, 11))
GRAINES_CONF = tuple(range(11, 21))


def plan() -> list[tuple]:
    """Cas (partie, variante, sol, valeur, dt, graine) ; valeur = mediane ou largeur de porte."""
    cas = []
    for m in MEDIANES:
        for sol in ("mouille", "sec"):
            for g in GRAINES_CONF:
                cas.append(("A", "reaction", sol, m, None, g))
                if m in (1.0, 10.0):
                    cas.append(("A", "reaction", sol, m, DT_DEMI, g))
    for v in CHOIX:
        for g in GRAINES_EXPLO + GRAINES_CONF:
            cas.append(("B", v, "mouille", None, None, g))
        for g in GRAINES_CONF:
            cas.append(("B", v, "mouille", None, DT_DEMI, g))
        for sol in ("mouille", "sec"):
            for g in GRAINES_EXPLO:
                cas.append(("C", v, sol, 0.8, None, g))
    return cas


def parametres(configs: dict, partie, variante, sol, valeur, dt) -> dict:
    from viscocrowd.scenarios.balayage_piscine import appliquer_fixes, temoin

    if partie == "A":
        p = appliquer_fixes(configs["reaction"], {"reaction_mediane": valeur})
    else:
        p = configs["reference"] | {"choix_site": CHOIX[variante]}
        if partie == "C":
            p = appliquer_fixes(p, {"largeur_porte": valeur})
    if dt is not None:
        p = appliquer_fixes(p, {"dt": dt})
    return temoin(p) if sol == "sec" else p


def fini(x: float) -> float | None:
    return float(x) if math.isfinite(x) else None


def tache(cas: tuple) -> dict:
    from viscocrowd.geometry.projection import ProjectionNonConvergee
    from viscocrowd.scenarios.goulot import debit_seyfried
    from viscocrowd.scenarios.piscine import ParametresPiscine, simuler_piscine

    p, (partie, variante, sol, valeur, dt, graine) = cas
    entete = {
        "partie": partie,
        "variante": variante,
        "sol": sol,
        "valeur": valeur,
        "dt": dt,
        "graine": graine,
    }
    debut = time.perf_counter()
    try:
        r = simuler_piscine(
            ParametresPiscine(**p, graine=graine), archiver_tous=math.ceil(p["duree"] / p["dt"])
        )
        r.projection.verifier_convergence()
    except ProjectionNonConvergee as erreur:
        return entete | {"statut": "non_convergee", "erreur": str(erreur)}
    restants = int(np.sum(~np.isfinite(r.sorties)))
    sites = r.franchissements[:, 1].astype(int)
    return entete | {
        "statut": "incomplete" if restants else "complete",
        "t50": fini(r.temps_evacuation(0.5)),
        "t90": fini(r.temps_evacuation(0.9)),
        "t100": fini(r.temps_evacuation(1.0)),
        "debit": None
        if restants
        else float(debit_seyfried(r.sorties, p["geometrie"]["largeur_porte"])),
        "non_sortis": restants,
        "franchissements": int(sites.size),
        "par_echelles": int(sum(r.natures[k] == "echelle" for k in sites)),
        "calcul_s": time.perf_counter() - debut,
    }


# --- Analyse ---------------------------------------------------------------------------


def p_signe(n: int, contraires: int) -> float:
    if n == 0:
        return 1.0
    q = min(contraires, n - contraires)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(q + 1)) / 2**n)


def critere1(d: np.ndarray, sens: int) -> tuple[bool, str]:
    """Critere 1 du § 3 pour un effet de signe `sens` (+1 ou -1) ; NaN = egalite."""
    d = d[~np.isnan(d)]
    d = d[np.abs(d) >= 1e-9]
    n = d.size
    bons = int(np.sum(np.sign(d) == sens))
    contraires = n - bons
    ok = n >= 8 and contraires <= (0 if n == 8 else 1)
    texte = f"{bons}/{n} dans le sens attendu (p = {p_signe(n, contraires):.3f})"
    return ok, texte + (" : passe" if ok else " : ne passe pas" if n >= 8 else " : n < 8")


def moy(x: np.ndarray) -> float:
    """Moyenne des seules valeurs finies (NaN s'il n'y en a pas)."""
    finis = x[np.isfinite(x)]
    return float(np.mean(finis)) if finis.size else math.nan


def resume(x: np.ndarray, decimales: int = 2) -> str:
    finis = x[np.isfinite(x)]
    if finis.size == 0:
        return "—"
    ecart = np.std(finis, ddof=1) if finis.size > 1 else 0.0
    n = f" ({finis.size}/{x.size})" if finis.size < x.size else ""
    return f"{np.mean(finis):+.{decimales}f} ± {ecart:.{decimales}f}{n}"


def analyser(resultats: list[dict]) -> None:
    np.seterr(invalid="ignore")
    table = {
        (r["partie"], r["variante"], r["sol"], r["valeur"], r["dt"], r["graine"]): r
        for r in resultats
    }

    def serie(partie, variante, sol, valeur, dt, graines, cle):
        out = []
        for g in graines:
            r = table[partie, variante, sol, valeur, dt, g]
            if r["statut"] == "non_convergee":
                out.append(math.nan)
            else:
                out.append(math.inf if r[cle] is None else r[cle])
        return np.array(out)

    statuts = [r["statut"] for r in resultats]
    compte = {s: statuts.count(s) for s in ("complete", "incomplete", "non_convergee")}
    print(
        f"{len(resultats)} evacuations : {compte['complete']} completes, "
        f"{compte['incomplete']} incompletes, {compte['non_convergee']} non convergees"
    )

    print("\nA. Departs echelonnes, graines 11 a 20 (Delta = mouille - sec)")
    print("mediane | Delta t50 | Delta t90 | Delta t100 | Delta t90 > 0")
    delta = {}
    for dt in (None, DT_DEMI):
        for m in MEDIANES:
            if dt is not None and m not in (1.0, 10.0):
                continue
            d = {
                c: serie("A", "reaction", "mouille", m, dt, GRAINES_CONF, c)
                - serie("A", "reaction", "sec", m, dt, GRAINES_CONF, c)
                for c in ("t50", "t90", "t100")
            }
            delta[m, dt] = d
            pas = "" if dt is None else " (dt/2)"
            print(
                f"{m:g} s{pas} | {resume(d['t50'])} | {resume(d['t90'])} | {resume(d['t100'])} | "
                f"{int(np.sum(d['t90'] > 0))}/10"
            )
    d = delta[10.0, None]["t90"] - delta[1.0, None]["t90"]
    d2 = delta[10.0, DT_DEMI]["t90"] - delta[1.0, DT_DEMI]["t90"]
    ok1, texte = critere1(d, -1)
    effet_pas = abs(moy(d2) - moy(d))
    ok2 = abs(moy(d)) > effet_pas
    print(f"d = Delta t90(10 s) - Delta t90(1 s) = {resume(d)} s, a dt/2 {resume(d2)} s")
    print(f"  critere 1 : {texte}")
    print(f"  critere 2 : |moy d| = {abs(moy(d)):.2f} s contre effet du pas {effet_pas:.2f} s")
    print(f"  => attenuation {'CONFIRMEE' if ok1 and ok2 else 'NON CONFIRMEE'} sur 11 a 20")
    print("  detail par graine : " + " ".join(f"{x:+.1f}" for x in d))
    for m in (5.0, 20.0):
        dm = delta[m, None]["t90"] - delta[1.0, None]["t90"]
        print(
            f"  (decrit) Delta t90({m:g} s) - Delta t90(1 s) = {resume(dm)} s, "
            f"{int(np.sum(dm < 0))}/10 en baisse"
        )

    print("\nB. Choix du site, reference actuelle, mouillee (Delta = variante - sans)")
    for v in CHOIX:
        for nom, graines in (("1 a 10", GRAINES_EXPLO), ("11 a 20", GRAINES_CONF)):
            t100 = serie("B", v, "mouille", None, None, graines, "t100")
            ech = [table["B", v, "mouille", None, None, g] for g in graines]
            part = sum(r.get("par_echelles", 0) for r in ech) / max(
                1, sum(r.get("franchissements", 0) for r in ech)
            )
            print(f"{v} | graines {nom} | t100 {resume(t100)} s | echelles {100 * part:.1f} %")
    for v in ("local", "coordonne"):
        for nom, graines in (("1 a 10", GRAINES_EXPLO), ("11 a 20", GRAINES_CONF)):
            d100 = serie("B", v, "mouille", None, None, graines, "t100") - serie(
                "B", "sans", "mouille", None, None, graines, "t100"
            )
            d50 = serie("B", v, "mouille", None, None, graines, "t50") - serie(
                "B", "sans", "mouille", None, None, graines, "t50"
            )
            ok1, texte = critere1(d100, -1)
            ligne = f"{v} - sans | graines {nom} | Delta t100 {resume(d100)} s ; {texte}"
            if graines == GRAINES_CONF:
                d100_2 = serie("B", v, "mouille", None, DT_DEMI, graines, "t100") - serie(
                    "B", "sans", "mouille", None, DT_DEMI, graines, "t100"
                )
                effet_pas = abs(moy(d100_2) - moy(d100))
                ok2 = abs(moy(d100)) > effet_pas
                ligne += (
                    f" ; effet du pas {effet_pas:.2f} s"
                    f" => {'CONFIRME' if ok1 and ok2 else 'NON CONFIRME'}"
                )
            print(ligne)
            print(f"    Delta t50 {resume(d50)} s, {int(np.sum(d50 < 0))}/10 en baisse")

    print("\nC. Hypothese tampon, porte de 0,8 m, graines 1 a 10 (exploratoire)")
    js = {
        (v, sol): serie("C", v, sol, 0.8, None, GRAINES_EXPLO, "debit")
        for v in CHOIX
        for sol in ("mouille", "sec")
    }
    for v in CHOIX:
        for sol in ("mouille", "sec"):
            t100 = serie("C", v, sol, 0.8, None, GRAINES_EXPLO, "t100")
            print(f"{v} | {sol} | J_s {resume(js[v, sol], 3)} pers/(m.s) | t100 {resume(t100)} s")
    for v in ("local", "coordonne"):
        for sol in ("mouille", "sec"):
            d = js[v, sol] - js["sans", sol]
            _, texte = critere1(d, 1)
            print(f"Delta J_s ({v} - sans), {sol} : {resume(d, 3)} ; {texte}")
        inter = (js[v, "mouille"] - js[v, "sec"]) - (js["sans", "mouille"] - js["sans", "sec"])
        _, texte = critere1(inter, 1)
        print(f"Interaction ({v}) : {resume(inter, 3)} ; {texte}")
    for v in CHOIX:
        d = js[v, "mouille"] - js[v, "sec"]
        _, texte = critere1(d, -1)
        print(f"Delta J_s (mouille - sec), {v} : {resume(d, 3)} ; {texte}")


# --- Calcul ----------------------------------------------------------------------------


def calculer(dossier: Path, processus: int) -> None:
    from viscocrowd.io.configuration import lire_configuration
    from viscocrowd.scenarios.campagne import contexte

    sortie = dossier / "bilan.json"
    if sortie.exists():
        raise SystemExit(f"{sortie} existe deja : choisir un autre dossier")
    ctx = contexte()
    configs = {
        "reference": lire_configuration(REFERENCE)["parametres"],
        "reaction": lire_configuration(REACTION)["parametres"],
    }
    cas = plan()
    # Les plus longs d'abord : dt/2, puis la partie A (porte saturee, departs etales).
    cas.sort(key=lambda c: (c[4] is None, c[0] != "A", c[0], c[5]))
    taches = [(parametres(configs, *c[:5]), c) for c in cas]
    entete = {"issue": 192, "contexte": ctx, "choix": CHOIX, "medianes": MEDIANES}
    resultats: list[dict] = []
    debut = time.perf_counter()
    with Pool(processus) as pool:
        for r in pool.imap_unordered(tache, taches, chunksize=1):
            resultats.append(r)
            sortie.write_text(
                json.dumps(entete | {"resultats": resultats}, indent=1), encoding="utf-8"
            )
            print(
                f"[{len(resultats):3d}/{len(taches)}] {r['partie']} {r['variante']} {r['sol']} "
                f"{r['valeur']} dt={r['dt']} graine {r['graine']} : {r['statut']}",
                flush=True,
            )
    duree = time.perf_counter() - debut
    sortie.write_text(
        json.dumps(entete | {"duree_s": duree, "resultats": resultats}, indent=1),
        encoding="utf-8",
    )
    print(f"\nCommit {ctx['code']}, {processus} processus, {duree:.0f} s\n")
    analyser(resultats)


if __name__ == "__main__":
    lecteur = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    lecteur.add_argument("chemin", type=Path)
    lecteur.add_argument("--analyser", action="store_true")
    lecteur.add_argument("--processus", type=int, default=7)
    args = lecteur.parse_args()
    if args.analyser:
        analyser(json.loads(args.chemin.read_text(encoding="utf-8"))["resultats"])
    else:
        calculer(args.chemin, args.processus)
    sys.exit(0)
