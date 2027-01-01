"""Balayages E3/E4 de la piscine : quand le sol mouille ralentit-il l'evacuation ? (M6)

Au point de reference, le sol mouille ne change rien de mesurable (#83) : a
1,34 m/s, la relance en ligne droite reste sous l'adherence du mouille
(a_max tau = 1,65 m/s), et 17 m de sol sec separent la bande mouillee de la porte
(issue #26). Ce module fait varier UN parametre a la fois, les autres restant ceux
du YAML, pour tracer les courbes de reponse de la spec § 4 :

  - E3 : largeur de la bande mouillee et adherence du mouille ;
  - E4 : niveau de panique, largeur de la porte, population et durees de
    franchissement du rebord et des echelles.

Mesure appariee
---------------

Pour chaque valeur et chaque graine, deux simulations partent des memes positions :

  - MOUILLE : la piscine telle que configuree, a cette valeur ;
  - TEMOIN : la meme piscine, sol entierement sec (bande mouillee de largeur
    nulle, parametres du mouille remplaces par ceux du sec).

L'effet du sol mouille est l'ecart Delta = MOUILLE - TEMOIN, graine par graine.
Comparer des graines differentes melangerait l'effet du sol et le hasard du
placement initial ; les apparier le retire.

Le temoin ne depend pas toujours de la valeur balayee : ni la largeur de la bande
ni l'adherence du mouille ne changent une piscine toute seche. Chaque simulation
est donc identifiee par ses parametres effectifs et calculee une seule fois. Un
point dont le mouille equivaut au sec (bande nulle, ou memes parametres que le
sec) reprend son temoin : son Delta vaut 0 par construction, sans calcul.

Mesures, par simulation, sur TOUTE la population :

  - t50, t90, t100 : instants ou 50, 90 et 100 % des agents sont sortis, en s ;
  - debit : debit specifique a la porte, en pers/(m.s), avec l'estimateur du
    goulot E0 (`debit_seyfried`), pour que les deux restent comparables ;
  - non_sortis : agents encore presents a la fin de `duree` ;
  - chutes_glissade, chutes_domino, chutes_bousculade : nombre de chutes de chaque
    cause pendant l'evacuation, nul quand le module de chutes est desactive.

Une evacuation INCOMPLETE (non_sortis > 0) est un resultat, pas une erreur : une
porte qui se bouche en est un. Elle est donc conservee, avec t100 = +inf et un
debit indefini, et le balayage continue. Aucune moyenne ne la cache : le tableau
de la commande affiche « incomplet » pour toute valeur ou une graine n'a pas fini,
comme le goulot E0 classe un bouchage a part. Une projection non convergee, elle,
arrete le balayage : la trajectoire n'est pas un etat physique.
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from viscocrowd.model.milieu import Milieu
from viscocrowd.scenarios.goulot import debit_seyfried
from viscocrowd.scenarios.piscine import ParametresPiscine, simuler_piscine

# Les chutes par cause valent 0 quand le module est desactive (`chutes: null`).
CAUSES_CHUTE = ("glissade", "domino", "bousculade")
MESURES = (
    "t50",
    "t90",
    "t100",
    "debit",
    "non_sortis",
    *(f"chutes_{cause}" for cause in CAUSES_CHUTE),
)
UNITES = {
    "t50": "s",
    "t90": "s",
    "t100": "s",
    "debit": "pers/(m.s)",
    "non_sortis": "pers",
    **{f"chutes_{cause}": "chutes" for cause in CAUSES_CHUTE},
}


@dataclass(frozen=True)
class ParametreBalaye:
    """Un parametre que l'on peut balayer, et ou il se trouve dans le YAML.

    `autres_chemins` : champs qui recoivent la meme valeur, pour un parametre commun a
    plusieurs milieux (tau est le meme sur l'eau, le mouille et le sec, journal du
    6 novembre 2026). Le temoin sec en herite, puisqu'il recopie le sec.
    """

    campagne: str
    unite: str
    description: str
    chemin: tuple[str, ...]
    autres_chemins: tuple[tuple[str, ...], ...] = ()


PARAMETRES = {
    "largeur_mouillee": ParametreBalaye(
        "E3",
        "m",
        "largeur de la bande mouillee autour du bassin "
        "(distance mouille-porte = plage_sortie - largeur)",
        ("geometrie", "largeur_mouillee"),
    ),
    "adherence_mouille": ParametreBalaye(
        "E3",
        "m/s^2",
        "acceleration maximale sur le carrelage mouille",
        ("parametres_milieux", "MOUILLE", "acceleration_max"),
    ),
    # Frottement consomme par la marche (#201) : 0,20 en marche, 0,24 en course pieds nus.
    "frottement_marche": ParametreBalaye(
        "E3", "-", "frottement requis par la marche (RCOF)", ("frottement_marche",)
    ),
    "facteur_vitesse": ParametreBalaye(
        "E4",
        "-",
        "niveau de panique, multiplie toutes les vitesses souhaitees",
        ("facteur_vitesse",),
    ),
    "largeur_porte": ParametreBalaye(
        "E4", "m", "largeur de la porte", ("geometrie", "largeur_porte")
    ),
    "n_agents": ParametreBalaye("E4", "pers", "nombre de baigneurs", ("n_agents",)),
    # Temps de reaction (option, journal du 18/11) : la configuration doit deja declarer
    # `reaction` avec sa dispersion, que le balayage garde.
    "reaction_mediane": ParametreBalaye(
        "E4", "s", "mediane du temps de reaction a l'alarme", ("reaction", "mediane")
    ),
    "longueur_bassin": ParametreBalaye(
        "E4", "m", "longueur du bassin", ("geometrie", "longueur_bassin")
    ),
    "largeur_bassin": ParametreBalaye(
        "E4", "m", "largeur du bassin", ("geometrie", "largeur_bassin")
    ),
    "echelles": ParametreBalaye(
        "E4",
        "-",
        "nombre d'echelles au milieu des grands cotes (2 n'est pas la reference)",
        ("geometrie", "echelles"),
    ),
    "vitesse_mouille": ParametreBalaye(
        "E3",
        "m/s",
        "vitesse souhaitee sur le carrelage mouille",
        ("parametres_milieux", "MOUILLE", "vitesse"),
    ),
    "lambda_chute": ParametreBalaye(
        "E3",
        "1/s",
        "taux de chute par perte d'adherence (active le module de chutes, avec ses autres "
        "valeurs par defaut non calibrees : inclusion validee (#19), aucun chiffre n'est un "
        "resultat avant calibration)",
        ("chutes", "lambda_chute"),
    ),
    # Les trois parametres suivants n'ont pas de source (docs/modele-chutes.md, § 8) : la
    # campagne exploratoire des chutes les balaie comme hypotheses (#130). Comme pour
    # lambda_chute, balayer l'un active le module avec les autres valeurs par defaut.
    "lambda_domino": ParametreBalaye(
        "E3",
        "1/s",
        "taux de chute par effet domino, pres d'un corps au sol (active le module de chutes ; "
        "hypothese sans source, #130)",
        ("chutes", "lambda_domino"),
    ),
    # Seul le produit lambda_bousculade x duree_bousculade compte pour un choc d'un pas
    # (0,1 s par defaut, #135) : balayer lambda revient a balayer ce produit.
    "lambda_bousculade": ParametreBalaye(
        "E3",
        "1/s",
        "taux de chute par bousculade (0 l'eteint ; active le module de chutes ; hypothese "
        "sans source, #130)",
        ("chutes", "lambda_bousculade"),
    ),
    "facteur_rayon_terre": ParametreBalaye(
        "E3",
        "-",
        "rayon d'un corps au sol rapporte au rayon debout (active le module de chutes ; "
        "hypothese sans source, #130)",
        ("chutes", "facteur_rayon_terre"),
    ),
    "temps_espacement": ParametreBalaye(
        "E4",
        "s",
        "temps d'espacement de Tordeux et al. (regulation vitesse-espacement)",
        ("temps_espacement",),
    ),
    # Pas mesure sur les sols de la piscine : on verifie que les conclusions tiennent
    # quand tau varie (helbing2000 prend 0,5 s). Un tau plus court rend les agents plus
    # vifs, donc l'adherence limite plus souvent.
    "relaxation": ParametreBalaye(
        "M9",
        "s",
        "temps de relaxation tau, commun a l'eau, au mouille et au sec (sensibilite)",
        ("parametres_milieux", "EAU", "relaxation"),
        (
            ("parametres_milieux", "MOUILLE", "relaxation"),
            ("parametres_milieux", "SEC", "relaxation"),
        ),
    ),
    # Pas un parametre physique : il sert a verifier que les ecarts ne dependent pas
    # du pas de temps (spec § 5), et a fixer un pas plus fin quand la panique l'exige.
    "dt": ParametreBalaye("M9", "s", "pas de temps (sensibilite numerique)", ("dt",)),
    # Les durees de franchissement n'ont aucune source (piscine.yaml) : la spec § 4
    # demande de mesurer leur influence. Elles pesent aussi sur le guidage, puisque
    # phi_eau = T_k + phi_plage : un rebord lent envoie plus de nageurs aux echelles.
    # Le temoin recoit la meme duree, si bien que Delta ne mesure toujours que le sol.
    "duree_rebord": ParametreBalaye(
        "E4", "s", "duree pour se hisser sur le rebord, a chaque site", ("durees", "rebord")
    ),
    "duree_echelle": ParametreBalaye(
        "E4", "s", "duree de montee d'une echelle, a chaque site", ("durees", "echelle")
    ),
    # 0,34 g x poids apparent ~0,5 : le poids apparent est une hypothese (journal du
    # 6 novembre 2026) ; 1,67 m/s^2 dans le YAML depuis la relance du 13 novembre (#128).
    "adherence_eau": ParametreBalaye(
        "M9",
        "m/s^2",
        "acceleration maximale dans l'eau (hypothese de poids apparent, sensibilite)",
        ("parametres_milieux", "EAU", "acceleration_max"),
    ),
    "bruit_amplitude": ParametreBalaye(
        "E3",
        "m/s",
        "ecart-type stationnaire des fluctuations dynamiques d'Ornstein-Uhlenbeck sur la "
        "vitesse desiree (active bruit_marche avec correlation=0.5 s, borne_sigma=3)",
        ("bruit_marche", "amplitude"),
    ),
}


# Parametres a valeur entiere : `--fixer n_agents=150` doit donner 150, pas 150.0, que
# `ParametresPiscine` refuserait.
ENTIERS = frozenset({"n_agents", "echelles"})


@dataclass(frozen=True)
class PointBalayage:
    """Mesures a une valeur du parametre, de forme (len(graines), len(MESURES)).

    Attributes:
        valeur: valeur du parametre balaye, dans son unite.
        mouille: mesures de la piscine configuree.
        temoin: mesures de la meme piscine toute seche, memes graines.
        equivaut_au_sec: vrai si le mouille de ce point ne differe pas du sec ;
            `mouille` est alors une copie de `temoin`.
    """

    valeur: float
    mouille: np.ndarray
    temoin: np.ndarray
    equivaut_au_sec: bool

    @property
    def ecart(self) -> np.ndarray:
        """Delta = mouille - temoin, graine par graine ; NaN si l'un des deux est inacheve."""
        # inf - inf = NaN est voulu : un ecart entre deux evacuations inachevees n'existe pas.
        with np.errstate(invalid="ignore"):
            return self.mouille - self.temoin


