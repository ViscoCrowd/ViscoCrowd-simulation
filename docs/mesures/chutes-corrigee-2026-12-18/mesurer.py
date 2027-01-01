"""Remesure de la campagne exploratoire des chutes apres correction du couplage physique (#130).

Probleme corrige (commit f2bbbe1) :
Dans `scenarios/piscine.py`, `GestionnaireChutes.mettre_a_jour` recevait jusqu'ici la vitesse
desiree nominale non regulee (`2,01 m/s * e_plage`), en ignorant :
  1. la regulation vitesse-espacement `temps_espacement` de Tordeux et al. (2016) ;
  2. la deviation locale `vitesses_desirees_effectives` autour des corps au sol ;
  3. la navigation locale `vitesses_souhaitees` de Moussaid et al. (2011).

Cette omission creait une double inversion physique :
  - Glissades fictives a l'arret : un baigneur immobile (`v ~ 0`) bloque dans une file derriere
    son meneur (`U_eff ~ 0`) etait evalue avec `|2,01 - 0| / 0,5 = 4,02 > 3,3 m/s^2` a chaque pas
    d'attente. C'est ce qui expliquait l'anomalie non resolue du 16 novembre a `r_terre = r`
    (68,2 glissades contre 29,6 a `r_terre = 1,5 r`, docs/balayages-piscine.md l. 647) : a
    `r_terre = r`, les suivants faisaient la queue sur la ligne de bord au lieu d'etre devies.
  - Freinages d'urgence ignores : un baigneur rapide rencontrant une file arretee (`U_eff -> 0`)
    voyait `|2,01 - 2,01| / 0,5 = 0` au lieu de `|0 - 2,01| / 0,5 = 4,02 m/s^2`.

Protocole (graines 1 a 10, `experiments/piscine.yaml`) :
  - Volet A (`sans_rcof`) : `frottement_marche = None` (meme reference que le 16 novembre 2026),
    balayage de `lambda_chute` dans {0.5, 1.0, 2.0, 5.0} (a `r_terre = 1,5 r`) et de
    `facteur_rayon_terre` dans {1.0, 1.5, 2.0} (a `lambda_chute = 2,0 /s`).
  - Volet B (`reference_m7`) : `frottement_marche = 0,20` (reference finale M7), memes balayages
    sur {0.5, 1.0, 2.0} et `facteur_rayon_terre` dans {1.0, 1.5, 2.0}.

Usage :
    python docs/mesures/chutes-corrigee-2026-12-18/mesurer.py
"""

from __future__ import annotations

import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from viscocrowd.io.configuration import lire_configuration
from viscocrowd.scenarios.balayage_piscine import _appliquer, temoin
from viscocrowd.scenarios.campagne import contexte, ecrire_json
from viscocrowd.scenarios.goulot import debit_seyfried
from viscocrowd.scenarios.piscine import ParametresPiscine, simuler_piscine

RACINE = Path(__file__).resolve().parents[3]
DOSSIER = Path(__file__).resolve().parent
GRAINES = list(range(1, 11))


def _construire_cas() -> dict[str, dict]:
    ref_m7 = lire_configuration(RACINE / "experiments/piscine.yaml")["parametres"]
    ref_nov = ref_m7 | {"frottement_marche": None}

    cas: dict[str, dict] = {}
    cas["A_temoin_sec"] = temoin(_appliquer(ref_nov, "lambda_chute", 2.0))
    for lc in (0.5, 1.0, 2.0, 5.0):
        cas[f"A_lc_{lc:g}"] = _appliquer(ref_nov, "lambda_chute", lc)
    for rt in (1.0, 2.0):
        p = _appliquer(_appliquer(ref_nov, "lambda_chute", 2.0), "facteur_rayon_terre", rt)
        cas[f"A_rt_{rt:g}"] = p

    cas["B_temoin_sec"] = temoin(_appliquer(ref_m7, "lambda_chute", 2.0))
    for lc in (0.5, 1.0, 2.0):
        cas[f"B_lc_{lc:g}"] = _appliquer(ref_m7, "lambda_chute", lc)
    for rt in (1.0, 2.0):
        p = _appliquer(_appliquer(ref_m7, "lambda_chute", 2.0), "facteur_rayon_terre", rt)
        cas[f"B_rt_{rt:g}"] = p
    return cas


