"""Le frottement de marche (#201, #214) change-t-il le diagramme fondamental de l'anneau (M8) ?

Question, ecrite avant le calcul. Depuis #214, E0 et la piscine retirent de l'adherence des
sols de marche la part que la marche consomme deja : a_max = 5,9 - 0,20 x 9,81 = 3,94 m/s^2
sur le sec. L'anneau (`experiments/anneau.yaml`) garde l'adherence entiere, alors qu'il
reprend les parametres de marche de E0. Avant la campagne de S10, faut-il l'aligner, et
cela change-t-il les chiffres publies de M8 ?

Attendu : sur E0, les 150 debits sont identiques au bit pres (#214), car l'acceleration
voulue reste sous le plafond reduit (v0 / tau = 2,68 m/s^2 < 3,94). L'anneau a les memes
v0 et tau, plus le terme centripete (v^2 / R, environ 0,3 m/s^2 a R = 6 m) : on attend la
meme chose, mais les contacts denses et le depart desordonne peuvent demander davantage.

Protocole : sec de `anneau.yaml` tel quel, puis avec `avec_frottement_marche(sec, 0.20)`,
memes graines, meme code. Deux series :
  A. reference de M8 (16 novembre) : depart en voies, N = 19 a 339 (0,25 a 4,5 pers/m^2),
     graines 1 a 10 ;
  B. variantes de #167 (20 novembre) : `desordonne`, `dispersee` (0,26 m/s) et les deux,
     N = 38 a 188, graines 1 a 10.

Criteres, fixes avant le calcul, pour chaque cas (serie, variante, N, graine) :
  - « identique » si la serie de vitesse moyenne et les distances au centre archivees sont
    egales au bit pres avec et sans frottement ;
  - sinon, on donne |delta v| sur la fenetre [30 ; 60] s, et on le compare a l'ecart-type
    entre graines de la meme ligne.
Lecture : si tout est identique, aligner `anneau.yaml` sur E0 ne change aucun chiffre publie.
Sinon, M8 doit etre refait sur la configuration alignee, et la difference est a ecrire.

Usage, depuis la racine du depot (arbre propre) :
    python docs/mesures/frottement-anneau-2026-12-01/mesurer.py experiments/anneau.yaml \
        docs/mesures/frottement-anneau-2026-12-01
"""

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from viscocrowd.io.configuration import lire_configuration
from viscocrowd.model.milieu import Milieu, ParametresMilieu, avec_frottement_marche
from viscocrowd.scenarios.anneau import parametres_anneau, simuler_anneau
from viscocrowd.scenarios.campagne import contexte

FROTTEMENT = 0.20  # RCOF de la marche, celui de piscine.yaml et goulot.yaml (#214)
GRAINES = tuple(range(1, 11))
SERIES = {
    "A": {
        "effectifs": (19, 38, 75, 113, 151, 188, 226, 264, 302, 339),
        "variantes": {"voies": {}},
    },
    "B": {
        "effectifs": (38, 75, 113, 151, 188),
        "variantes": {
            "desordonne": {"depart": "desordonne"},
            "dispersee": {"dispersion_vitesse": 0.26},
            "desordonne_dispersee": {"depart": "desordonne", "dispersion_vitesse": 0.26},
        },
    },
}


def simuler(cas):
    serie, variante, n, graine = cas
    configuration = lire_configuration(Path(sys.argv[1]))
    options = SERIES[serie]["variantes"][variante]
    sec = ParametresMilieu(**configuration["parametres"]["sec"])
    reduit = avec_frottement_marche({Milieu.SEC: sec}, FROTTEMENT)[Milieu.SEC]
    resultats = {}
    debut = time.perf_counter()
    for nom, milieu in (("sans", sec), ("avec", reduit)):
        p = parametres_anneau(configuration, n_agents=n, graine=graine, sec=milieu, **options)
        resultats[nom] = simuler_anneau(p)
    sans, avec = resultats["sans"], resultats["avec"]
    identique = bool(
        np.array_equal(sans.vitesse, avec.vitesse)
        and np.array_equal(sans.distances_centre, avec.distances_centre)
    )
    return {
        "serie": serie,
        "variante": variante,
        "n": n,
        "densite": sans.parametres.densite,
        "graine": graine,
        "a_max_sans": sec.acceleration_max,
        "a_max_avec": reduit.acceleration_max,
        "vitesse_sans": sans.vitesse_moyenne,
        "vitesse_avec": avec.vitesse_moyenne,
        "identique": identique,
        "violation": max(
            sans.violation_paroi_max,
            sans.recouvrement_max,
            avec.violation_paroi_max,
            avec.recouvrement_max,
        ),
        "calcul_s": time.perf_counter() - debut,
    }


def main() -> None:
    dossier = Path(sys.argv[2])
    initial = contexte()
    cas = [
        (serie, variante, n, g)
        for serie, d in SERIES.items()
        for variante in d["variantes"]
        for n in d["effectifs"]
        for g in GRAINES
    ]
    debut = time.perf_counter()
    with Pool() as pool:
        lignes = pool.map(simuler, sorted(cas, key=lambda c: -c[2]), chunksize=1)
    duree = time.perf_counter() - debut
    if contexte() != initial:
        raise SystemExit("code ou environnement modifie pendant le calcul ; relancer")

    texte = [
        f"Frottement de marche {FROTTEMENT} sur l'anneau : a_max du sec "
        f"{lignes[0]['a_max_sans']} -> {lignes[0]['a_max_avec']:.4f} m/s^2",
        "serie variante              N   rho   v sans (m/s)    v avec (m/s)    identiques"
        "  max|dv| (m/s)",
    ]
    for serie, d in SERIES.items():
        for variante in d["variantes"]:
            for n in d["effectifs"]:
                ligne = [
                    x for x in lignes if (x["serie"], x["variante"], x["n"]) == (serie, variante, n)
                ]
                vs = np.array([x["vitesse_sans"] for x in ligne])
                va = np.array([x["vitesse_avec"] for x in ligne])
                texte.append(
                    f"{serie:>5} {variante:<20} {n:>4} {ligne[0]['densite']:>5.2f} "
                    f"{vs.mean():>7.4f} ± {vs.std(ddof=1):<6.4f} "
                    f"{va.mean():>7.4f} ± {va.std(ddof=1):<6.4f} "
                    f"{sum(x['identique'] for x in ligne):>5}/{len(ligne)} "
                    f"{np.max(np.abs(va - vs)):>12.2e}"
                )
    total = sum(x["identique"] for x in lignes)
    texte.append(f"identiques au bit pres : {total}/{len(lignes)} cas")
    texte.append(f"violation max {max(x['violation'] for x in lignes):.1e} m ; duree {duree:.0f} s")
    print("\n".join(texte))

    (dossier / "sortie.txt").write_text("\n".join(texte) + "\n", encoding="utf-8")
    bilan = {
        "version": 1,
        "frottement_marche": FROTTEMENT,
        "graines": list(GRAINES),
        "series": {s: {"effectifs": list(d["effectifs"])} for s, d in SERIES.items()},
        "contexte": initial,
        "duree_calcul_s": duree,
        "resultats": lignes,
    }
    (dossier / "bilan.json").write_text(
        json.dumps(bilan, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