def _remplacer(table: dict, chemin: tuple[str, ...], valeur) -> dict:
    """Copie de `table` ou seule la valeur au bout de `chemin` change.

    Un champ absent ou nul est cree : balayer `lambda_chute` sur un YAML sans section
    `chutes` active ainsi le module de chutes, toutes ses autres valeurs restant celles
    par defaut de `ParametresChutes`, non calibrees (docs/modele-chutes.md).
    """
    tete, *reste = chemin
    sous_table = table.get(tete)
    if sous_table is None:
        sous_table = {}
    elif reste and not isinstance(sous_table, dict):
        raise ValueError(f"le champ {tete} de la configuration n'est pas une section")
    return table | {tete: _remplacer(sous_table, tuple(reste), valeur) if reste else valeur}


def _appliquer(parametres: dict, nom: str, valeur) -> dict:
    """Copie des parametres ou `nom` vaut `valeur`, dans tous les champs qu'il designe."""
    parametre = PARAMETRES[nom]
    for chemin in (parametre.chemin, *parametre.autres_chemins):
        parametres = _remplacer(parametres, chemin, valeur)
    return parametres


def appliquer_fixes(parametres: dict, fixes: Mapping[str, float | int]) -> dict:
    """Copie des parametres ou chaque surcharge de `fixes` est appliquee ; l'original reste intact.

    Les noms sont ceux de `PARAMETRES` : un parametre commun a plusieurs milieux (`relaxation`)
    change partout a la fois.
    """
    for nom, valeur in fixes.items():
        if nom not in PARAMETRES:
            raise ValueError(f"surcharge inconnue {nom!r} ; attendu : {', '.join(PARAMETRES)}")
        parametres = _appliquer(parametres, nom, valeur)
    return parametres