def _simuler_un(tache: tuple[str, int, dict]) -> tuple[str, int, dict]:
    nom, graine, params = tache
    p = ParametresPiscine(**params, graine=graine)
    r = simuler_piscine(p)
    r.projection.verifier_convergence()
    restants = int(np.sum(~np.isfinite(r.sorties)))
    t50 = r.temps_evacuation(0.5)
    t90 = r.temps_evacuation(0.9)
    t100 = r.temps_evacuation(1.0)
    debit = (
        float(debit_seyfried(r.sorties, p.piscine.largeur_porte)) if not restants else float("nan")
    )

    norme_v = np.hypot(r.v[..., 0], r.v[..., 1])
    glissades = 0
    glissades_quasi_arret = 0
    domino = 0
    bousculade = 0
    for c in r.chutes:
        if c.cause == "glissade":
            glissades += 1
            k = int(np.searchsorted(r.t, c.instant - 1e-9))
            if float(norme_v[k, c.agent]) < 0.05:
                glissades_quasi_arret += 1
        elif c.cause == "domino":
            domino += 1
        elif c.cause == "bousculade":
            bousculade += 1

    return (
        nom,
        graine,
        {
            "t50": t50,
            "t90": t90,
            "t100": t100,
            "debit": debit,
            "non_sortis": restants,
            "glissades": glissades,
            "glissades_quasi_arret": glissades_quasi_arret,
            "domino": domino,
            "bousculade": bousculade,
            "violation": float(r.violation_paroi_max()),
        },
    )


def _resume(lignes: list[dict], temoins: list[dict]) -> dict:
    def _ms(vals: list[float]) -> tuple[float, float]:
        arr = np.asarray(vals, dtype=float)
        return round(float(np.mean(arr)), 3), round(float(np.std(arr, ddof=1)), 3)

    dt50 = [m["t50"] - s["t50"] for m, s in zip(lignes, temoins, strict=True)]
    dt100 = [m["t100"] - s["t100"] for m, s in zip(lignes, temoins, strict=True)]
    return {
        "glissades_moy": round(float(np.mean([x["glissades"] for x in lignes])), 2),
        "glissades_quasi_arret_moy": round(
            float(np.mean([x["glissades_quasi_arret"] for x in lignes])), 2
        ),
        "domino_moy": round(float(np.mean([x["domino"] for x in lignes])), 2),
        "total_chutes_moy": round(
            float(np.mean([x["glissades"] + x["domino"] + x["bousculade"] for x in lignes])), 2
        ),
        "t100_moy_sd": _ms([x["t100"] for x in lignes]),
        "delta_t50_moy_sd": _ms(dt50),
        "delta_t100_moy_sd": _ms(dt100),
        "graines_delta_t100_positif": int(sum(d > 0.0 for d in dt100)),
        "non_sortis_total": int(sum(x["non_sortis"] for x in lignes)),
        "violation_max": float(max(x["violation"] for x in lignes)),
    }


