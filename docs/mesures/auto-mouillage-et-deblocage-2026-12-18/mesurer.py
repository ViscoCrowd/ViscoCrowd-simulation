"""Deux experiences complementaires sur dix graines : auto-mouillage de la porte et deblocage.

Volet A — Auto-mouillage progressif devant une porte saturee (`egouttage`, #165)
--------------------------------------------------------------------------------
Dans la reference a porte saturee (`largeur_porte = 0,8 m`, `largeur_mouillee = 3,0 m`),
les 17 m qui menent a la porte restent secs pendant toute l'evacuation : le mouille ne
retarde pas la porte (`Delta t100 = +0,48 s`, non confirme). Que se passe-t-il quand les
baigneurs transportent eux-memes l'eau du bassin jusqu'a la file de la porte
(`egouttage: {volume: 0.4, duree: 30.0, seuil: 0.05, pas: 0.1}`, parametres de
`experiments/demo/trainee-plage.yaml`, et variante a seuil plus haut `0.15 L/m^2`) ?
Critere (graines 1 a 10, appariees au temoin tout sec `porte08_sec`) : effet detecte si
`Delta t100 > 0` sur au moins 9 graines sur 10 (`p <= 0,021`). On compare aussi le flux de la
premiere moitie des sorties (sorties 1 a 50, plage encore partiellement seche) a celui de la
seconde moitie (sorties 50 a 100, abords de la porte mouilles par la foule).

Volet B — Deblocage des arches steriques par fluctuations dynamiques (`bruit_marche`)
-------------------------------------------------------------------------------------
Dans l'experience faster-is-slower sans regulation (`largeur_porte = 0,8 m`,
`temps_espacement: null`, `facteur_vitesse = 1,5`, #166 et #226), des arches steriques
bloquent definitivement la porte sur certaines graines du modele deterministe. On active les
fluctuations d'Ornstein-Uhlenbeck (`bruit_marche: {amplitude: sigma, correlation: 0.5}`) pour
`sigma in {0.0, 0.10, 0.20} m/s` sur sol sec et sur bande mouillee (graines 1 a 10), et l'on
releve le nombre d'evacuations completes, le plus long intervalle entre sorties et la fraction
de bouchons `P(Delta > 1,0 s)` (`observables.bouchage`).

Usage :
    python docs/mesures/auto-mouillage-et-deblocage-2026-12-18/mesurer.py
"""

from __future__ import annotations

import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from viscocrowd.io.configuration import lire_configuration
from viscocrowd.observables.bouchage import resumer
from viscocrowd.scenarios.balayage_piscine import _appliquer, temoin
from viscocrowd.scenarios.campagne import contexte, ecrire_json
from viscocrowd.scenarios.goulot import debit_seyfried
from viscocrowd.scenarios.piscine import SORTI, ParametresPiscine, simuler_piscine

RACINE = Path(__file__).resolve().parents[3]
DOSSIER = Path(__file__).resolve().parent
GRAINES = list(range(1, 11))


def _configurations() -> tuple[dict[str, dict], dict[str, dict]]:
    ref = lire_configuration(RACINE / "experiments/piscine.yaml")["parametres"]
    p08 = _appliquer(ref, "largeur_porte", 0.8)
    egout_005 = {"volume": 0.4, "duree": 30.0, "seuil": 0.05, "pas": 0.1}
    egout_015 = {"volume": 0.4, "duree": 30.0, "seuil": 0.15, "pas": 0.1}

    volet_a = {
        "temoin_sec": temoin(p08),
        "statique_3m": p08,
        "egouttage_seuil_005": p08 | {"egouttage": egout_005},
        "egouttage_seuil_015": p08 | {"egouttage": egout_015},
        "statique_20m": _appliquer(p08, "largeur_mouillee", 20.0),
    }

    sans_reg = p08 | {"temps_espacement": None, "duree": 180.0}
    sans_reg_sec = temoin(sans_reg)
    volet_b = {}
    for sigma in (0.0, 0.10, 0.20):
        opt = None if sigma == 0.0 else {"amplitude": sigma, "correlation": 0.5, "borne_sigma": 3.0}
        cle = f"{sigma:.2f}".replace(".", "p")
        volet_b[f"sec_sigma_{cle}"] = sans_reg_sec | {"bruit_marche": opt}
        volet_b[f"mouille_sigma_{cle}"] = sans_reg | {"bruit_marche": opt}

    return volet_a, volet_b