def temoin(parametres: dict) -> dict:
    """Les memes parametres, sol entierement sec.

    Les chutes, si elles sont actives, restent les memes : Delta ne doit mesurer que le
    sol, pas le fait d'activer le module (revue de #104). Sur le sec, a_max = 5,9 m/s^2
    rend la glissade rare, et c'est ce que Delta doit montrer.
    """
    milieux = parametres["parametres_milieux"]
    return parametres | {
        "geometrie": parametres["geometrie"] | {"largeur_mouillee": 0.0},
        "parametres_milieux": milieux | {"MOUILLE": milieux["SEC"]},
    }


def mouille_equivaut_au_sec(p: ParametresPiscine) -> bool:
    """Vrai si le sol mouille de `p` ne peut rien changer a la simulation."""
    milieux = p.parametres_milieux
    return p.piscine.largeur_mouillee == 0.0 or milieux[Milieu.MOUILLE] == milieux[Milieu.SEC]


def mesurer(p: ParametresPiscine) -> dict[str, float]:
    """Simule l'evacuation et rend les mesures du module.

    Une evacuation incomplete rend +inf pour les fractions non atteintes, et un debit
    indefini (NaN) : un debit mesure sur les seuls agents sortis d'une porte bouchee ne
    se compare a aucun autre.

    Raises:
        ProjectionNonConvergee: si un appel de la projection n'a pas converge.
    """
    # Seuls les instants de sortie servent : on n'archive que le premier et le dernier pas.
    r = simuler_piscine(p, archiver_tous=math.ceil(p.duree / p.dt))
    r.projection.verifier_convergence()
    restants = int(np.sum(~np.isfinite(r.sorties)))
    causes = [evenement.cause for evenement in r.chutes]
    inconnues = set(causes) - set(CAUSES_CHUTE)
    if inconnues:
        raise ValueError(f"cause de chute inconnue du balayage : {sorted(inconnues)}")
    return {
        "t50": r.temps_evacuation(0.5),
        "t90": r.temps_evacuation(0.9),
        "t100": r.temps_evacuation(1.0),
        "debit": debit_seyfried(r.sorties, p.piscine.largeur_porte) if not restants else math.nan,
        "non_sortis": float(restants),
        **{f"chutes_{cause}": float(causes.count(cause)) for cause in CAUSES_CHUTE},
    }


