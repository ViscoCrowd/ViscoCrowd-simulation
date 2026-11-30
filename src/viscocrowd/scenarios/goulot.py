"""Etalonnage E0 : debit d'un goulot sec, sur le protocole de Seyfried et al. (2009).

Les experiences de Seyfried et al. (2009, tableau 2) mesurent le debit specifique
J_s = Delta N / (Delta t * b) d'une foule de 20 a 60 personnes, partie d'une zone
d'attente a 3,3 pers/m^2 dont le centre est a 3 m de l'entree d'un goulot de
2,8 m de long et de largeur b = 0,8 a 1,2 m. Le passage est compte a 0,4 m apres
l'entree du goulot. Mesures : J_s de 1,61 a 2,31 pers/(m.s) selon b et N.

Ce banc reproduit ce protocole pour comparer notre modele a une mesure connue, en
sol sec seul, avant toute campagne piscine (spec § 4, E0). Il n'ajuste rien : il
mesure. Le seul reglage, le temps d'espacement de `model.espacement`, vient de la
configuration ; sa valeur est une proposition soumise au groupe.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from viscocrowd.core.integrator import pas_semi_implicite
from viscocrowd.core.rng import generateur
from viscocrowd.core.state import State
from viscocrowd.core.verifications import exiger_scalaire_fini
from viscocrowd.geometry.projection import ProjectionExclusion
from viscocrowd.geometry.salle import SalleGoulot
from viscocrowd.model.eikonal import ChampEikonal, GrilleReguliere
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
from viscocrowd.observables.debit import franchissements


@dataclass(frozen=True)
class ParametresGoulot:
    """Tous les choix du banc, explicites dans le YAML, en unites SI."""

    longueur: float  # salle, m
    largeur: float  # salle, m
    largeur_goulot: float  # b, m
    longueur_goulot: float  # m
    n_agents: int
    rayon: float  # m
    densite_initiale: float  # pers/m^2 dans la zone d'attente
    distance_attente: float  # m, du centre de la zone d'attente a l'entree du goulot
    largeur_attente: float  # m
    bruit: float  # m, perturbation du reseau initial
    sec: dict  # relaxation, acceleration_max, vitesse
    facteur_vitesse: float
    dispersion_rayon: float  # rayons uniformes dans [r (1 - d), r (1 + d)]
    bruit_direction: float  # rad, ecart-type stationnaire de l'angle de la direction
    correlation_bruit: float  # s, temps de correlation de ce bruit
    position_mesure: float  # m apres l'entree du goulot
    dt: float
    duree: float
    tolerance: float
    pas_guidage: float
    graine: int
    # s, T de model.espacement. Facultatif : une configuration sans cette cle garde le
    # modele sans reglage, comme avant la proposition E0.
    temps_espacement: float | None = None
    # Navigation locale de Moussaid et al. (2011), comme sur la plage de la piscine (#158).
    # Sa seconde heuristique est une regle vitesse-espacement : avec elle, temps_espacement
    # doit etre null, sinon les deux regles se cumuleraient.
    navigation: ParametresNavigation | dict | None = None
    # Frottement requis par la marche (RCOF, #201), comme sur la plage de la piscine.
    frottement_marche: float | None = None

    def __post_init__(self) -> None:
        if self.navigation is not None:
            if isinstance(self.navigation, dict):
                object.__setattr__(self, "navigation", ParametresNavigation(**self.navigation))
            elif not isinstance(self.navigation, ParametresNavigation):
                raise ValueError(
                    "navigation doit etre un dictionnaire ou une instance de ParametresNavigation"
                )
            if self.temps_espacement is not None:
                raise ValueError("navigation et temps_espacement ne se cumulent pas : choisir")
        if type(self.n_agents) is not int or self.n_agents < 2:
            raise ValueError("n_agents doit etre un entier >= 2")
        if type(self.graine) is not int or self.graine < 0:
            raise ValueError("graine doit etre un entier positif ou nul")
        for nom in (
            "longueur",
            "largeur",
            "largeur_goulot",
            "longueur_goulot",
            "rayon",
            "densite_initiale",
            "distance_attente",
            "largeur_attente",
            "bruit",
            "facteur_vitesse",
            "dispersion_rayon",
            "bruit_direction",
            "correlation_bruit",
            "position_mesure",
            "dt",
            "duree",
            "tolerance",
            "pas_guidage",
        ):
            valeur = getattr(self, nom)
            if type(valeur) not in (int, float) or not np.isfinite(valeur):
                raise ValueError(f"{nom} doit etre un nombre reel fini")
            peut_etre_nul = nom in ("bruit", "dispersion_rayon", "bruit_direction")
            if valeur < 0 or (not peut_etre_nul and valeur == 0):
                raise ValueError(f"{nom} hors domaine")
        if self.temps_espacement is not None:
            # Une chaine YAML comme "0.3" ferait echouer np.isfinite par TypeError.
            if type(self.temps_espacement) not in (int, float):
                raise ValueError("temps_espacement doit etre null ou un nombre reel")
            exiger_scalaire_fini(
                "temps_espacement", self.temps_espacement, strictement_positif=True
            )
        if self.dispersion_rayon >= 1.0:
            raise ValueError("dispersion_rayon doit etre inferieure a 1")
        sec = self.sec if isinstance(self.sec, ParametresMilieu) else ParametresMilieu(**self.sec)
        object.__setattr__(self, "sec", sec)
        if self.frottement_marche is not None:
            if type(self.frottement_marche) not in (int, float):
                raise ValueError("frottement_marche : nombre reel attendu")
            avec_frottement_marche({Milieu.SEC: sec}, self.frottement_marche)
            object.__setattr__(self, "frottement_marche", float(self.frottement_marche))
        SalleGoulot(self.longueur, self.largeur, self.largeur_goulot, self.longueur_goulot)
        if 2 * self.rayon_max >= self.largeur_goulot:
            raise ValueError("un agent doit pouvoir passer le goulot")
        if self.position_mesure >= self.longueur_goulot:
            raise ValueError("la ligne de mesure doit etre dans le goulot")
        rayon_min = self.rayon * (1 - self.dispersion_rayon)
        vitesse_max = self.facteur_vitesse * sec.vitesse
        if self.navigation is not None:
            vitesse_max *= self.navigation.facteur_maximal  # le plus rapide des individus
        if self.dt > sec.relaxation or self.dt * vitesse_max > rayon_min / 5:
            raise ValueError("dt trop grand : dt <= tau et deplacement par pas <= rayon/5")
        if self.pas_guidage > rayon_min:
            raise ValueError("pas_guidage doit etre inferieur ou egal au plus petit rayon")
        # Le bruit est tire sur x ET y : un centre bouge d'au plus sqrt(2) * bruit, et deux
        # voisins du reseau (pas a, dans n'importe quelle direction) se rapprochent d'au plus
        # 2 sqrt(2) bruit. Une borne a - 2 bruit ne valait que pour des voisins alignes sur
        # un axe : graine 5 et bruit 0,09 donnaient 3,3 cm de recouvrement initial (revue).
        a = self.pas_reseau
        if a - 2 * np.sqrt(2) * self.bruit < 2 * self.rayon_max:
            raise ValueError(
                "densite initiale ou bruit trop forts pour ce rayon : les disques se recouvrent"
            )
        _reseau_attente(self)  # controle la place disponible dans la salle

    @property
    def rayon_max(self) -> float:
        return self.rayon * (1 + self.dispersion_rayon)

    @property
    def rayon_min(self) -> float:
        return self.rayon * (1 - self.dispersion_rayon)

    @property
    def pas_reseau(self) -> float:
        """Pas du reseau hexagonal de densite `densite_initiale`, en m."""
        return float(np.sqrt(2.0 / (np.sqrt(3.0) * self.densite_initiale)))

    @property
    def geometrie(self) -> SalleGoulot:
        return SalleGoulot(self.longueur, self.largeur, self.largeur_goulot, self.longueur_goulot)


def _reseau_attente(p: ParametresGoulot) -> np.ndarray:
    """Les N noeuds d'un reseau hexagonal les plus proches du centre de la zone d'attente.

    Le reseau a un nombre impair de rangees, centrees sur l'axe du goulot : les rangees
    j et -j ont le meme decalage, et le reseau est symetrique par rapport a l'axe. On
    garde les N noeuds de plus petit ecart en x au centre, puis de plus petit ecart a
    l'axe, en prenant les noeuds symetriques par paires. La zone a ainsi la densite
    voulue, son centre a la distance voulue du goulot, et la foule est symetrique par
    rapport a l'axe a un agent pres quand N l'impose. (Un tri stable sur x seul
    prenait toujours les rangees basses en premier.)
    """
    a = p.pas_reseau
    h = a * np.sqrt(3) / 2
    centre = np.array([p.longueur - p.distance_attente, p.largeur / 2])
    m = int(np.floor((p.largeur_attente / 2 - h / 2) / h + 1e-9))
    if m < 0:
        raise ValueError("la zone d'attente est plus etroite qu'une rangee")
    rangees = np.arange(-m, m + 1)
    k = int(np.ceil(p.n_agents / rangees.size / 2)) + 1
    points = np.array(
        [
            [centre[0] + (i + 0.5 * (j % 2)) * a, centre[1] + j * h]
            for j in rangees
            for i in range(-k, k + 1)
        ]
    )
    dx, dy = points[:, 0] - centre[0], points[:, 1] - centre[1]
    # Dernier critere en premier pour lexsort : |dx|, puis |dy|, puis dx et dy pour que
    # les noeuds de meme |dx| et |dy| viennent par paires symetriques (y, -y).
    garde = np.lexsort((dy, dx, np.round(np.abs(dy), 12), np.round(np.abs(dx), 12)))
    points = points[garde[: p.n_agents]]
    marge = p.rayon_max + p.bruit
    bas, haut = points.min(axis=0), points.max(axis=0)
    if np.any(bas < marge) or np.any(haut > np.array([p.longueur, p.largeur]) - marge):
        raise ValueError("la zone d'attente doit tenir dans la salle")
    return points


def tirages_initiaux(p: ParametresGoulot) -> tuple[np.ndarray, np.ndarray, np.random.Generator]:
    """Positions (N, 2) et rayons (N,) initiaux, et le generateur qui produira le bruit.

    Un seul generateur, initialise par la graine, sert a tout dans l'ordre : positions,
    rayons, puis bruit de direction pas apres pas. Aucun alea n'echappe a la graine.
    """
    rng = generateur(p.graine)
    x = _reseau_attente(p)
    x = x + rng.uniform(-p.bruit, p.bruit, size=x.shape)
    r = p.rayon * (1 + rng.uniform(-p.dispersion_rayon, p.dispersion_rayon, size=p.n_agents))
    return x, r, rng


@dataclass(frozen=True)
class ResultatGoulot:
    t: np.ndarray
    x: np.ndarray
    rayons: np.ndarray
    passages: np.ndarray  # (N,) instant de passage de la ligne de mesure, NaN sinon
    debit_specifique: float  # pers/(m.s), convention de Seyfried : premier au dernier passage
    debit_central: float  # pers/(m.s), fenetre centrale de 80 %, diagnostic seulement
    projection: ProjectionExclusion
    parametres: ParametresGoulot

    def violation_paroi_max(self) -> float:
        g = self.parametres.geometrie
        return max(g.violation(x, self.rayons, t) for x, t in zip(self.x, self.t, strict=True))

    @property
    def statut(self) -> str:
        """Regime de la simulation, pour ne jamais melanger des debits de nature differente.

        - "non_convergence" : la projection a manque sa tolerance au moins une fois ; la
          trajectoire n'est pas exploitable, quel que soit son debit ;
        - "bouchage" : tous les agents n'ont pas passe la ligne en `duree` ;
        - "insuffisant" : tous ont passe, mais trop peu de passages pour un debit
          (moins de deux, ou tous au meme instant) ;
        - "ecoulement" : debit exploitable.
        """
        if self.projection.non_convergences:
            return "non_convergence"
        if not np.all(np.isfinite(self.passages)):
            return "bouchage"
        if not np.isfinite(self.debit_specifique):
            return "insuffisant"
        return "ecoulement"


STATUTS = ("ecoulement", "bouchage", "insuffisant", "non_convergence")


def champ_goulot(p: ParametresGoulot) -> ChampEikonal:
    """Champ de guidage du banc : temps de parcours jusqu'au bout du goulot.

    Les noeuds admissibles le sont pour le PLUS PETIT rayon tire : un petit agent
    plaque contre un mur ne doit pas tomber dans une cellule sans noeud admissible,
    ou il recevrait une direction nulle et s'arreterait sans qu'il y ait d'arche.
    Le champ ne depend que de la geometrie, des rayons et de la vitesse : une
    campagne le calcule une fois par largeur, pour toutes ses graines.
    """
    g = p.geometrie
    sortie_x = g.longueur + g.longueur_goulot
    grille = GrilleReguliere.couvrant(0.0, sortie_x, 0.0, g.largeur, p.pas_guidage)
    noeuds = grille.noeuds().reshape(-1, 2)
    libre = g.admissible(noeuds, p.rayon_min)
    vitesse = np.where(libre, p.facteur_vitesse * p.sec.vitesse, 0.0)
    return ChampEikonal.depuis_tableaux(
        grille,
        vitesse.reshape(grille.forme),
        (libre & (noeuds[:, 0] >= sortie_x - 1e-9)).reshape(grille.forme),
    )


def simuler_goulot(p: ParametresGoulot, champ: ChampEikonal | None = None) -> ResultatGoulot:
    """Simule le banc jusqu'a ce que tous aient quitte le goulot ou jusqu'a `duree`.

    `champ` : guidage deja calcule par `champ_goulot` pour ces parametres, ou None.
    """
    g = p.geometrie
    sortie_x = g.longueur + g.longueur_goulot
    champ = champ_goulot(p) if champ is None else champ

    x, r, rng = tirages_initiaux(p)
    # Angle de fluctuation de chaque agent : processus d'Ornstein-Uhlenbeck d'ecart-type
    # stationnaire `bruit_direction` et de temps de correlation `correlation_bruit`, donc
    # independant du pas de temps (Helbing et al. 2000 : fluctuations individuelles).
    angle = rng.normal(0.0, p.bruit_direction, size=p.n_agents) if p.bruit_direction else None
    memoire = np.exp(-p.dt / p.correlation_bruit)
    actif = np.ones(p.n_agents, dtype=bool)

    def direction(etat: State) -> np.ndarray:
        e = champ(etat)
        # Au bout du goulot, le champ s'annule : on continue tout droit vers la sortie.
        bout = np.all(e == 0.0, axis=1) & (etat.x[:, 0] >= g.longueur)
        e[bout] = [1.0, 0.0]
        if angle is not None:
            a = angle[actif]
            c, s = np.cos(a), np.sin(a)
            e = np.column_stack((c * e[:, 0] - s * e[:, 1], s * e[:, 0] + c * e[:, 1]))
        return e

    def partout(points: np.ndarray) -> np.ndarray:
        return np.full(points.shape[0], Milieu.SEC, dtype=np.int64)

    a = np.arange(p.n_agents)  # agents actifs du pas en cours, relus par la navigation
    navigation = p.navigation
    if navigation is not None:
        facteurs = facteurs_individuels(p.n_agents, navigation, p.graine)
        scene = ScenePlage(
            boite=(0.0, sortie_x + navigation.horizon + 1.0, 0.0, g.largeur),
            rectangles=g.murs_goulot,
        )

        def facteur_individuel(etat: State) -> np.ndarray:
            return facteurs[a]

        def vitesse_navigation(etat: State, e, nominale, tau, u) -> np.ndarray:
            return vitesses_souhaitees(
                etat.x, etat.v, etat.r, nominale, e, tau, scene, navigation, champ.temps(etat.x)
            )

    libre_pas = pas_libre_milieux(
        direction,
        partout,
        avec_frottement_marche({Milieu.SEC: p.sec}, p.frottement_marche),
        facteur_vitesse=p.facteur_vitesse,
        temps_espacement=p.temps_espacement,
        avancement=champ.temps,
        facteur_individuel=facteur_individuel if navigation is not None else None,
        vitesse_souhaitee=vitesse_navigation if navigation is not None else None,
    )
    # Mode permissif : une non-convergence ne doit pas faire perdre toute une campagne.
    # Elle est comptee, et la simulation classee "non_convergence", inexploitable.
    projection = ProjectionExclusion(g.projeter, tolerance=p.tolerance, strict=False)

    v = np.zeros_like(x)
    historique_t, historique_x = [0.0], [x.copy()]
    for pas in range(1, int(np.ceil(p.duree / p.dt)) + 1):
        if angle is not None:
            angle = memoire * angle + p.bruit_direction * np.sqrt(1 - memoire**2) * rng.normal(
                size=p.n_agents
            )
        a = np.flatnonzero(actif)
        nouveau = pas_semi_implicite(
            State(x=x[a], v=v[a], r=r[a], t=(pas - 1) * p.dt), p.dt, libre_pas, projection
        )
        x[a], v[a] = nouveau.x, nouveau.v
        # Sortie absorbante au bout du goulot : on ne gene plus personne.
        sortis = actif & (x[:, 0] >= sortie_x)
        actif[sortis] = False
        v[sortis] = 0.0
        historique_t.append(pas * p.dt)
        historique_x.append(x.copy())
        if not actif.any():
            break

    t, trajectoire = np.array(historique_t), np.stack(historique_x)
    ligne = franchissements(t, trajectoire, *g.entree(p.position_mesure))
    passages = np.full(p.n_agents, np.nan)
    for agent, instant, sens in zip(ligne.agent, ligne.instant, ligne.sens, strict=True):
        if sens > 0 and np.isnan(passages[agent]):
            passages[agent] = instant
    return ResultatGoulot(
        t,
        trajectoire,
        r,
        passages,
        debit_seyfried(passages, g.largeur_goulot),
        debit_central(passages, g.largeur_goulot),
        projection,
        p,
    )


def debit_seyfried(passages: np.ndarray, largeur: float) -> float:
    """Debit specifique J_s = DeltaN / (Delta t b), en pers/(m.s), comme Seyfried et al.

    Meme estimateur que le tableau 2 de la publication (section 3.1 et legende) :
    Delta t separe le passage du PREMIER et du DERNIER agent a la ligne de mesure, et
    DeltaN est le nombre de personnes (les colonnes du tableau sont « DeltaN = 20, 40,
    60 »). Cet intervalle ne contient que DeltaN - 1 ecarts : compter DeltaN - 1 donnerait
    un debit plus faible d'un facteur (N - 1) / N, soit 1,7 % pour N = 60. On suit la
    publication, puisque c'est a elle qu'on se compare. NaN si moins de deux passages.
    """
    instants = passages[np.isfinite(passages)]
    if instants.size < 2 or np.ptp(instants) <= 0.0:
        return float("nan")
    return float(instants.size / np.ptp(instants) / largeur)


def debit_central(passages: np.ndarray, largeur: float, fraction: float = 0.8) -> float:
    """Debit specifique (pers/(m.s)) sur la fenetre centrale des passages : un DIAGNOSTIC.

    Les premiers et derniers passages, avant que la file ne se forme et quand elle se
    vide, ne sont pas stationnaires. On garde les passages entre les quantiles
    (1 - fraction)/2 et (1 + fraction)/2. Ce n'est PAS l'estimateur de Seyfried et al. :
    la comparaison E0 utilise `debit_seyfried`. Les deux different des que la cadence
    des passages n'est pas uniforme.
    """
    instants = np.sort(passages[np.isfinite(passages)])
    if instants.size < 3:
        return float("nan")
    k0 = int(np.floor((1 - fraction) / 2 * (instants.size - 1)))
    k1 = int(np.ceil((1 + fraction) / 2 * (instants.size - 1)))
    if instants[k1] <= instants[k0]:
        return float("nan")
    return float((k1 - k0) / (instants[k1] - instants[k0]) / largeur)


# Seyfried et al. (2009), tableau 2 : debit specifique J_s, en pers/(m.s), selon N puis b (m).
# Le debit depend de N : une reference n'est comparable qu'au meme nombre de personnes.
SEYFRIED_2009 = {
    60: {0.8: 1.61, 0.9: 1.86, 1.0: 1.90, 1.1: 1.93, 1.2: 1.97},
    40: {0.8: 1.77, 0.9: 1.91, 1.0: 2.08, 1.1: 1.93, 1.2: 1.81},
    20: {0.8: 1.86, 0.9: 2.06, 1.0: 2.19, 1.1: 1.78, 1.2: 2.31},
}
SEYFRIED_2009_N60 = SEYFRIED_2009[60]


def reference_seyfried(n_agents: int, largeur: float) -> float | None:
    """J_s mesure par Seyfried et al. pour ce N et cette largeur, ou None s'il n'existe pas."""
    return SEYFRIED_2009.get(n_agents, {}).get(round(float(largeur), 2))


@dataclass(frozen=True)
class Mesure:
    """Une simulation de la campagne : graine, regime et debits (NaN si inexploitable).

    `debit` suit la convention de Seyfried (premier au dernier passage) et sert a la
    comparaison ; `debit_central` (80 % centraux) n'est qu'un diagnostic.
    """

    graine: int
    statut: str
    debit: float
    debit_central: float


def parametres_goulot(config: dict, **changements) -> ParametresGoulot:
    """Parametres du banc depuis une configuration `goulot` lue par `lire_configuration`."""
    if config["scenario"] != "goulot":
        raise ValueError("l'etalonnage attend une configuration du scenario goulot")
    try:
        return ParametresGoulot(**(config["parametres"] | changements), graine=config["graine"])
    except TypeError as erreur:
        raise ValueError(f"parametres du goulot manquants ou inconnus : {erreur}") from erreur


def etalonner(config: dict, largeurs, graines) -> dict[float, list[Mesure]]:
    """Mesures par largeur de goulot, une par graine, avec leur regime (voir `statut`).

    Seul un "ecoulement" donne un debit : moyenner le debit partiel d'une foule bouchee,
    ou celui d'une trajectoire non convergee, melangerait des regimes differents. Une
    non-convergence n'interrompt pas la campagne : elle est classee a part. Les largeurs
    et les graines en double sont refusees, car elles compteraient deux fois la meme
    simulation dans la moyenne et l'ecart-type.
    """
    largeurs = [float(b) for b in largeurs]
    graines = list(graines)
    if len(set(largeurs)) != len(largeurs) or len(set(graines)) != len(graines):
        raise ValueError("largeurs et graines doivent etre distinctes")
    resultats = {}
    for b in largeurs:
        champ = champ_goulot(parametres_goulot(config, largeur_goulot=b))
        mesures = []
        for graine in graines:
            p = parametres_goulot(config | {"graine": graine}, largeur_goulot=b)
            r = simuler_goulot(p, champ)
            exploitable = r.statut == "ecoulement"
            mesures.append(
                Mesure(
                    graine,
                    r.statut,
                    r.debit_specifique if exploitable else float("nan"),
                    r.debit_central if exploitable else float("nan"),
                )
            )
        resultats[b] = mesures
    return resultats
