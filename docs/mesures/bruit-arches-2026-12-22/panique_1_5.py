"""Test de signe sur le volet B du 18 decembre (panique 1,5), dont le bilan n'a que des moyennes.

Memes configurations que `auto-mouillage-et-deblocage-2026-12-18/mesurer.py`, sans bruit et a
sigma = 0,20 m/s, graines 1 a 10, 40 evacuations. Test ajoute APRES avoir vu les moyennes :
lecture exploratoire, pas un critere fixe d'avance.

Usage, depuis la racine du depot (arbre propre, environ 2 min sur 20 processus) :
    OPENBLAS_NUM_THREADS=1 python docs/mesures/bruit-arches-2026-12-22/panique_1_5.py
"""

from __future__ import annotations

import importlib.util
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from viscocrowd.observables.bouchage import intervalles_sorties
from viscocrowd.scenarios.campagne import contexte
from viscocrowd.scenarios.piscine import ParametresPiscine, simuler_piscine

DOSSIER = Path(__file__).resolve().parent
GRAINES = range(1, 11)


def _charger(chemin: Path):
    spec = importlib.util.spec_from_file_location(f"{chemin.parent.name}_{chemin.stem}", chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def simuler(cas: tuple[str, dict, int]) -> tuple[str, int, int, float, float]:
    nom, p, graine = cas
    sorties = simuler_piscine(ParametresPiscine(**p, graine=graine), archiver_tous=2000).sorties
    ecarts = intervalles_sorties(sorties)
    restants = int(np.sum(~np.isfinite(sorties)))
    return nom, graine, restants, float(ecarts.max()), float(np.mean(ecarts > 1.0))


def main() -> None:
    ctx = contexte()["code"]
    decembre = _charger(DOSSIER.parent / "auto-mouillage-et-deblocage-2026-12-18/mesurer.py")
    signe = _charger(DOSSIER / "mesurer.py").signe
    _, volet_b = decembre._configurations()
    cas = [n for n in volet_b if n.endswith(("0p00", "0p20"))]
    with Pool(20) as pool:
        lignes = pool.map(simuler, [(n, volet_b[n], g) for n in cas for g in GRAINES], chunksize=1)
    r = {(n, g): valeurs for n, g, *valeurs in lignes}
    texte = [
        f"commit {ctx['commit']}, modifications_locales = {ctx['modifications_locales']}",
        f"{len(r)} evacuations, incompletes : {sum(v[0] > 0 for v in r.values())}",
    ]
    for sol in ("sec", "mouille"):
        for i, nom, unite, k in ((1, "plus long intervalle", "s", 1), (2, "P(> 1 s)", "%", 100)):
            sans, avec = (
                k * np.array([r[f"{sol}_sigma_{s}", g][i] for g in GRAINES])
                for s in ("0p00", "0p20")
            )
            texte.append(
                f"{sol:<8} {nom:<21} {sans.mean():.2f} -> {avec.mean():.2f} {unite} ; "
                f"{signe(avec - sans)}"
            )
    (DOSSIER / "panique_1_5.txt").write_text(
        "\n".join(texte) + "\n", encoding="utf-8", newline="\n"
    )
    print("\n".join(texte))


if __name__ == "__main__":
    main()