def _valeurs_valides(parametre: str, valeurs: Sequence[float]) -> list:
    if parametre not in PARAMETRES:
        raise ValueError(f"parametre inconnu {parametre!r} ; attendu : {', '.join(PARAMETRES)}")
    if not valeurs:
        raise ValueError("il faut au moins une valeur")
    if not all(type(v) in (int, float) and math.isfinite(v) for v in valeurs):
        raise ValueError("les valeurs doivent etre des nombres reels finis")
    if len(set(valeurs)) != len(valeurs):
        raise ValueError("les valeurs doivent etre distinctes")
    if parametre == "n_agents":
        # Le debit demande au moins deux sorties.
        if not all(float(v).is_integer() and v >= 2 for v in valeurs):
            raise ValueError("n_agents : entiers d'au moins 2 attendus")
        return [int(v) for v in valeurs]
    if parametre in ENTIERS:
        if not all(float(v).is_integer() and v >= 0 for v in valeurs):
            raise ValueError(f"{parametre} : entiers positifs ou nuls attendus")
        return [int(v) for v in valeurs]
    return [float(v) for v in valeurs]


# Un plan : pour chaque valeur, les couples (mouille, temoin) de chaque graine.
Plan = list[tuple[float, list[tuple[ParametresPiscine, ParametresPiscine]]]]


