"""#202, point 3 : le cout du choix du site doit-il suivre la profondeur ?

Question, ecrite avant le calcul. `couts_sites` estime le trajet jusqu'a chaque site avec une
vitesse de nage uniforme v_eau, alors qu'avec `profondeur` (#186) le nageur avance a
v_eau (d / 0,7)^-0,38 et que le champ eikonal de l'eau en tient deja compte. La correction
integre la lenteur le long du segment (Simpson a cinq points). Change-t-elle l'evacuation ?

Attendu : peu de chose. Le cout d'un site ne change que par la difference de profondeur
entre les trajets vers deux sites voisins, a moins de 3 m (la portee), soit au plus
3 / 25 x 0,3 m de profondeur d'ecart sur le bassin de #186. Mais un choix change suffit a
deplacer toute la suite de l'evacuation.

Protocole : reference `experiments/piscine.yaml` (mouillee), choix local
{portee: 3, periode: 1, marge: 1} comme #188 et #204, bassin de #186 (1,0 m a gauche, 0,7 m
cote porte), graines 1 a 10. Le script tourne deux fois, sur deux commits propres : `avant`
(trajet a vitesse uniforme) et `apres` (trajet par la profondeur). Il ecrit t100, la part des
franchissements par les echelles et la liste des sites franchis, graine par graine.

Critere, fixe avant le calcul (`criteres-acceptation.md`, § 3, comme #204) : la correction
change l'evacuation si l'ecart apparie de t100 (apres - avant) a le meme signe sur au moins
9 graines sur 10. On rapporte aussi, sans seuil, la part des echelles et le nombre de graines
dont la suite des sites franchis est identique.

Usage, depuis la racine du depot (arbre propre) :
    python docs/mesures/choix-site-profondeur-2026-12-08/mesurer.py experiments/piscine.yaml \
        avant docs/mesures/choix-site-profondeur-2026-12-08/avant.json
    python docs/mesures/choix-site-profondeur-2026-12-08/mesurer.py --comparer \
        docs/mesures/choix-site-profondeur-2026-12-08/avant.json \
        docs/mesures/choix-site-profondeur-2026-12-08/apres.json
"""

import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

GRAINES = tuple(range(1, 11))
LOCAL = {"portee": 3.0, "periode": 1.0, "marge": 1.0, "mode": "local"}
PROFONDEUR = {"gauche": 1.0, "droite": 0.7}


def simuler(graine):
    from viscocrowd.io.configuration import lire_configuration
    from viscocrowd.scenarios.piscine import ParametresPiscine, simuler_piscine

    config = lire_configuration(Path(sys.argv[1]))
    parametres = config["parametres"] | {"choix_site": LOCAL, "profondeur": PROFONDEUR}
    r = simuler_piscine(ParametresPiscine(**parametres, graine=graine))
    r.projection.verifier_convergence()
    sites = r.franchissements[:, 1].astype(int)
    return {
        "graine": graine,
        "t100": r.temps_evacuation(1.0),
        "non_sortis": int(np.sum(~np.isfinite(r.sorties))),
        "franchissements": int(sites.size),
        "par_echelles": int(sum(r.natures[k] == "echelle" for k in sites)),
        "sites": sites.tolist(),
    }


def comparer(avant: dict, apres: dict) -> None:
    a = {r["graine"]: r for r in avant["resultats"]}
    b = {r["graine"]: r for r in apres["resultats"]}
    d = np.array([b[g]["t100"] - a[g]["t100"] for g in GRAINES])
    n, pos = int(np.sum(np.abs(d) >= 1e-9)), int(np.sum(d >= 1e-9))
    meme_signe = max(pos, n - pos)
    print(f"commits : avant {avant['contexte']['code']}, apres {apres['contexte']['code']}")
    print("graine | t100 avant | t100 apres | delta | echelles avant | apres | memes sites")
    for g in GRAINES:
        print(
            f"{g} | {a[g]['t100']:.2f} | {b[g]['t100']:.2f} | {d[g - 1]:+.2f} | "
            f"{a[g]['par_echelles']}/{a[g]['franchissements']} | "
            f"{b[g]['par_echelles']}/{b[g]['franchissements']} | {a[g]['sites'] == b[g]['sites']}"
        )
    print(f"Delta t100 = {d.mean():+.2f} ± {d.std(ddof=1):.2f} s, meme signe {meme_signe}/{n}")
    print(f"critere (>= 9/10 du meme signe) : {'oui' if n >= 9 and meme_signe >= 9 else 'non'}")
    for nom, t in (("avant", a), ("apres", b)):
        part = sum(t[g]["par_echelles"] for g in GRAINES) / sum(
            t[g]["franchissements"] for g in GRAINES
        )
        print(f"part des echelles {nom} : {100 * part:.1f} %")
    memes = sum(a[g]["sites"] == b[g]["sites"] for g in GRAINES)
    print(f"graines aux memes sites franchis : {memes}/10")


if __name__ == "__main__":
    if sys.argv[1] == "--comparer":
        comparer(*(json.loads(Path(c).read_text(encoding="utf-8")) for c in sys.argv[2:4]))
        sys.exit(0)
    from viscocrowd.scenarios.campagne import contexte

    ctx = contexte()
    with Pool(2) as pool:
        resultats = pool.map(simuler, GRAINES, chunksize=1)
    Path(sys.argv[3]).write_text(
        json.dumps({"variante": sys.argv[2], "contexte": ctx, "resultats": resultats}, indent=1),
        encoding="utf-8",
    )
    for r in resultats:
        print(r["graine"], f"{r['t100']:.2f}", f"{r['par_echelles']}/{r['franchissements']}")
