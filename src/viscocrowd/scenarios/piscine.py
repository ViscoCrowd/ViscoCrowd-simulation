"""Scenario piscine complet (jalon 4) : sortir de l'eau, traverser les plages, passer la porte.

Chaque agent passe par quatre etats :

    EAU  --(site libre atteint)-->  FRANCHISSEMENT  --(duree T ecoulee, place libre)-->
    PLAGE  --(porte franchie)-->  SORTI

  - EAU et PLAGE : l'agent est actif. Il suit le guidage de son cote, subit le sol
    sous lui (pas libre des milieux) et l'exclusion (projection). Le bord du bassin
    est un mur des deux cotes.
  - FRANCHISSEMENT (spec § 2.7) : un agent arrive a moins de `portee` du point
    d'attente d'un site LIBRE l'occupe (la portee est la distance a laquelle on
    saisit le bord ou l'echelle ; plus courte que le rayon, deux agents serres de
    part et d'autre d'une echelle se bloquaient mutuellement a un rayon du point
    d'attente, sans que l'un ou l'autre ne puisse jamais l'atteindre). Le meme
    blocage se forme un rang plus loin dans une foule dense : quatre nageurs a un
    diametre du point d'attente, en reseau serre contre le bord, et aucun a portee
    (#127). D'ou le DEBLOCAGE, facultatif : un nageur immobile depuis `delai`, a moins
    de la portee de deblocage d'un site libre, le saisit (a bout de bras). Tant qu'aucun
    nageur n'est bloque, la regle ne change rien, au bit pres. Il est
    immobilise sur le bord pendant la duree du site (rebord ou echelle), hors de
    la projection. Le site reste occupe
    jusqu'a ce que l'agent soit reintroduit sur la plage, au point d'arrivee du
    site, des que ce point est libre de tout agent actif. Capacite : un agent par
    site, toujours.
  - SORTI : etat absorbant (proposition de l'issue #11). Un agent dont le centre
    passe la ligne de la porte est retire de la projection et du guidage ; il ne
    peut plus gener la porte. Son instant de sortie est interpole sur la ligne.

Quand plusieurs agents sont a portee de sites libres, les couples (agent, site)
sont servis du plus proche au plus loin : l'attribution depend des positions, pas
de la numerotation des agents.

Coherence, verifiee a chaque pas (une violation leve une erreur) :
  - chaque site occupe l'est par un agent en FRANCHISSEMENT, et chaque agent en
    FRANCHISSEMENT occupe exactement un site ;
  - un agent EAU a son centre dans le bassin, un agent PLAGE hors du bassin ;
  - le deplacement MESURE d'un agent actif reste sous r/5 par pas, corrections de
    contact comprises : c'est ce qui garantit qu'aucun centre ne passe le bord.
Les franchissements et les sorties sont enregistres comme evenements.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields

import numpy as np

from viscocrowd.core.integrator import pas_semi_implicite
from viscocrowd.core.rng import generateur
from viscocrowd.core.state import State
from viscocrowd.geometry.obstacle import ObstacleRectangle
from viscocrowd.geometry.piscine import NATURES, Piscine, repartir_echelles
from viscocrowd.geometry.projection import ProjectionExclusion
from viscocrowd.model.carte import CartePiscine
from viscocrowd.model.choix_site import (
    attribuer_coordonne,
    choisir,
    couts_sites,
    files_devant,
)
from viscocrowd.model.chutes import EvenementChute, GestionnaireChutes, ParametresChutes
from viscocrowd.model.egouttage import ChampEgouttage, debit_egouttage
from viscocrowd.model.espacement import facteur_espacement
from viscocrowd.model.fluctuations import ParametresFluctuations, ProcessusFluctuations
from viscocrowd.model.guidage_piscine import GuidagePiscine
from viscocrowd.model.milieu import (
    Milieu,
    ParametresMilieu,
    avec_frottement_marche,
    pas_libre_milieux,
)
from viscocrowd.model.navigation import (
    ParametresNavigation,
    ScenePlage,
    facteurs_individuels,
    vitesses_souhaitees,
)
from viscocrowd.model.profondeur import facteur_profondeur, profondeur
from viscocrowd.model.reaction import instants_reaction
from viscocrowd.observables.sortie import Sorties

EAU, FRANCHISSEMENT, PLAGE, SORTI = 0, 1, 2, 3
PERIODE_EAU = 0.5  # s entre deux images du film d'eau gardees pour la relecture
# Legende des codes d'etat, archivee avec les etats pour la relecture hors ligne.
NOMS_ETATS = ("eau", "franchissement", "plage", "sorti")


@dataclass(frozen=True)
class ParametresPiscine:
    """Tous les choix du scenario, explicites dans le YAML, en unites SI."""

    geometrie: dict
    n_agents: int
    rayon: float
    espacement: float
    bruit: float
    parametres_milieux: dict
    facteur_vitesse: float
    durees: dict
    portee: float
    dt: float
    duree: float
    tolerance: float
    pas_guidage: float
    graine: int
    chutes: ParametresChutes | dict | None = None
    temps_espacement: float | None = None
    deblocage: dict | None = None
    # Choix du site selon la file (facultatif, `model.choix_site`) : {portee: m, periode: s,
    # marge: s, mode: "local" | "coordonne"}. Hypotheses sans source.
    choix_site: dict | None = None
    # Profondeur variable du bassin (facultatif) : {gauche: m, droite: m}, lineaire en x ;
    # la vitesse dans l'eau suit (d / 0,7)^-0,38 (`model.profondeur`).
    profondeur: dict | None = None
    navigation: ParametresNavigation | dict | None = None
    egouttage: dict | None = None

    # Temps de reaction a l'alarme (facultatif) : {mediane: s, dispersion: -}, loi
    # log-normale de `model.reaction`. Hypotheses sans source pour une piscine.
    reaction: dict | None = None
    # Frottement requis par la marche (RCOF, sans unite, #201) : retire de l'adherence des
    # sols de plage, mouille et sec, la part que chaque pas consomme deja
    # (`model.milieu.avec_frottement_marche`). None : adherence entiere, comme avant #201.
    frottement_marche: float | None = None
    # Fluctuations dynamiques de la marche (facultatif, `model.fluctuations`) : processus
    # d'Ornstein-Uhlenbeck sur la vitesse desiree, flux RNG 4. None : modele deterministe.
    bruit_marche: ParametresFluctuations | dict | None = None
    piscine: Piscine = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        # navigation et temps_espacement se cumulent ici, contrairement au goulot E0 et
        # a l'anneau, qui refusent la combinaison : c'est voulu (#158). Dans l'eau, ou
        # personne ne navigue, la relation vitesse-espacement reste active. Sur la plage,
        # la seconde heuristique la remplace : elle repart de la vitesse nominale, avant
        # regulation, et T y est sans effet (test_navigation, TestCumulAvecEspacement).
        if self.navigation is not None:
            if isinstance(self.navigation, dict):
                object.__setattr__(self, "navigation", ParametresNavigation(**self.navigation))
            elif not isinstance(self.navigation, ParametresNavigation):
                raise ValueError(
                    "navigation doit etre un dictionnaire ou une instance de ParametresNavigation"
                )
        if self.chutes is not None:
            if isinstance(self.chutes, dict):
                object.__setattr__(self, "chutes", ParametresChutes(**self.chutes))
            elif not isinstance(self.chutes, ParametresChutes):
                raise ValueError(
                    "chutes doit etre un dictionnaire ou une instance de ParametresChutes"
                )
        if self.bruit_marche is not None:
            if isinstance(self.bruit_marche, dict):
                object.__setattr__(
                    self, "bruit_marche", ParametresFluctuations(**self.bruit_marche)
                )
            elif not isinstance(self.bruit_marche, ParametresFluctuations):
                raise ValueError(
                    "bruit_marche doit etre un dictionnaire ou un ParametresFluctuations"
                )
        if self.temps_espacement is not None and (
            type(self.temps_espacement) not in (int, float)
            or not np.isfinite(self.temps_espacement)
            or self.temps_espacement <= 0
        ):
            raise ValueError("temps_espacement doit etre un nombre reel strictement positif fini")
        if self.deblocage is not None:
            if not isinstance(self.deblocage, dict) or set(self.deblocage) != {
                "delai",
                "portee",
                "vitesse",
            }:
                raise ValueError("deblocage doit donner delai (s), portee (m) et vitesse (m/s)")
            if not all(
                type(v) in (int, float) and np.isfinite(v) and v > 0
                for v in self.deblocage.values()
            ):
                raise ValueError("deblocage : delai, portee et vitesse strictement positifs finis")
            object.__setattr__(self, "deblocage", {k: float(v) for k, v in self.deblocage.items()})
        if self.choix_site is not None:
            choix = dict(self.choix_site)
            mode = choix.pop("mode", "local")
            if set(choix) != {"portee", "periode", "marge"} or mode not in ("local", "coordonne"):
                raise ValueError(
                    "choix_site doit donner portee (m), periode (s), marge (s) et un mode "
                    "local ou coordonne"
                )
            if not all(
                type(v) in (int, float) and np.isfinite(v) and v >= 0 for v in choix.values()
            ) or not (choix["portee"] > 0 and choix["periode"] > 0):
                raise ValueError("choix_site : portee et periode > 0, marge >= 0, finies")
            object.__setattr__(
                self, "choix_site", {k: float(v) for k, v in choix.items()} | {"mode": mode}
            )
        if self.profondeur is not None:
            if not isinstance(self.profondeur, dict) or set(self.profondeur) != {
                "gauche",
                "droite",
            }:
                raise ValueError("profondeur doit donner gauche et droite, en m")
            if not all(type(v) in (int, float) for v in self.profondeur.values()):
                raise ValueError("profondeur : nombres reels attendus")
            facteur_profondeur(np.array(list(self.profondeur.values()), dtype=float))
            object.__setattr__(
                self, "profondeur", {k: float(v) for k, v in self.profondeur.items()}
            )

        if self.egouttage is not None:
            cles = {"volume", "duree", "seuil", "pas"}
            if not isinstance(self.egouttage, dict) or set(self.egouttage) != cles:
                raise ValueError(
                    "egouttage doit donner volume (L), duree (s), seuil (L/m^2) et pas (m)"
                )
            if not all(
                type(v) in (int, float) and np.isfinite(v) and v > 0
                for v in self.egouttage.values()
            ):
                raise ValueError("egouttage : valeurs strictement positives finies")
            object.__setattr__(self, "egouttage", {k: float(v) for k, v in self.egouttage.items()})

        if self.reaction is not None:
            if not isinstance(self.reaction, dict) or set(self.reaction) != {
                "mediane",
                "dispersion",
            }:
                raise ValueError("reaction doit donner mediane (s) et dispersion (sans unite)")
            mediane, dispersion = self.reaction["mediane"], self.reaction["dispersion"]
            if not (
                type(mediane) in (int, float)
                and type(dispersion) in (int, float)
                and np.isfinite(mediane)
                and np.isfinite(dispersion)
                and mediane > 0
                and dispersion >= 0
            ):
                raise ValueError("reaction : mediane > 0 et dispersion >= 0, finies")
            object.__setattr__(self, "reaction", {k: float(v) for k, v in self.reaction.items()})
        if type(self.n_agents) is not int or self.n_agents < 1:
            raise ValueError("n_agents doit etre un entier strictement positif")
        if type(self.graine) is not int or self.graine < 0:
            raise ValueError("graine doit etre un entier positif ou nul")
        for nom in (
            "rayon",
            "espacement",
            "bruit",
            "facteur_vitesse",
            "portee",
            "dt",
            "duree",
            "tolerance",
            "pas_guidage",
        ):
            valeur = getattr(self, nom)
            if type(valeur) not in (int, float) or not np.isfinite(valeur):
                raise ValueError(f"{nom} doit etre un nombre reel fini")
            if valeur < 0 or (nom != "bruit" and valeur == 0):
                raise ValueError(f"{nom} hors domaine")
        for nom in ("geometrie", "parametres_milieux", "durees"):
            if not isinstance(getattr(self, nom), dict):
                raise ValueError(f"{nom} doit etre une table YAML (cle: valeur)")
        try:
            geometrie = dict(self.geometrie)
            echelles = geometrie["echelles"]
            if type(echelles) is int:  # un nombre : reparties sur les grands cotes (E2)
                echelles = repartir_echelles(
                    echelles, geometrie["longueur_bassin"], geometrie["largeur_echelle"]
                )
            geometrie["echelles"] = tuple(tuple(e) for e in echelles)
            if "obstacles" in geometrie:
                geometrie["obstacles"] = tuple(
                    o if isinstance(o, ObstacleRectangle) else ObstacleRectangle(**o)
                    for o in geometrie["obstacles"]
                )
            piscine = Piscine(**geometrie)
            milieux = {
                Milieu[nom]: p if isinstance(p, ParametresMilieu) else ParametresMilieu(**p)
                for nom, p in self.parametres_milieux.items()
            }
        except (KeyError, TypeError, AttributeError) as erreur:
            raise ValueError(f"geometrie ou milieux incomplets : {erreur}") from erreur
        if set(milieux) != {Milieu.EAU, Milieu.MOUILLE, Milieu.SEC}:
            raise ValueError("parametres_milieux doit declarer EAU, MOUILLE et SEC")
        if any(p.vitesse <= 0 for p in milieux.values()):
            raise ValueError("les vitesses souhaitees doivent etre positives")
        if set(self.durees) != set(NATURES) or not all(
            type(d) in (int, float) and np.isfinite(d) and d >= 0 for d in self.durees.values()
        ):
            raise ValueError(f"durees doit donner un temps fini positif pour {NATURES}")
        if self.dt > min(p.relaxation for p in milieux.values()):
            raise ValueError("dt doit etre inferieur ou egal aux temps de relaxation")
        if self.frottement_marche is not None:
            if type(self.frottement_marche) not in (int, float):
                raise ValueError("frottement_marche : nombre reel attendu")
            avec_frottement_marche(milieux, self.frottement_marche)  # refuse un exces
            object.__setattr__(self, "frottement_marche", float(self.frottement_marche))
        vitesse_max = self.facteur_vitesse * max(p.vitesse for p in milieux.values())
        if self.navigation is not None:
            vitesse_max *= self.navigation.facteur_maximal  # le plus rapide des individus
        if self.profondeur is not None:  # le nageur le plus rapide est au moins profond
            moins_profond = min(self.profondeur.values())
            facteur_eau = float(facteur_profondeur(np.array([moins_profond]))[0])
            if self.navigation is not None:
                facteur_eau *= self.navigation.facteur_maximal
            vitesse_eau = self.facteur_vitesse * milieux[Milieu.EAU].vitesse * facteur_eau
            vitesse_max = max(vitesse_max, vitesse_eau)
        if self.bruit_marche is not None:
            vitesse_max += self.bruit_marche.norme_maximale
        if self.dt * vitesse_max > self.rayon / 5:
            raise ValueError("dt trop grand : deplacement souhaite par pas > rayon/5")
        if self.egouttage is not None and self.egouttage["pas"] > self.rayon / 2:
            # Le depot est reparti sur l'empreinte du baigneur : il faut plusieurs
            # cases sous un baigneur pour que le film ne depende pas de la grille.
            raise ValueError("egouttage : pas (case) au plus egal a rayon / 2")
        if self.pas_guidage > self.rayon:
            raise ValueError("pas_guidage doit etre inferieur ou egal au rayon")
        # Le long d'un cote, un agent n'est ainsi a portee que d'un site. Aux coins du
        # bassin, les points d'attente des premiers sites de deux cotes voisins sont
        # plus proches (0,15 m avec les valeurs de reference) : un agent peut y etre a
        # portee de deux sites, mais l'attribution du plus proche ne lui en donne qu'un.
        if self.portee >= piscine.pas_rebord / 2:
            raise ValueError("portee doit rester sous la moitie de pas_rebord")
        # La portee de deblocage ne sert qu'apres la portee ordinaire : plus courte, elle
        # ne debloquerait personne. Elle ne tient pas la contrainte ci-dessus : a 0,65 m,
        # avec un rebord tous les 0,6 m, un nageur colle au bord peut etre a portee de
        # trois points d'attente. L'attribution du plus proche ne lui en donne qu'un.
        if self.deblocage is not None and self.deblocage["portee"] <= self.portee:
            raise ValueError("deblocage : la portee doit depasser la portee ordinaire")
        # Ce qui doit tenir partout, coins compris : deux agents immobilises sur le
        # bord, hors de la projection, ne se recouvrent pas.
        bords = np.array([s.position for s in piscine.sites()])
        i, j = np.triu_indices(len(bords), 1)
        if np.min(np.hypot(*(bords[i] - bords[j]).T)) < 2 * self.rayon:
            raise ValueError("deux sites de franchissement sont a moins d'un diametre")
        if self.espacement - 2 * self.bruit < 2 * self.rayon:
            raise ValueError("espacement insuffisant pour garantir le non-recouvrement initial")
        # Des la lecture de la configuration, et non apres tout le calcul (revue de #103).
        piscine.valider_obstacles(self.rayon)
        object.__setattr__(self, "piscine", piscine)
        object.__setattr__(self, "parametres_milieux", milieux)
        object.__setattr__(self, "durees", {n: float(d) for n, d in self.durees.items()})
        candidats = _grille_initiale(self)
        if candidats.shape[0] < self.n_agents:
            raise ValueError(f"le bassin ne loge que {candidats.shape[0]} agents a cet espacement")

    def en_dictionnaire(self) -> dict:
        """Parametres effectifs, serialisables en JSON (milieux par nom)."""
        resultat = {f.name: getattr(self, f.name) for f in fields(self) if f.init}
        if self.chutes is not None:
            resultat["chutes"] = asdict(self.chutes)
        if self.navigation is not None:
            resultat["navigation"] = asdict(self.navigation)
        if self.bruit_marche is not None:
            resultat["bruit_marche"] = asdict(self.bruit_marche)
        geometrie = {
            **self.geometrie,
            "echelles": [list(e) for e in self.piscine.echelles],
        }
        if self.piscine.obstacles:
            geometrie["obstacles"] = [
                {
                    "x_min": o.x_min,
                    "x_max": o.x_max,
                    "y_min": o.y_min,
                    "y_max": o.y_max,
                }
                for o in self.piscine.obstacles
            ]
        resultat["geometrie"] = geometrie
        resultat["parametres_milieux"] = {
            m.name: {
                "relaxation": p.relaxation,
                "acceleration_max": p.acceleration_max,
                "vitesse": p.vitesse,
            }
            for m, p in self.parametres_milieux.items()
        }
        return resultat


def _grille_initiale(p: ParametresPiscine) -> np.ndarray:
    """Emplacements candidats dans l'eau, a l'espacement donne, loin du bord."""
    b, marge = p.piscine.bassin, p.rayon + p.bruit + 1e-9
    xs = np.arange(b.x_min + marge, b.x_max - marge + 1e-12, p.espacement)
    ys = np.arange(b.y_min + marge, b.y_max - marge + 1e-12, p.espacement)
    return np.array([[x, y] for x in xs for y in ys]).reshape(-1, 2)


def positions_initiales(p: ParametresPiscine) -> np.ndarray:
    """N emplacements tires sans remise parmi la grille du bassin, perturbes (graine)."""
    rng = generateur(p.graine)
    candidats = _grille_initiale(p)
    choix = rng.choice(candidats.shape[0], size=p.n_agents, replace=False)
    return candidats[np.sort(choix)] + rng.uniform(-p.bruit, p.bruit, size=(p.n_agents, 2))


@dataclass(frozen=True)
class ResultatPiscine:
    """Trajectoire et evenements.

    Attributes:
        t, x, v: instants (P,), positions et vitesses (P, N, 2), en s, m, m/s.
        etats: (P, N) entiers, 0 eau, 1 franchissement, 2 plage, 3 sorti.
        rayons: (N,), en m.
        franchissements: (M, 4) [agent, site, debut, fin] ; fin = reintroduction.
        natures: nature de chaque site, par indice.
        sorties: (N,) instant de passage de la porte, en s ; NaN si jamais sorti.
        deblocages: nombre de franchissements commences par la regle de deblocage.
        contraintes: (P, N, 2) acceleration imposee par les contacts et les murs a
            chaque instant archive, (v - v_libre) / dt en m/s^2 ; 0 pour un agent
            inactif.
            None sauf si `simuler_piscine(..., contraintes=True)`.

        eau_sol: si l'egouttage est actif, film d'eau (K, nx, ny) en L/m^2 sur la grille
            de `ChampEgouttage`, toutes les `PERIODE_EAU` s, aux instants `t_eau` (K,).
        fraction_mouillee: (P,) part de la plage seche devenue mouillee, a chaque
            instant archive ; None sans egouttage.
    """

    t: np.ndarray
    x: np.ndarray
    v: np.ndarray
    etats: np.ndarray
    rayons: np.ndarray
    franchissements: np.ndarray
    natures: tuple[str, ...]
    sorties: np.ndarray
    projection: ProjectionExclusion
    parametres: ParametresPiscine
    violation_tous_pas: float | None = None
    chutes: tuple[EvenementChute, ...] = ()
    deblocages: int = 0
    contraintes: np.ndarray | None = None

    eau_sol: np.ndarray | None = None
    t_eau: np.ndarray | None = None
    fraction_mouillee: np.ndarray | None = None

    reactions: np.ndarray | None = None  # (N,) instant de reaction de chaque agent, en s

    def violation_paroi_max(self) -> float:
        """Plus grand depassement des murs, sur tous les agents actifs et tous les instants."""
        if self.violation_tous_pas is not None:
            return self.violation_tous_pas
        pire = 0.0
        for x, e, t in zip(self.x, self.etats, self.t, strict=True):
            actifs = (e == EAU) | (e == PLAGE)
            if np.any(actifs):
                pire = max(
                    pire, self.parametres.piscine.violation(x[actifs], self.rayons[actifs], t)
                )
        return pire

    def temps_evacuation(self, fraction: float = 1.0) -> float:
        """Instant ou la fraction donnee de la population est sortie ; +inf sinon.

        Delegue a `observables.sortie.Sorties`, qui controle aussi `fraction`.
        """
        return Sorties(self.sorties).temps_evacuation(fraction)


def _attribuer_sites(distances: np.ndarray, portee: float) -> list[tuple[int, int]]:
    """Couples (ligne, colonne) a portee, du plus proche au plus loin, chacun pris une fois.

    `distances` (A, S) separe A agents candidats de S sites libres. On sert d'abord le
    couple le plus proche, puis le suivant parmi les agents et sites restants : le
    resultat depend des positions, pas de l'ordre des agents (indices en dernier
    recours, pour les egalites exactes).
    """
    lignes, colonnes = np.nonzero(distances <= portee)
    ordre = np.lexsort((colonnes, lignes, distances[lignes, colonnes]))
    pris_lignes, pris_colonnes, couples = set(), set(), []
    for k in ordre:
        a, s = int(lignes[k]), int(colonnes[k])
        if a not in pris_lignes and s not in pris_colonnes:
            pris_lignes.add(a)
            pris_colonnes.add(s)
            couples.append((a, s))
    return couples


def verifier_coherence(
    etat: np.ndarray, occupant: np.ndarray, site_agent: np.ndarray, x: np.ndarray, piscine
) -> None:
    """Leve RuntimeError si les etats, les sites et les positions se contredisent.

    Args:
        etat: (N,) etat de chaque agent.
        occupant: (S,) agent qui occupe chaque site, -1 si libre.
        site_agent: (N,) site occupe ou dernier site occupe par chaque agent.
        x: (N, 2) positions, en m.
        piscine: la geometrie, pour le cote du bord ou se trouve chaque centre.
    """
    if np.any((etat < EAU) | (etat > SORTI)):
        raise RuntimeError("etat inconnu : un agent n'est dans aucun des quatre etats")
    occupes = np.flatnonzero(occupant >= 0)
    en_franchissement = np.flatnonzero(etat == FRANCHISSEMENT)
    if not np.array_equal(np.sort(occupant[occupes]), en_franchissement):
        raise RuntimeError(
            "sites et franchissements incoherents : un site occupe sans agent en "
            "franchissement, un agent en franchissement sans site, ou deux sites par agent"
        )
    if np.any(site_agent[occupant[occupes]] != occupes):
        raise RuntimeError("un agent en franchissement ne designe pas le site qu'il occupe")
    dans = piscine.dans_bassin(x)
    if not np.all(dans[etat == EAU]) or np.any(dans[etat == PLAGE]):
        raise RuntimeError("un agent est du mauvais cote du bord du bassin pour son etat")


def simuler_piscine(
    p: ParametresPiscine, *, archiver_tous: int = 1, contraintes: bool = False
) -> ResultatPiscine:
    """Simule l'evacuation jusqu'a la sortie du dernier agent ou jusqu'a `duree`.

    Args:
        contraintes: enregistrer aussi, a chaque instant archive, l'acceleration que
            la projection impose a chaque agent, (v - v_libre) / dt : contacts et murs
            confondus, c'est la grandeur que la bousculade lit deja. La trajectoire ne
            change pas, au bit pres.
    """
    if type(archiver_tous) is not int or archiver_tous < 1:
        raise ValueError("archiver_tous doit etre un entier strictement positif")
    piscine = p.piscine
    facteur_eau = None
    if p.profondeur is not None:
        gauche, droite = p.profondeur["gauche"], p.profondeur["droite"]

        def facteur_eau(points: np.ndarray) -> np.ndarray:
            """Facteur de vitesse dans l'eau a ces positions, selon la profondeur (D2)."""
            return facteur_profondeur(profondeur(points, piscine.bassin, gauche, droite))

    guidage = GuidagePiscine(
        piscine,
        p.parametres_milieux,
        p.rayon,
        p.pas_guidage,
        p.durees,
        p.facteur_vitesse,
        facteur_eau=facteur_eau,
    )
    gestionnaire = (
        GestionnaireChutes(p.n_agents, p.chutes, p.graine) if p.chutes is not None else None
    )
    actifs = np.empty(0, dtype=np.int64)  # relu par la direction, a chaque pas

    def direction_avec_chutes(etat_courant: State) -> np.ndarray:
        """Direction modifiee AVANT la relaxation, pour que a_max borne aussi la chute.

        Modifier la vitesse libre arreterait un agent qui tombe en un seul pas. Un agent
        au sol n'a plus de direction et freine donc comme les autres ; celui qui contourne
        tourne sa direction unitaire. Les nageurs ne voient pas les corps sur la plage.
        """
        direction = guidage(etat_courant)
        sur_plage = etat[actifs] == PLAGE
        if np.any(sur_plage):
            direction[sur_plage] = gestionnaire.vitesses_desirees_effectives(
                x=etat_courant.x[sur_plage],
                vitesse_desiree_nominale=direction[sur_plage],
                rayons_nominaux=r[actifs[sur_plage]],
                indices=actifs[sur_plage],
            )
        return direction

    carte = CartePiscine(piscine)
    direction_base = guidage if gestionnaire is None else direction_avec_chutes
    site_vise = np.full(p.n_agents, -1, dtype=np.int64)  # choix du site (D3), -1 : aucun

    def direction_avec_choix(etat_courant: State) -> np.ndarray:
        """Un nageur qui a choisi son site nage droit vers son point d'attente."""
        direction = np.array(direction_base(etat_courant), dtype=float)
        k = site_vise[actifs]
        vise = (k >= 0) & (etat[actifs] == EAU)
        if np.any(vise):
            ecart = attentes[k[vise]] - etat_courant.x[vise]
            norme = np.hypot(ecart[:, 0], ecart[:, 1])
            loin = norme > 1e-9
            unitaire = np.zeros_like(ecart)
            unitaire[loin] = ecart[loin] / norme[loin, None]
            direction[vise] = unitaire
        return direction

    navigation = p.navigation
    if navigation is not None:
        # Navigation locale sur la plage (#158) : chaque agent a sa vitesse souhaitee,
        # nageurs compris, et les agents de la plage choisissent leur direction par les
        # heuristiques de Moussaid et al. (2011). Les nageurs gardent le guidage du champ
        # de l'eau ; les agents en franchissement ne sont vus par personne.
        facteurs_navigation = facteurs_individuels(p.n_agents, navigation, p.graine)
        largeur, longueur = piscine.largeur_emprise, piscine.longueur_emprise
        scene = ScenePlage(
            boite=(0.0, longueur + piscine.profondeur_porte + navigation.horizon, 0.0, largeur),
            rectangles=(piscine.bassin, *piscine.montants, *piscine.obstacles),
        )

        def vitesse_navigation(etat_courant, e, nominale, tau, u):
            sur_plage = etat[actifs] == PLAGE
            if not np.any(sur_plage):
                return u
            u = u.copy()
            x_plage = etat_courant.x[sur_plage]
            u[sur_plage] = vitesses_souhaitees(
                x_plage,
                etat_courant.v[sur_plage],
                etat_courant.r[sur_plage],
                nominale[sur_plage],
                e[sur_plage],
                tau[sur_plage],
                scene,
                navigation,
                guidage.temps(x_plage),
            )
            return u

    def facteur_individuel(etat_courant: State) -> np.ndarray:
        """Facteur de vitesse de chaque agent actif : dispersion de la navigation (tous les
        agents, #163) multipliee par le facteur de profondeur (nageurs du bassin, #186)."""
        if navigation is not None:
            facteurs = np.array(facteurs_navigation[actifs], dtype=float)
        else:
            facteurs = np.ones(etat_courant.n)
        if facteur_eau is not None:
            dans = piscine.dans_bassin(etat_courant.x)
            if np.any(dans):
                facteurs[dans] *= facteur_eau(etat_courant.x[dans])
        return facteurs

    egout = None
    if p.egouttage is not None:
        egout = ChampEgouttage(
            CartePiscine(piscine),
            piscine.longueur_emprise + piscine.profondeur_porte,
            piscine.largeur_emprise,
            p.egouttage["pas"],
            p.egouttage["seuil"],
        )
        carte = egout  # adherence, vitesse et chutes lisent la trainee a chaque pas
        sec_initial = CartePiscine(piscine)(egout.centres().reshape(-1, 2)).reshape(
            egout.eau.shape
        ) == int(Milieu.SEC)

    # Chaine des directions : guidage (et chutes), choix du site (#188), puis la reaction,
    # appliquee en dernier : qui n'a pas reagi reste sur place, quel que soit le site choisi.
    # La navigation (#163) ne touche que la plage, ou personne n'arrive avant d'avoir reagi
    # (pas de franchissement avant la reaction).
    direction_choisie = direction_base if p.choix_site is None else direction_avec_choix
    reactions = (
        None
        if p.reaction is None
        else instants_reaction(
            p.n_agents, p.reaction["mediane"], p.reaction["dispersion"], p.graine
        )
    )

    def direction_avec_reaction(etat_courant: State) -> np.ndarray:
        """Direction nulle tant que l'agent n'a pas reagi : il reste sur place, ou freine."""
        direction = np.array(direction_choisie(etat_courant), dtype=float)
        direction[t < reactions[actifs]] = 0.0
        return direction

    fluctuations = (
        None
        if p.bruit_marche is None
        else ProcessusFluctuations(p.n_agents, p.bruit_marche, p.graine)
    )

    def perturbation_marche(etat_courant: State, dt_pas: float) -> np.ndarray:
        autorises = None if reactions is None else (t >= reactions[actifs])
        return fluctuations.avancer(dt_pas, actifs, autorises=autorises)

    # L'adherence disponible pour manoeuvrer : celle du sol, moins ce que la marche en
    # consomme (#201). Le module de chutes garde l'adherence entiere du sol, mu g : la loi
    # de glissade qui tiendrait compte de la marche reste a calibrer (#130).
    milieux_marche = avec_frottement_marche(p.parametres_milieux, p.frottement_marche)
    libre = pas_libre_milieux(
        direction_choisie if reactions is None else direction_avec_reaction,
        carte,
        milieux_marche,
        facteur_vitesse=p.facteur_vitesse,
        temps_espacement=p.temps_espacement,
        avancement=guidage.temps if p.temps_espacement is not None else None,
        groupe_meneur=piscine.dans_bassin if p.temps_espacement is not None else None,
        facteur_individuel=(
            facteur_individuel if navigation is not None or facteur_eau is not None else None
        ),
        vitesse_souhaitee=vitesse_navigation if navigation is not None else None,
        perturbation=perturbation_marche if fluctuations is not None else None,
    )
    # La bousculade lit la correction de projection du pas : on garde la vitesse libre
    # calculee par le pas lui-meme, au lieu de rappeler le guidage (revue de #102).
    bousculade = gestionnaire is not None and gestionnaire.parametres.lambda_bousculade > 0.0
    memoriser = bousculade or contraintes
    derniere_v_libre: list[np.ndarray] = []

    def libre_memorisee(etat_courant: State, dt: float) -> np.ndarray:
        v_libre = libre(etat_courant, dt)
        derniere_v_libre[:] = [v_libre]
        return v_libre

    projection = ProjectionExclusion(piscine.projeter, tolerance=p.tolerance, strict=True)
    sites = guidage.sites
    attentes = np.array([s.attente(p.rayon) for s in sites])
    arrivees = np.array([s.arrivee(p.rayon) for s in sites])
    positions_bord = np.array([s.position for s in sites])
    durees = np.array([p.durees[s.nature] for s in sites])
    x_porte, (_, y_bas), (_, y_haut) = piscine.longueur_emprise, *piscine.porte
    dehors = np.array([x_porte + piscine.profondeur_porte, 0.5 * (y_bas + y_haut)])

    n = p.n_agents
    x = positions_initiales(p)
    v = np.zeros((n, 2))
    r = np.full(n, p.rayon)
    etat = np.full(n, EAU, dtype=np.int64)
    occupant = np.full(len(sites), -1, dtype=np.int64)
    fin = np.zeros(len(sites))
    if p.choix_site is not None:
        periode_choix = max(1, round(p.choix_site["periode"] / p.dt))
        temps_apres = guidage.temps(arrivees)  # plage : de l'arrivee du site a la porte
        v_eau = p.facteur_vitesse * p.parametres_milieux[Milieu.EAU].vitesse
    debut_agent = np.full(n, np.nan)
    site_agent = np.full(n, -1, dtype=np.int64)
    sorties = np.full(n, np.nan)
    evenements: list[list[float]] = []
    correction_derniere = np.zeros((n, 2))
    contrainte = np.zeros((n, 2))  # m/s^2, du dernier pas ; 0 pour un agent inactif
    historique_c = [contrainte.copy()]
    immobile = np.zeros(n)  # s : duree depuis laquelle chaque agent ne bouge plus (#127)
    sur_plage_depuis = np.full(n, np.nan)  # s : instant de pose sur la plage (egouttage)
    periode_eau = max(1, round(PERIODE_EAU / p.dt))
    historique_eau = [egout.eau.copy()] if egout is not None else []
    historique_t_eau = [0.0]
    historique_mouille = [0.0]
    n_deblocages = 0

    t = 0.0
    historique_t, historique_x, historique_v, historique_e = (
        [t],
        [x.copy()],
        [v.copy()],
        [etat.copy()],
    )
    n_pas = int(np.ceil(p.duree / p.dt))
    violation = max(0.0, piscine.violation(x, r, t))
    for pas in range(1, n_pas + 1):
        actifs = np.flatnonzero((etat == EAU) | (etat == PLAGE))
        if p.choix_site is not None:
            site_vise[etat != EAU] = -1
            nageurs = np.flatnonzero(etat == EAU)
            if reactions is not None:  # qui n'a pas reagi ne vise aucun site
                nageurs = nageurs[t >= reactions[nageurs]]
            if nageurs.size and (pas - 1) % periode_choix == 0:
                restes = np.where(occupant >= 0, np.maximum(fin - t, 0.0), 0.0)
                if p.choix_site["mode"] == "coordonne":
                    sans_file = couts_sites(
                        x[nageurs],
                        attentes,
                        v_eau,
                        durees,
                        temps_apres,
                        0 * durees,
                        restes,
                        facteur_eau=facteur_eau,
                    )
                    ordre = np.argsort(guidage.temps(x[nageurs]), kind="stable")
                    site_vise[nageurs] = attribuer_coordonne(sans_file, durees, ordre)
                else:
                    actuels = site_vise[nageurs]
                    # La file devant soi seulement (#202) : ni soi-meme, ni ceux de derriere.
                    files = files_devant(x[nageurs], attentes, actuels)
                    # La profondeur ralentit aussi le trajet que le nageur estime (#202).
                    couts = couts_sites(
                        x[nageurs],
                        attentes,
                        v_eau,
                        durees,
                        temps_apres,
                        files,
                        restes,
                        facteur_eau=facteur_eau,
                    )
                    portee = (
                        np.hypot(
                            x[nageurs, None, 0] - attentes[None, :, 0],
                            x[nageurs, None, 1] - attentes[None, :, 1],
                        )
                        < p.choix_site["portee"]
                    )
                    site_vise[nageurs] = choisir(couts, actuels, p.choix_site["marge"], portee)
        avant = x.copy()
        # Rayons imposes pendant ce pas : les corps au sol occupent plus de place.
        r_pas = r if gestionnaire is None else gestionnaire.rayons_effectifs(r, instant=t)
        if actifs.size:
            if gestionnaire is not None:
                plagistes = actifs[etat[actifs] == PLAGE]
                if plagistes.size > 0:
                    sols = [p.parametres_milieux[Milieu(m)] for m in carte(x[plagistes])]
                    xp, vp, rp = x[plagistes], v[plagistes], r_pas[plagistes]
                    tau_p = np.array([sol.relaxation for sol in sols])
                    amax_p = np.array([sol.acceleration_max for sol in sols])
                    e_plage = guidage(State(x=xp, v=vp, r=rp, t=t))
                    e_eff = gestionnaire.vitesses_desirees_effectives(
                        x=xp,
                        vitesse_desiree_nominale=e_plage,
                        rayons_nominaux=r[plagistes],
                        indices=plagistes,
                    )
                    if reactions is not None:
                        e_eff = np.array(e_eff, dtype=float)
                        e_eff[t < reactions[plagistes]] = 0.0
                    v_nom = p.facteur_vitesse * np.array([sol.vitesse for sol in sols])
                    if navigation is not None:
                        v_nom = v_nom * np.asarray(facteurs_navigation[plagistes], dtype=float)
                    v_des = v_nom
                    if p.temps_espacement is not None:
                        v_des = v_des * facteur_espacement(
                            xp, rp, e_eff, guidage.temps(xp), v_des, p.temps_espacement
                        )
                    u_eff = v_des[:, None] * e_eff
                    if navigation is not None:
                        u_eff = vitesses_souhaitees(
                            xp, vp, rp, v_nom, e_eff, tau_p, scene, navigation, guidage.temps(xp)
                        )
                    if reactions is not None:
                        u_eff[t < reactions[plagistes]] = 0.0
                    gestionnaire.mettre_a_jour(
                        instant=t,
                        dt=p.dt,
                        x=xp,
                        v=vp,
                        vitesse_desiree=u_eff,
                        a_max=amax_p,
                        tau=tau_p,
                        rayons_nominaux=r[plagistes],
                        indices=plagistes,
                        correction_projection=correction_derniere[plagistes],
                    )
                    # Un agent releve a l'instant t retrouve aussitot son rayon debout, et un
                    # agent qui vient de tomber part de r (progression = 0 a t0 = t).
                    r_pas = gestionnaire.rayons_effectifs(r, instant=t)

            nouveau = pas_semi_implicite(
                State(x=x[actifs], v=v[actifs], r=r_pas[actifs], t=t),
                p.dt,
                libre_memorisee if memoriser else libre,
                projection,
            )
            if bousculade:
                # Correction du SEUL pas ecoule : un agent immobile pendant ce pas (sur le
                # bord, en franchissement) n'en a aucune. Sans remise a zero, un baigneur
                # reintroduit sur la plage relisait celle de son dernier pas dans l'eau.
                correction_derniere.fill(0.0)
                correction_derniere[actifs] = (nouveau.v - derniere_v_libre[0]) * p.dt

            if contraintes:
                contrainte.fill(0.0)
                contrainte[actifs] = (nouveau.v - derniere_v_libre[0]) / p.dt

            # Deplacement MESURE, corrections de contact comprises : le controle de dt
            # ne porte que sur la vitesse souhaitee, et la projection peut aller plus vite.
            deplacement = np.max(np.hypot(*(nouveau.x - x[actifs]).T))
            if deplacement > p.rayon / 5 * (1 + 1e-12):
                raise ValueError(
                    f"deplacement mesure de {deplacement:.3g} m en un pas, > rayon/5 a "
                    f"t = {t:.2f} s ; reduire dt"
                )
            if p.deblocage is not None:
                lent = np.hypot(*(nouveau.x - x[actifs]).T) < p.deblocage["vitesse"] * p.dt
                if reactions is not None:
                    lent &= t >= reactions[actifs]  # attendre l'alarme n'est pas etre bloque
                immobile[actifs] = np.where(lent, immobile[actifs] + p.dt, 0.0)
            x[actifs], v[actifs] = nouveau.x, nouveau.v
        t = pas * p.dt  # sans accumulation d'arrondis : les durees restent exactes

        # Egouttage : chaque baigneur de la plage depose l'eau perdue pendant ce pas.
        if egout is not None:
            ruisselants = np.flatnonzero(etat == PLAGE)
            if ruisselants.size:
                depuis = t - p.dt - sur_plage_depuis[ruisselants]
                egout.deposer(
                    x[ruisselants],
                    debit_egouttage(p.egouttage["volume"], p.egouttage["duree"], depuis) * p.dt,
                    rayons=r[ruisselants],  # sur l'empreinte : film independant de la grille
                )

        # Sorties : passage de la ligne de la porte, instant interpole.
        sortants = np.flatnonzero((etat == PLAGE) & (x[:, 0] >= x_porte))
        for i in sortants:
            s = (x_porte - avant[i, 0]) / (x[i, 0] - avant[i, 0])
            sorties[i] = t - p.dt + s * p.dt
            etat[i] = SORTI
            x[i], v[i] = dehors, 0.0
            if gestionnaire is not None:
                gestionnaire.retirer(int(i))

        # Fins de franchissement : reintroduction des que le point d'arrivee est libre.
        for k in np.flatnonzero((occupant >= 0) & (fin <= t + 1e-12)):
            i = occupant[k]
            sur_place = np.flatnonzero((etat == EAU) | (etat == PLAGE))
            if sur_place.size:
                r_eff = (
                    gestionnaire.rayons_effectifs(r, instant=t)[sur_place]
                    if gestionnaire is not None
                    else r[sur_place]
                )
                ecart = np.hypot(*(x[sur_place] - arrivees[k]).T) - r_eff - r[i]
                if np.min(ecart) < -p.tolerance:
                    continue  # place occupee : l'agent attend sur le bord, le site reste pris
            etat[i], x[i], v[i] = PLAGE, arrivees[k], 0.0
            sur_plage_depuis[i] = t
            occupant[k] = -1
            evenements.append([i, k, debut_agent[i], t])

        # Debuts de franchissement : un agent de l'eau pres du point d'attente d'un site
        # libre. Les couples les plus proches sont servis d'abord.
        # Puis, si la regle est active, les nageurs bloques assez longtemps pres d'un site
        # encore libre, a la portee de deblocage (#127).
        portees = [p.portee] + ([p.deblocage["portee"]] if p.deblocage is not None else [])
        for rang, portee in enumerate(portees):
            nageurs = etat == EAU
            if reactions is not None:
                nageurs &= t >= reactions  # pas de franchissement avant la reaction
            if rang:
                nageurs &= immobile >= p.deblocage["delai"] - 1e-9
            nageurs = np.flatnonzero(nageurs)
            libres = np.flatnonzero(occupant < 0)
            if not (nageurs.size and libres.size):
                continue
            distances = np.hypot(
                x[nageurs, None, 0] - attentes[None, libres, 0],
                x[nageurs, None, 1] - attentes[None, libres, 1],
            )
            for a, s in _attribuer_sites(distances, portee):
                i, k = nageurs[a], libres[s]
                occupant[k], fin[k] = i, t + durees[k]
                etat[i], debut_agent[i], site_agent[i] = FRANCHISSEMENT, t, k
                x[i], v[i] = positions_bord[k], 0.0
                n_deblocages += rang

        verifier_coherence(etat, occupant, site_agent, x, piscine)
        actifs = (etat == EAU) | (etat == PLAGE)
        if np.any(actifs):
            violation = max(violation, piscine.violation(x[actifs], r_pas[actifs], t))
        fini = np.all(etat == SORTI)
        if pas % archiver_tous == 0 or pas == n_pas or fini:
            historique_t.append(t)
            historique_x.append(x.copy())
            historique_v.append(v.copy())
            historique_e.append(etat.copy())
            # Un agent devenu inactif pendant ce pas (bord, sortie) n'a plus de contrainte.
            historique_c.append(np.where(actifs[:, None], contrainte, 0.0))

            if egout is not None:
                historique_mouille.append(egout.fraction_mouillee(sec_initial))
        if egout is not None and (pas % periode_eau == 0 or fini or pas == n_pas):
            historique_eau.append(egout.eau.copy())
            historique_t_eau.append(t)
        if fini:
            break

    return ResultatPiscine(
        t=np.array(historique_t),
        x=np.stack(historique_x),
        v=np.stack(historique_v),
        etats=np.stack(historique_e),
        rayons=r,
        franchissements=np.array(evenements, dtype=float).reshape(-1, 4),
        natures=tuple(s.nature for s in sites),
        sorties=sorties,
        projection=projection,
        parametres=p,
        violation_tous_pas=violation,
        chutes=gestionnaire.historique if gestionnaire is not None else (),
        deblocages=n_deblocages,
        contraintes=np.stack(historique_c) if contraintes else None,
        eau_sol=np.stack(historique_eau) if egout is not None else None,
        t_eau=np.array(historique_t_eau) if egout is not None else None,
        fraction_mouillee=np.array(historique_mouille) if egout is not None else None,
        reactions=reactions,
    )
