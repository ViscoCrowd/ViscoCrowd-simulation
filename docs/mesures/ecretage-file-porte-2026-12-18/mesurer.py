"""Diagnostic direct des accelerations ecretees sur la plage et devant la porte (graines 1 a 10).

Question ouverte par le rapport (§ 6.3, § 6.4 et § 7.3) :
L'effet inertiel du carrelage mouille devant la porte saturee provient-il de la RELANCE
(repartir de l'arret ou d'un ralentissement dans la file), du FREINAGE (ne pas pouvoir ralentir
assez tot derriere son meneur) ou du VIRAGE (contourner le coin du bassin) ?

Protocole fige avant le calcul (graines 1 a 10, `observables.ecretage.analyser_ecretage`) :
  - On mesure la duree ecretee (en pers.s) et l'impulsion perdue (en pers.m/s) par regime
    (`relance`, `freinage`, `virage`) a la fois sur TOUTE LA PLAGE et dans la ZONE DE LA PORTE
    (`zone_porte`, rectangle de 1,8 x 2,0 m a 0,2 m du mur).
  - Cinq configurations comparees sur les memes dix populations :
      1. `e1_sec_12`         : temoin sec, porte 1,2 m ;
      2. `e2_mouille_3m_12`  : reference E2 (bande mouillee 3 m, porte 1,2 m) ;
      3. `porte08_sec`       : temoin sec, porte saturee 0,8 m ;
      4. `porte08_mouille20` : carrelage mouille de reference jusqu'a la porte 0,8 m
                               (`a_max_eff = 1,34 m/s^2`) ;
      5. `porte08_a1`        : plage tres glissante jusqu'a la porte 0,8 m
                               (`a_max = 1,0 m/s^2`, `frottement_marche = 0`).
  - Produit aussi la carte spatiale `carte_ecretage_porte_saturee.png` sur la graine 1 du cas 4.

Usage :
    python docs/mesures/ecretage-file-porte-2026-12-18/mesurer.py
"""

from __future__ import annotations

import os
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from viscocrowd.io.configuration import lire_configuration
from viscocrowd.observables.ecretage import REGIMES_ECRETAGE, analyser_ecretage
from viscocrowd.scenarios.balayage_piscine import _appliquer, temoin
from viscocrowd.scenarios.campagne import contexte, ecrire_json
from viscocrowd.scenarios.diagramme_piscine import zone_porte
from viscocrowd.scenarios.experience import executer_configuration
from viscocrowd.scenarios.piscine import ParametresPiscine, simuler_piscine
from viscocrowd.viz.ecretage import figure_ecretage

RACINE = Path(__file__).resolve().parents[3]
DOSSIER = Path(__file__).resolve().parent
GRAINES = list(range(1, 11))


def _configurations() -> dict[str, dict]:
    ref = lire_configuration(RACINE / "experiments/piscine.yaml")["parametres"]
    p08 = _appliquer(ref, "largeur_porte", 0.8)
    p08_m20 = _appliquer(p08, "largeur_mouillee", 20.0)
    p08_a1 = _appliquer(_appliquer(p08_m20, "adherence_mouille", 1.0), "frottement_marche", 0.0)
    return {
        "e1_sec_12": temoin(ref),
        "e2_mouille_3m_12": ref,
        "porte08_sec": temoin(p08),
        "porte08_mouille20": p08_m20,
        "porte08_a1": p08_a1,
    }


def _evaluer(tache: tuple[str, int, dict]) -> tuple[str, int, dict]:
    cas, graine, params = tache
    p = ParametresPiscine(**params, graine=graine)
    r = simuler_piscine(p)
    b_plage = analyser_ecretage(r, zone=None, pas=0.25)
    b_porte = analyser_ecretage(r, zone=zone_porte(p.piscine), pas=0.25)
    return (
        cas,
        graine,
        {
            "violation": r.violation_paroi_max(),
            "plage": {
                "duree_plage": b_plage.duree_plage,
                "duree_ecretee": b_plage.duree_ecretee,
                "impulsion_perdue": b_plage.impulsion_perdue,
            },
            "porte": {
                "duree_plage": b_porte.duree_plage,
                "duree_ecretee": b_porte.duree_ecretee,
                "impulsion_perdue": b_porte.impulsion_perdue,
            },
        },
    )