def main() -> None:
    debut = time.perf_counter()
    cas = _construire_cas()
    taches = [(nom, g, params) for nom, params in cas.items() for g in GRAINES]
    n_proc = min(30, os.cpu_count() or 4)

    bruts: dict[str, dict[int, dict]] = {nom: {} for nom in cas}
    with Pool(processes=n_proc) as pool:
        for nom, g, res in pool.imap_unordered(_simuler_un, taches):
            bruts[nom][g] = res

    ordonnes = {nom: [bruts[nom][g] for g in GRAINES] for nom in cas}
    resumes = {}
    for nom in cas:
        tem = ordonnes["A_temoin_sec"] if nom.startswith("A_") else ordonnes["B_temoin_sec"]
        resumes[nom] = _resume(ordonnes[nom], tem)

    # Alias explicite pour r_terre = 1.5 (identique a lc = 2.0)
    resumes["A_rt_1.5"] = resumes["A_lc_2"]
    resumes["B_rt_1.5"] = resumes["B_lc_2"]

    duree = round(time.perf_counter() - debut, 2)
    ctx = contexte()
    bilan = {
        "version": 1,
        "experience": "chutes_corrigee_vitesse_desiree_regulee",
        "graines": GRAINES,
        "duree_calcul_s": duree,
        "contexte": ctx,
        "resumes": resumes,
        "bruts": ordonnes,
    }
    ecrire_json(DOSSIER / "resultats.json", bilan)

    entete = (
        "Cas            | Gliss. (v<0.05) | Domino | Total | t100 (s)        "
        "| Delta t50 (s)   | Delta t100 (s)  | >0"
    )
    trait = (
        "---------------+-----------------+--------+-------+-----------------"
        "+-----------------+-----------------+----"
    )
    lignes_txt = [
        f"Campagne chutes corrigee (commit {ctx['code']['commit']}, "
        f"modifications_locales={ctx['code']['modifications_locales']}, {duree:.1f} s)",
        "",
        "=== VOLET A : sans frottement_marche (comparaison directe au 16 novembre 2026) ===",
        entete,
        trait,
    ]
    ordre_a = (
        "A_temoin_sec",
        "A_lc_0.5",
        "A_lc_1",
        "A_lc_2",
        "A_lc_5",
        "A_rt_1",
        "A_rt_1.5",
        "A_rt_2",
    )
    for cle in ordre_a:
        r = resumes[cle]
        t100_m, t100_s = r["t100_moy_sd"]
        d50_m, d50_s = r["delta_t50_moy_sd"]
        d100_m, d100_s = r["delta_t100_moy_sd"]
        g_m, g_a = r["glissades_moy"], r["glissades_quasi_arret_moy"]
        lignes_txt.append(
            f"{cle:<14} | {g_m:5.1f} ({g_a:4.1f})    | "
            f"{r['domino_moy']:6.1f} | {r['total_chutes_moy']:5.1f} | "
            f"{t100_m:6.2f} +- {t100_s:5.2f} | {d50_m:+6.2f} +- {d50_s:4.2f} | "
            f"{d100_m:+6.2f} +- {d100_s:5.2f} | {r['graines_delta_t100_positif']:2d}/10"
        )

    lignes_txt.extend(
        [
            "",
            "=== VOLET B : reference finale M7 (frottement_marche = 0.20) ===",
            entete,
            trait,
        ]
    )
    ordre_b = ("B_temoin_sec", "B_lc_0.5", "B_lc_1", "B_lc_2", "B_rt_1", "B_rt_1.5", "B_rt_2")
    for cle in ordre_b:
        r = resumes[cle]
        t100_m, t100_s = r["t100_moy_sd"]
        d50_m, d50_s = r["delta_t50_moy_sd"]
        d100_m, d100_s = r["delta_t100_moy_sd"]
        g_m, g_a = r["glissades_moy"], r["glissades_quasi_arret_moy"]
        lignes_txt.append(
            f"{cle:<14} | {g_m:5.1f} ({g_a:4.1f})    | "
            f"{r['domino_moy']:6.1f} | {r['total_chutes_moy']:5.1f} | "
            f"{t100_m:6.2f} +- {t100_s:5.2f} | {d50_m:+6.2f} +- {d50_s:4.2f} | "
            f"{d100_m:+6.2f} +- {d100_s:5.2f} | {r['graines_delta_t100_positif']:2d}/10"
        )

    texte = "\n".join(lignes_txt) + "\n"
    (DOSSIER / "sortie.txt").write_text(texte, encoding="utf-8")
    print(texte)


if __name__ == "__main__":
    main()