def _simuler_tache(tache: tuple[str, str, int, dict]) -> tuple[str, str, int, dict]:
    volet, cas, graine, params = tache
    p = ParametresPiscine(**params, graine=graine)
    r = simuler_piscine(p)
    non_sortis = int(np.sum(r.etats[-1] != SORTI))
    sorties_triees = np.sort(r.sorties[np.isfinite(r.sorties)])
    b = p.piscine.largeur_porte

    if non_sortis == 0 and sorties_triees.size == p.n_agents:
        t50 = float(r.temps_evacuation(0.5))
        t90 = float(r.temps_evacuation(0.9))
        t100 = float(r.temps_evacuation(1.0))
        js = float(debit_seyfried(sorties_triees, b))
        flux_1_50 = float(49.0 / (sorties_triees[49] - sorties_triees[0]))
        flux_50_100 = float(50.0 / (sorties_triees[99] - sorties_triees[49]))
    else:
        t50 = float(r.temps_evacuation(0.5))
        t90 = float("inf")
        t100 = float("inf")
        js = float("nan")
        flux_1_50 = float("nan")
        flux_50_100 = float("nan")

    bilan_bouchon = resumer(r.sorties, seuil_bouchon=1.0)
    frac_mouillee_fin = float(r.fraction_mouillee[-1]) if r.fraction_mouillee is not None else 0.0
    return (
        volet,
        cas,
        graine,
        {
            "t50": t50,
            "t90": t90,
            "t100": t100,
            "js": js,
            "flux_1_50": flux_1_50,
            "flux_50_100": flux_50_100,
            "non_sortis": non_sortis,
            "fraction_mouillee_fin": frac_mouillee_fin,
            "bouchage": bilan_bouchon,
            "violation": r.violation_paroi_max(),
        },
    )