def planifier(
    configuration: dict,
    parametre: str,
    valeurs: Sequence[float],
    graines: Sequence[int],
    *,
    fixes: dict[str, float] | None = None,
) -> Plan:
    """Construit, donc controle, toutes les configurations du balayage, sans rien simuler.

    Une valeur hors domaine est ainsi refusee tout de suite, pas apres une heure de calcul.

    Args:
        configuration: configuration YAML de la piscine, deja lue.
        parametre: une cle de PARAMETRES.
        valeurs: valeurs distinctes du parametre, dans l'ordre de calcul.
        graines: graines du placement initial, les memes a chaque valeur.
        fixes: autres parametres de PARAMETRES, fixes a une valeur differente de
            celle du YAML pendant tout le balayage. Par exemple, balayer la
            largeur mouillee a un facteur de panique de 1,5.
    """
    if configuration.get("scenario") != "piscine":
        raise ValueError("le balayage attend une configuration du scenario piscine")
    valeurs = _valeurs_valides(parametre, valeurs)
    graines = list(graines)
    if not graines:
        raise ValueError("il faut au moins une graine")
    if any(type(g) is not int or g < 0 for g in graines) or len(set(graines)) != len(graines):
        raise ValueError("graines distinctes, entieres et positives ou nulles attendues")

    parametres = configuration["parametres"]
    for nom, valeur in (fixes or {}).items():
        if nom == parametre:
            raise ValueError(f"{nom} est le parametre balaye : il ne peut pas etre fixe")
        (valeur,) = _valeurs_valides(nom, [valeur])
        parametres = _appliquer(parametres, nom, valeur)

    plan = []
    for valeur in valeurs:
        base = _appliquer(parametres, parametre, valeur)
        couples = [
            (ParametresPiscine(**base, graine=g), ParametresPiscine(**temoin(base), graine=g))
            for g in graines
        ]
        plan.append((valeur, couples))
    return plan


def executer(
    plan: Plan, *, apres_point: Callable[[PointBalayage], None] | None = None
) -> list[PointBalayage]:
    """Simule le plan et rend un PointBalayage par valeur, dans l'ordre du plan.

    Args:
        plan: rendu par `planifier`.
        apres_point: appelee apres chaque valeur, pour afficher ou enregistrer
            les resultats au fil d'un balayage long.
    """
    deja_calcules: dict[str, dict[str, float]] = {}

    def calculer(p: ParametresPiscine) -> list[float]:
        cle = json.dumps(p.en_dictionnaire(), sort_keys=True)
        if cle not in deja_calcules:
            deja_calcules[cle] = mesurer(p)
        return [deja_calcules[cle][m] for m in MESURES]

    points = []
    for valeur, couples in plan:
        equivaut = mouille_equivaut_au_sec(couples[0][0])
        temoins = np.array([calculer(t) for _, t in couples])
        mouilles = temoins.copy() if equivaut else np.array([calculer(m) for m, _ in couples])
        point = PointBalayage(valeur, mouilles, temoins, equivaut)
        points.append(point)
        if apres_point is not None:
            apres_point(point)
    return points


