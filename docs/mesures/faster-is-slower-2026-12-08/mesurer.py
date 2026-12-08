"""#191 : faster-is-slower devant une porte saturee, relance sur les graines 1 a 10.

Question, ecrite avant le calcul. Le balayage du 17 novembre (#166, 5 graines 20262027 a
20262031) laissait deux signes sans conclusion possible, puisqu'un test de signe exact ne
descend pas sous p = 0,06 avec cinq graines :
  Q1. sans regulation vitesse-espacement, t100 remonte-t-il entre les paniques 2,5 et 3
      (signature du faster-is-slower) ? Et avec la regulation, reste-t-il sans remontee ?
  Q2. sans regulation, a panique 1, le temoin sec se fige-t-il plus souvent que le mouille
      (2 graines sur 5 contre 0 dans #166) ?

Protocole : la reference actuelle (`experiments/piscine.yaml`, donc avec le frottement de
marche de #214, absent de #166), porte de 0,8 m, 150 baigneurs, dt = 0,005 s, duree 180 s.
Panique (facteur_vitesse) 1 ; 1,5 ; 2 ; 2,5 ; 3. Graines 1 a 10. Deux series :
  - "avec" : la reference telle quelle (temps_espacement = 0,35 s) ;
  - "sans" : la meme, temps_espacement = null.
Chaque evacuation mouillee a son temoin sec (`temoin` de balayer-piscine, meme graine).

Comptage a part, sans rien retirer des resultats bruts :
  - "complete" : tous sortis avant 180 s ;
  - "incomplete" : au moins un baigneur encore dedans a 180 s (un bouchon ne se defait
    jamais dans ce modele, #166) ; t100 vaut alors +inf ;
  - "non_convergee" : la projection n'a pas converge (enregistree avec son message).
Les instants de sortie de chaque evacuation sont gardes dans bilan.json : ils donnent la
distribution des intervalles entre sorties (`observables.bouchage`, celle de
`viscocrowd bouchons`).

Criteres, fixes avant le calcul :
  Q1. Pour chaque serie et chaque sol, ecart apparie d = t100(3) - t100(2,5), graine par
      graine. Une evacuation incomplete compte +inf : d = +inf si seule celle a 3 l'est,
      -inf si seule celle a 2,5 l'est ; si les deux le sont, la graine est une egalite.
      On applique le critere 1 du § 3 de `criteres-acceptation.md` : egalites (|d| < 1e-9 s)
      ecartees ; sur les n restantes, n >= 8, au plus une contraire pour n = 9 ou 10, aucune
      pour n = 8 ; n < 8 : pas de conclusion. On donne aussi la mediane de d sur les graines
      ou les deux t100 sont finis. Le meme calcul est fait sur t90.
      Comme dans tout balayage, le resultat reste EXPLORATOIRE (§ 3) : il est decrit avec son
      decompte de graines et son p. Pour entrer en conclusion du rapport, il devra etre
      confirme sur les graines 11 a 20, avec les memes criteres.
  Q2. Pour chaque serie et chaque panique : nombre d'evacuations incompletes, sec et mouille.
      Sur les paires discordantes (une seule des deux incomplete), test de signe exact avec
      la meme regle (n >= 8 discordantes requises) : avec 10 graines, on s'attend a ne pas
      pouvoir conclure, et on l'ecrira tel quel.
  Description, sans critere : t50, t90, t100 (mediane, moyenne et ecart-type sur les
  evacuations completes), Delta t100 mouille - sec apparie, et les intervalles entre sorties
  (mediane, P(Delta > 1 s), plus long), par serie, sol et panique.

Usage, depuis la racine du depot (arbre propre, la provenance est enregistree) :
    OPENBLAS_NUM_THREADS=1 python docs/mesures/faster-is-slower-2026-12-08/mesurer.py \
        experiments/piscine.yaml docs/mesures/faster-is-slower-2026-12-08 [--processus 7]
Relire seulement l'analyse d'un bilan existant :
    python docs/mesures/faster-is-slower-2026-12-08/mesurer.py --analyser \
        docs/mesures/faster-is-slower-2026-12-08/bilan.json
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

PANIQUES = (1.0, 1.5, 2.0, 2.5, 3.0)
GRAINES = tuple(range(1, 11))
FIXES = {"largeur_porte": 0.8, "n_agents": 150, "dt": 0.005}
SERIES = {"avec": None, "sans": {"temps_espacement": None}}  # None : la reference telle quelle
SOLS = ("mouille", "sec")
SEUIL_BOUCHON = 1.0  # s, celui de `viscocrowd bouchons` par defaut


def parametres(base: dict, serie: str, sol: str, panique: float) -> dict:
    from viscocrowd.scenarios.balayage_piscine import appliquer_fixes, temoin

    p = appliquer_fixes(base, FIXES | {"facteur_vitesse": panique})
    if SERIES[serie]:
        p = p | SERIES[serie]
    return temoin(p) if sol == "sec" else p


def fini(x: float) -> float | None:
    return float(x) if math.isfinite(x) else None


def tache(cas: tuple) -> dict:
    from viscocrowd.geometry.projection import ProjectionNonConvergee
    from viscocrowd.scenarios.piscine import ParametresPiscine, simuler_piscine

    p, serie, sol, panique, graine = cas
    entete = {"serie": serie, "sol": sol, "panique": panique, "graine": graine}
    debut = time.perf_counter()
    try:
        # Seuls les instants de sortie servent : premier et dernier pas archives.
        r = simuler_piscine(
            ParametresPiscine(**p, graine=graine), archiver_tous=math.ceil(p["duree"] / p["dt"])
        )
        r.projection.verifier_convergence()
    except ProjectionNonConvergee as erreur:
        return entete | {
            "statut": "non_convergee",
            "erreur": str(erreur),
            "calcul_s": time.perf_counter() - debut,
        }
    restants = int(np.sum(~np.isfinite(r.sorties)))
    return entete | {
        "statut": "incomplete" if restants else "complete",
        "t50": fini(r.temps_evacuation(0.5)),
        "t90": fini(r.temps_evacuation(0.9)),
        "t100": fini(r.temps_evacuation(1.0)),
        "non_sortis": restants,
        "chutes": len(r.chutes),
        "sorties": [fini(s) for s in r.sorties],
        "calcul_s": time.perf_counter() - debut,
    }


# --- Analyse ---------------------------------------------------------------------------


def p_signe(n: int, contraires: int) -> float:
    """p bilateral exact du test de signe."""
    if n == 0:
        return 1.0
    q = min(contraires, n - contraires)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(q + 1)) / 2**n)


def juger(d: np.ndarray) -> str:
    """Critere 1 du § 3 ; NaN (deux incompletes) et |d| < 1e-9 sont des egalites."""
    d = d[~np.isnan(d)]
    d = d[np.abs(d) >= 1e-9]
    n, pos = d.size, int(np.sum(d > 0))
    contraires = min(pos, n - pos)
    sens = "hausse" if pos > n - pos else "baisse" if pos < n - pos else "aucun sens"
    p = p_signe(n, contraires)
    if n < 8:
        regle = "n < 8 : pas de conclusion"
    elif contraires <= (0 if n == 8 else 1):
        regle = "passe le critere 1"
    else:
        regle = "ne passe pas le critere 1"
    return f"{sens} sur {max(pos, n - pos)}/{n} (p = {p:.3f}) : {regle}"


def valeur(r: dict, cle: str) -> float:
    """+inf pour une evacuation incomplete ou un seuil non atteint, NaN si non convergee."""
    if r["statut"] == "non_convergee":
        return math.nan
    return math.inf if r[cle] is None else r[cle]


def resume(x: np.ndarray) -> str:
    finis = x[np.isfinite(x)]
    if finis.size == 0:
        return "—"
    ecart = np.std(finis, ddof=1) if finis.size > 1 else 0.0
    return f"{np.median(finis):6.2f} | {np.mean(finis):6.2f} ± {ecart:5.2f} ({finis.size})"


def analyser(resultats: list[dict]) -> None:
    from viscocrowd.observables.bouchage import intervalles_sorties, survie

    np.seterr(invalid="ignore")  # inf - inf : deux evacuations incompletes, une egalite (NaN)
    table = {(r["serie"], r["sol"], r["panique"], r["graine"]): r for r in resultats}

    def serie_de(serie, sol, panique, cle):
        return np.array([valeur(table[serie, sol, panique, g], cle) for g in GRAINES])

    print("1. Evacuations : statut, et t100 en s (mediane | moyenne ± ecart (n completes))")
    print("serie | sol | panique | completes | incompletes | non conv. | non sortis | t100")
    for serie in SERIES:
        for sol in SOLS:
            for panique in PANIQUES:
                rs = [table[serie, sol, panique, g] for g in GRAINES]
                statuts = [r["statut"] for r in rs]
                non_sortis = sum(r.get("non_sortis", 0) for r in rs)
                print(
                    f"{serie} | {sol} | {panique:g} | {statuts.count('complete')} | "
                    f"{statuts.count('incomplete')} | {statuts.count('non_convergee')} | "
                    f"{non_sortis} | {resume(serie_de(serie, sol, panique, 't100'))}"
                )

    print("\n2. Q1, faster-is-slower : d = t(3) - t(2,5), apparie graine par graine")
    for serie in SERIES:
        for sol in SOLS:
            for cle in ("t100", "t90"):
                a = serie_de(serie, sol, 3.0, cle)
                b = serie_de(serie, sol, 2.5, cle)
                d = a - b
                finis = d[np.isfinite(d)]
                mediane = f"{np.median(finis):+.2f} s sur {finis.size}" if finis.size else "—"
                details = " ".join("inc" if not np.isfinite(x) else f"{x:+.1f}" for x in d)
                print(f"{serie} | {sol} | {cle} : {juger(d)} ; mediane {mediane} ; [{details}]")

    print("\n3. Q2, bouchages : incompletes sec / mouille, et paires discordantes")
    for serie in SERIES:
        for panique in PANIQUES:
            sec = np.array(
                [table[serie, "sec", panique, g]["statut"] == "incomplete" for g in GRAINES]
            )
            mou = np.array(
                [table[serie, "mouille", panique, g]["statut"] == "incomplete" for g in GRAINES]
            )
            sec_seul, mou_seul = int(np.sum(sec & ~mou)), int(np.sum(mou & ~sec))
            n = sec_seul + mou_seul
            regle = (
                "n < 8 : pas de conclusion"
                if n < 8
                else juger(np.array([1.0] * sec_seul + [-1.0] * mou_seul))
            )
            print(
                f"{serie} | panique {panique:g} : sec {int(sec.sum())}/10, mouille "
                f"{int(mou.sum())}/10 ; discordantes : sec seul {sec_seul}, mouille seul "
                f"{mou_seul} ; {regle}"
            )

    print("\n4. Delta t100 mouille - sec, apparie (exploratoire)")
    for serie in SERIES:
        for panique in PANIQUES:
            d = serie_de(serie, "mouille", panique, "t100") - serie_de(
                serie, "sec", panique, "t100"
            )
            finis = d[np.isfinite(d)]
            mediane = f"{np.median(finis):+.2f} s sur {finis.size}" if finis.size else "—"
            print(f"{serie} | panique {panique:g} : {juger(d)} ; mediane {mediane}")

    print(f"\n5. Intervalles entre sorties (toutes graines regroupees, seuil {SEUIL_BOUCHON:g} s)")
    for serie in SERIES:
        for sol in SOLS:
            for panique in PANIQUES:
                rs = [table[serie, sol, panique, g] for g in GRAINES]
                listes = [
                    np.array([np.nan if s is None else s for s in r["sorties"]])
                    for r in rs
                    if r["statut"] != "non_convergee"
                ]
                intervalles = np.concatenate([intervalles_sorties(s) for s in listes])
                if intervalles.size == 0:
                    print(f"{serie} | {sol} | {panique:g} : aucun intervalle")
                    continue
                p = survie(intervalles, np.array([SEUIL_BOUCHON]))[0]
                print(
                    f"{serie} | {sol} | {panique:g} : mediane {np.median(intervalles):.3f} s, "
                    f"P(Delta > {SEUIL_BOUCHON:g} s) = {p:.4f}, plus long {intervalles.max():.2f} s"
                )


# --- Calcul ----------------------------------------------------------------------------


def calculer(configuration: Path, dossier: Path, processus: int) -> None:
    from viscocrowd.io.configuration import lire_configuration
    from viscocrowd.scenarios.campagne import contexte

    sortie = dossier / "bilan.json"
    if sortie.exists():
        raise SystemExit(f"{sortie} existe deja : choisir un autre dossier")
    ctx = contexte()
    base = lire_configuration(configuration)["parametres"]
    # Les plus longs d'abord (sans regulation, faible ou forte panique) : la file se vide mieux.
    ordre = {"sans": 0, "avec": 1}
    cas = sorted(
        (
            (parametres(base, serie, sol, panique), serie, sol, panique, graine)
            for serie in SERIES
            for sol in SOLS
            for panique in PANIQUES
            for graine in GRAINES
        ),
        key=lambda c: (ordre[c[1]], abs(c[3] - 2.0) * -1, c[2], c[4]),
    )
    entete = {
        "issue": 191,
        "configuration": str(configuration),
        "fixes": FIXES,
        "series": {k: v or "reference" for k, v in SERIES.items()},
        "paniques": PANIQUES,
        "graines": GRAINES,
        "contexte": ctx,
    }
    resultats: list[dict] = []
    debut = time.perf_counter()
    with Pool(processus) as pool:
        for r in pool.imap_unordered(tache, cas, chunksize=1):
            resultats.append(r)
            sortie.write_text(
                json.dumps(entete | {"resultats": resultats}, indent=1), encoding="utf-8"
            )
            print(
                f"[{len(resultats):3d}/{len(cas)}] {r['serie']} {r['sol']} panique "
                f"{r['panique']:g} graine {r['graine']} : {r['statut']}, "
                f"{r['calcul_s']:.0f} s",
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
    lecteur.add_argument("chemins", nargs="+", type=Path)
    lecteur.add_argument("--analyser", action="store_true")
    lecteur.add_argument("--processus", type=int, default=7)
    args = lecteur.parse_args()
    if args.analyser:
        analyser(json.loads(args.chemins[0].read_text(encoding="utf-8"))["resultats"])
    else:
        calculer(args.chemins[0], args.chemins[1], args.processus)
    sys.exit(0)