def main() -> None:
    t0 = time.perf_counter()
    volet_a, volet_b = _configurations()
    taches = [("A", cas, g, params) for cas, params in volet_a.items() for g in GRAINES] + [
        ("B", cas, g, params) for cas, params in volet_b.items() for g in GRAINES
    ]

    n_proc = min(len(taches), max(1, (os.cpu_count() or 4) - 2))
    with Pool(processes=n_proc) as pool:
        bruts = pool.map(_simuler_tache, taches)

    ctx = contexte()
    code = ctx["code"]
    violation_max = max(d["violation"] for *_, d in bruts)
    lignes = [
        "Experiences : auto-mouillage de la porte (A) et deblocage par bruit dynamique (B)\n",
        f"Commit : {code['commit']} (modifications_locales={code['modifications_locales']})\n",
        f"Violation paroi max sur {len(bruts)} evacuations : {violation_max:.3e} m\n",
    ]

    # --- Volet A ---
    par_cas_a = {cas: {g: d for v, c, g, d in bruts if v == "A" and c == cas} for cas in volet_a}
    sec_a = par_cas_a["temoin_sec"]
    lignes.append(
        "\n== VOLET A : Auto-mouillage progressif devant la porte de 0,8 m (10 graines) =="
    )
    lignes.append(
        f"{'cas':<22} {'t50 (s)':>14} {'t100 (s)':>14} {'Dt50 vs sec':>16} "
        f"{'Dt100 vs sec':>16} {'flux 1-50':>10} {'flux 50-100':>12} {'plage mouil.':>13}"
    )
    resume_a = {}
    for cas in volet_a:
        t50s = np.array([par_cas_a[cas][g]["t50"] for g in GRAINES])
        t100s = np.array([par_cas_a[cas][g]["t100"] for g in GRAINES])
        dt50 = t50s - np.array([sec_a[g]["t50"] for g in GRAINES])
        dt100 = t100s - np.array([sec_a[g]["t100"] for g in GRAINES])
        f1 = np.array([par_cas_a[cas][g]["flux_1_50"] for g in GRAINES])
        f2 = np.array([par_cas_a[cas][g]["flux_50_100"] for g in GRAINES])
        fm = np.array([par_cas_a[cas][g]["fraction_mouillee_fin"] for g in GRAINES])
        n_pos50 = int(np.sum(dt50 > 0))
        n_pos100 = int(np.sum(dt100 > 0))
        lignes.append(
            f"{cas:<22} {np.mean(t50s):>7.2f}±{np.std(t50s, ddof=1):<5.2f} "
            f"{np.mean(t100s):>7.2f}±{np.std(t100s, ddof=1):<5.2f} "
            f"{np.mean(dt50):>+6.2f}±{np.std(dt50, ddof=1):<4.2f}({n_pos50:>2}/10) "
            f"{np.mean(dt100):>+6.2f}±{np.std(dt100, ddof=1):<4.2f}({n_pos100:>2}/10) "
            f"{np.mean(f1):>10.2f} {np.mean(f2):>12.2f} {100 * np.mean(fm):>11.1f} %"
        )
        resume_a[cas] = {
            "t50_moy": round(float(np.mean(t50s)), 3),
            "t100_moy": round(float(np.mean(t100s)), 3),
            "dt50_moy": round(float(np.mean(dt50)), 3),
            "dt50_std": round(float(np.std(dt50, ddof=1)), 3),
            "dt50_positifs": n_pos50,
            "dt100_moy": round(float(np.mean(dt100)), 3),
            "dt100_std": round(float(np.std(dt100, ddof=1)), 3),
            "dt100_positifs": n_pos100,
            "flux_1_50_moy": round(float(np.mean(f1)), 3),
            "flux_50_100_moy": round(float(np.mean(f2)), 3),
            "fraction_mouillee_fin_moy": round(float(np.mean(fm)), 4),
        }

    # --- Volet B ---
    par_cas_b = {cas: {g: d for v, c, g, d in bruts if v == "B" and c == cas} for cas in volet_b}
    lignes.append(
        "\n== VOLET B : Deblocage sans regulation (porte 0,8 m, panique 1,5, 10 graines) =="
    )
    lignes.append(
        f"{'cas':<20} {'completes':>10} {'t100 completes (s)':>20} "
        f"{'max Delta (s)':>16} {'P(Delta > 1 s)':>16}"
    )
    resume_b = {}
    for cas in volet_b:
        lots = [par_cas_b[cas][g] for g in GRAINES]
        completes = [x for x in lots if x["non_sortis"] == 0]
        n_comp = len(completes)
        max_iv = np.array([x["bouchage"]["max"] for x in lots])
        p_bouch = np.array([x["bouchage"]["p_bouchon"] for x in lots])
        if completes:
            t100_c = np.array([x["t100"] for x in completes])
            txt_t100 = (
                f"{np.mean(t100_c):>8.2f}±{np.std(t100_c, ddof=1) if n_comp > 1 else 0.0:<6.2f}"
            )
            t100_moy = round(float(np.mean(t100_c)), 3)
        else:
            txt_t100 = "       incomplet"
            t100_moy = None
        lignes.append(
            f"{cas:<20} {f'{n_comp}/10':>10} {txt_t100:>20} "
            f"{np.nanmean(max_iv):>8.2f}±{np.nanstd(max_iv, ddof=1):<6.2f} "
            f"{100 * np.nanmean(p_bouch):>14.2f} %"
        )
        resume_b[cas] = {
            "evacuations_completes": n_comp,
            "non_sortis_par_graine": [x["non_sortis"] for x in lots],
            "t100_completes_moy": t100_moy,
            "intervalle_max_moy": round(float(np.nanmean(max_iv)), 3),
            "p_bouchon_1s_moy": round(float(np.nanmean(p_bouch)), 4),
        }

    ecrire_json(
        DOSSIER / "bilan.json",
        {
            "version": 1,
            "contexte": ctx,
            "graines": GRAINES,
            "violation_paroi_max": violation_max,
            "volet_a_auto_mouillage": resume_a,
            "volet_b_deblocage_bruit": resume_b,
        },
    )
    lignes.append(f"\nTemps d'execution : {time.perf_counter() - t0:.1f} s\n")
    texte = "\n".join(lignes)
    print(texte, end="")
    (DOSSIER / "sortie.txt").write_text(texte, encoding="utf-8")


if __name__ == "__main__":
    main()