def balayer(
    configuration: dict,
    parametre: str,
    valeurs: Sequence[float],
    graines: Sequence[int],
    *,
    fixes: dict[str, float] | None = None,
    apres_point: Callable[[PointBalayage], None] | None = None,
) -> list[PointBalayage]:
    """Mesures appariees mouille / temoin pour chaque valeur : `planifier` puis `executer`."""
    plan = planifier(configuration, parametre, valeurs, graines, fixes=fixes)
    return executer(plan, apres_point=apres_point)


def _en_json(point: PointBalayage) -> dict:
    """Mesures brutes, graine par graine : de quoi recalculer tout tableau ou figure."""

    def lignes(tableau: np.ndarray) -> list[list[float | None]]:
        return [[float(v) if math.isfinite(v) else None for v in ligne] for ligne in tableau]

    return {
        "valeur": point.valeur,
        "equivaut_au_sec": point.equivaut_au_sec,
        "mouille": lignes(point.mouille),
        "temoin": lignes(point.temoin),
    }


# Colonnes du tableau dont on affiche l'ecart moyen ; non_sortis a sa propre colonne.
_ECARTS = ("t50", "t90", "t100", "debit")


def _moyenne_ecart(valeurs: np.ndarray, decimales: int) -> str:
    """« moyenne ± ecart-type » sur toutes les graines, ou « incomplet k/n ».

    Jamais de moyenne sur une partie des graines : une seule valeur non finie (une
    evacuation inachevee) rend la case « incomplet ».
    """
    manquantes = int(np.sum(~np.isfinite(valeurs)))
    if manquantes:
        return f"incomplet {manquantes}/{valeurs.size}"
    ecart = np.std(valeurs, ddof=1) if valeurs.size > 1 else 0.0
    return f"{np.mean(valeurs):.{decimales}f} ± {ecart:.{decimales}f}"


def _ligne_tableau(point: PointBalayage) -> str:
    k = {m: MESURES.index(m) for m in MESURES}
    ecart = point.ecart[:, k["t100"]]
    finis = np.isfinite(ecart)
    non_sortis = f"{point.mouille[:, k['non_sortis']].sum():.0f}/"
    non_sortis += f"{point.temoin[:, k['non_sortis']].sum():.0f}"
    colonnes_chutes = [k[f"chutes_{cause}"] for cause in CAUSES_CHUTE]
    chutes = f"{point.mouille[:, colonnes_chutes].sum(axis=1).mean():.1f}/"
    chutes += f"{point.temoin[:, colonnes_chutes].sum(axis=1).mean():.1f}"
    cellules = [
        f"{point.valeur:>8g}",
        f"{_moyenne_ecart(point.mouille[:, k['t100']], 2):>16}",
        *(f"{_moyenne_ecart(point.ecart[:, k[m]], 3):>17}" for m in _ECARTS),
        f"{non_sortis:>11}",
        f"{chutes:>11}",
        f"{int(np.sum(ecart[finis] > 0)):>8}/{int(finis.sum())}",
    ]
    if point.equivaut_au_sec:
        cellules.append("  (= temoin)")
    return " ".join(cellules)


def ajouter_commande(sous) -> None:
    commande = sous.add_parser(
        "balayer-piscine", help="effet du sol mouille selon un parametre (E3/E4)"
    )
    commande.add_argument("configuration", type=Path, help="configuration YAML de la piscine")
    commande.add_argument("--parametre", required=True, choices=list(PARAMETRES))
    commande.add_argument("--valeurs", required=True, nargs="+", type=float)
    commande.add_argument(
        "--graines", nargs="+", type=int, help="defaut : dix graines a partir de celle du YAML"
    )
    commande.add_argument(
        "--fixer",
        nargs="+",
        default=[],
        metavar="NOM=VALEUR",
        help="autres parametres, fixes pendant le balayage (ex. facteur_vitesse=1.5)",
    )
    commande.add_argument("--sortie", type=Path, help="bilan JSON, mesures graine par graine")
    commande.set_defaults(fonction=commande_balayer)