def main() -> None:
    t0 = time.perf_counter()
    configs = _configurations()
    taches = [(cas, g, params) for cas, params in configs.items() for g in GRAINES]
    n_proc = min(len(taches), max(1, (os.cpu_count() or 4) - 2))
    with Pool(processes=n_proc) as pool:
        bruts = pool.map(_evaluer, taches)

    ctx = contexte()
    code = ctx["code"]
    violation_max = max(d["violation"] for _, _, d in bruts)
    lignes = [
        "Diagnostic des accelerations ecretees (10 graines, pers.s par evacuation)\n",
        f"Commit : {code['commit']} (modifications_locales={code['modifications_locales']})\n",
        f"Violation paroi max : {violation_max:.3e} m\n",
    ]

    resume_json: dict[str, dict] = {}
    for zone_cle, titre_zone in (
        ("plage", "TOUTE LA PLAGE"),
        ("porte", "ZONE PORTE (1,8 x 2,0 m)"),
    ):
        lignes.append(f"\n== {titre_zone} ==")
        lignes.append(
            f"{'cas':<20} {'marche (pers.s)':>16} {'relance':>15} {'freinage':>15} "
            f"{'virage':>15} {'part relance':>13}"
        )
        for cas in configs:
            lots = [d[zone_cle] for c, _, d in bruts if c == cas]
            marche = np.array([x["duree_plage"] for x in lots])
            par_reg = {
                reg: np.array([x["duree_ecretee"][reg] for x in lots]) for reg in REGIMES_ECRETAGE
            }
            imp_reg = {
                reg: np.array([x["impulsion_perdue"][reg] for x in lots])
                for reg in REGIMES_ECRETAGE
            }
            tot = sum(float(np.mean(v)) for v in par_reg.values())
            part_rel = (100.0 * float(np.mean(par_reg["relance"])) / tot) if tot > 1e-9 else 0.0
            lignes.append(
                f"{cas:<20} {np.mean(marche):>8.1f}±{np.std(marche, ddof=1):<6.1f} "
                f"{np.mean(par_reg['relance']):>7.2f}±{np.std(par_reg['relance'], ddof=1):<5.2f} "
                f"{np.mean(par_reg['freinage']):>7.2f}±{np.std(par_reg['freinage'], ddof=1):<5.2f} "
                f"{np.mean(par_reg['virage']):>7.2f}±{np.std(par_reg['virage'], ddof=1):<5.2f} "
                f"{part_rel:>11.1f} %"
            )
            resume_json.setdefault(cas, {})[zone_cle] = {
                "duree_plage_moy": round(float(np.mean(marche)), 3),
                "duree_plage_std": round(float(np.std(marche, ddof=1)), 3),
                "duree_ecretee_moy": {
                    r: round(float(np.mean(par_reg[r])), 3) for r in REGIMES_ECRETAGE
                },
                "duree_ecretee_std": {
                    r: round(float(np.std(par_reg[r], ddof=1)), 3) for r in REGIMES_ECRETAGE
                },
                "impulsion_perdue_moy": {
                    r: round(float(np.mean(imp_reg[r])), 3) for r in REGIMES_ECRETAGE
                },
                "part_relance_pct": round(part_rel, 2),
            }

    # Carte spatiale sur la graine 1 de porte08_mouille20 via une archive temporaire
    with tempfile.TemporaryDirectory() as tmp:
        archive_tmp = Path(tmp) / "p08_m20.npz"
        donnees_fig = executer_configuration(
            RACINE / "experiments/piscine.yaml",
            archive_tmp,
            fixes={"largeur_porte": 0.8, "largeur_mouillee": 20.0},
        )
        fig, _ = figure_ecretage(donnees_fig, pas=0.25, style="rapport")
    chemin_img = DOSSIER / "carte_ecretage_porte_saturee.png"
    fig.savefig(chemin_img, dpi=200)
    plt.close(fig)

    ecrire_json(
        DOSSIER / "bilan.json",
        {
            "version": 1,
            "contexte": ctx,
            "graines": GRAINES,
            "violation_paroi_max": violation_max,
            "resume": resume_json,
        },
    )
    lignes.append(f"\nCarte : {chemin_img.name}")
    lignes.append(f"Temps d'execution : {time.perf_counter() - t0:.1f} s\n")
    texte = "\n".join(lignes)
    print(texte, end="")
    (DOSSIER / "sortie.txt").write_text(texte, encoding="utf-8")


if __name__ == "__main__":
    main()