def lire_fixes(textes: list[str]) -> dict[str, float | int]:
    """Surcharges `NOM=VALEUR` de la ligne de commande, NOM parmi `PARAMETRES`."""
    fixes = {}
    for texte in textes:
        nom, egal, valeur = texte.partition("=")
        if not egal or nom not in PARAMETRES:
            raise ValueError(f"--fixer attend NOM=VALEUR avec NOM parmi {', '.join(PARAMETRES)}")
        if nom in fixes:
            raise ValueError(f"{nom} est fixe deux fois")
        try:
            nombre = float(valeur)
        except ValueError:
            raise ValueError(f"--fixer {texte} : {nom} doit etre un nombre") from None
        if nom in ENTIERS:
            if not nombre.is_integer():
                raise ValueError(f"{nom} : entier attendu, recu {valeur}")
            fixes[nom] = int(nombre)
        else:
            fixes[nom] = nombre
    return fixes


def commande_balayer(args) -> int:
    from viscocrowd.geometry.projection import ProjectionNonConvergee
    from viscocrowd.io.configuration import lire_configuration
    from viscocrowd.scenarios.campagne import contexte, ecrire_json, verifier_sortie

    debut = time.perf_counter()
    try:
        configuration = lire_configuration(args.configuration)
        graines = args.graines or [configuration["graine"] + k for k in range(10)]
        fixes = lire_fixes(args.fixer)
        plan = planifier(configuration, args.parametre, args.valeurs, graines, fixes=fixes)
        if args.sortie is not None:
            if args.sortie.suffix != ".json":
                raise ValueError("le bilan doit porter l'extension .json")
            verifier_sortie(args.sortie)
            if args.sortie.exists():
                raise ValueError(f"{args.sortie} existe deja : choisir un autre fichier")
            args.sortie.parent.mkdir(parents=True, exist_ok=True)
        initial = contexte()
        bilan = {
            "version": 1,
            "parametre": args.parametre,
            "unite": PARAMETRES[args.parametre].unite,
            "fixes": fixes,
            "graines": graines,
            "mesures": list(MESURES),
            "unites": UNITES,
            "configuration_source": configuration,
            "contexte": initial,
            "points": [],
        }

        description = PARAMETRES[args.parametre]
        print(f"{description.campagne} — balayage de {args.parametre} ({description.unite})")
        print(f"  {description.description}")
        autres = ", ".join(f"{nom} = {v:g}" for nom, v in fixes.items()) or "aucun"
        print(f"Parametres fixes hors YAML : {autres} ; graines {graines}")
        print("Delta = mouille - temoin (meme piscine toute seche, meme graine) ; moyenne ± ecart")
        print("non sortis : total sur les graines, mouille/temoin, a la fin de la duree")
        print("chutes : moyenne par evacuation, toutes causes, mouille/temoin")
        print(
            f"{'valeur':>8} {'t100 mouille (s)':>16} "
            + " ".join(f"{'Delta ' + m + ' (' + UNITES[m] + ')':>17}" for m in _ECARTS)
            + f" {'non sortis':>11} {'chutes':>11} Delta t100 > 0"
        )

        def apres_point(point: PointBalayage) -> None:
            print(_ligne_tableau(point), flush=True)
            if contexte() != initial:
                raise ValueError("code ou environnement modifie pendant le balayage ; relancer")
            if args.sortie is not None:
                bilan["points"].append(_en_json(point))
                ecrire_json(args.sortie, bilan)

        executer(plan, apres_point=apres_point)
    except KeyboardInterrupt:
        print("Balayage interrompu ; les valeurs terminees sont dans le bilan.", file=sys.stderr)
        return 130
    except (OSError, KeyError, ValueError, ProjectionNonConvergee) as erreur:
        print(f"Balayage refuse : {erreur}", file=sys.stderr)
        return 1
    if args.sortie is not None:
        print(f"Mesures graine par graine : {args.sortie}")
    print(f"Temps d'execution : {time.perf_counter() - debut:.1f} s")
    return 0
