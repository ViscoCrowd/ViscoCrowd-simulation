"""Diagnostic des accelerations ecretees par l'adherence du sol (relance, freinage, virage).

Dans le modele (`model.milieu`), l'agent i sur la plage cherche l'acceleration

    a_voulue = (U_i - v_i) / tau_i.

Quand `|a_voulue| > a_max`, l'adherence disponible du sol sature et le mouvement perd
l'acceleration `|a_voulue| - a_max` (en m/s^2). Le rapport (§ 6.3, § 6.4 et § 7.3) posait
la question ouverte de savoir si l'effet inertiel devant la porte vient du FREINAGE
(ralentir derriere son meneur), de la RELANCE (repartir de l'arret ou d'un ralentissement
dans la file) ou du VIRAGE (contourner le coin du bassin ou converger vers l'ouverture).

Ce module reconstruit `a_voulue` a chaque pas archive sur la plage et classe chaque
saturation `|a_voulue| > a_max` selon la projection sur la direction souhaitee unitaire d_i
(celle de U_i si `|U_i| > 0`, sinon la direction eikonale vers la sortie) :

  - `relance`  : composante longitudinale `a_par = a_voulue . d_i > 0` et `|a_par| >= |a_perp|` ;
  - `freinage` : composante longitudinale `a_par < 0` et `|a_par| >= |a_perp|` ;
  - `virage`   : composante transversale `|a_perp| > |a_par|`.

Pour chaque regime, on cumule :
  - `duree_ecretee` (en pers·s) : temps passe par la foule en saturation d'adherence ;
  - `impulsion_perdue` (en m/s, soit pers·m/s) : integrale de `(|a_voulue| - a_max) dt` ;
  - `cartes` : repartition spatiale 2D `(nx, ny)` de la duree ecretee par case de cote `pas`.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from viscocrowd.core.state import State
from viscocrowd.core.verifications import exiger_scalaire_fini
from viscocrowd.model.carte import CartePiscine
from viscocrowd.model.espacement import facteur_espacement
from viscocrowd.model.guidage_piscine import GuidagePiscine
from viscocrowd.model.milieu import Milieu, avec_frottement_marche
from viscocrowd.model.navigation import ScenePlage, facteurs_individuels, vitesses_souhaitees
from viscocrowd.observables.densite import Rectangle
from viscocrowd.scenarios.piscine import PLAGE, ParametresPiscine

REGIMES_ECRETAGE = ("relance", "freinage", "virage")


@dataclass(frozen=True)
class BilanEcretage:
    """Bilan temporel et spatial des accelerations ecretees sur la plage.

    Attributes:
        duree_plage: temps total agent sur la plage dans la zone retenue, en pers·s.
        duree_ecretee: temps agent en saturation `|a_voulue| > a_max` par regime, en pers·s.
        impulsion_perdue: integrale de `(|a_voulue| - a_max)_+ dt` par regime, en pers·m/s.
        cartes: grilles `(nx, ny)` de la duree ecretee par regime, en pers·s par case.
        pas: cote d'une case des cartes, en m.
    """

    duree_plage: float
    duree_ecretee: dict[str, float]
    impulsion_perdue: dict[str, float]
    cartes: dict[str, np.ndarray]
    pas: float

    @property
    def duree_ecretee_totale(self) -> float:
        return float(sum(self.duree_ecretee.values()))

    @property
    def impulsion_perdue_totale(self) -> float:
        return float(sum(self.impulsion_perdue.values()))

    @property
    def fraction_ecretee(self) -> float:
        if self.duree_plage <= 0.0:
            return 0.0
        return self.duree_ecretee_totale / self.duree_plage


def classer_ecretage(
    v: np.ndarray,
    u: np.ndarray,
    direction_guidage: np.ndarray,
    tau: np.ndarray,
    a_max: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Classe l'ecretage d'agents de vitesses `v` (M, 2) et vitesses desirees `u` (M, 2).

    Returns:
        `(ecrete, regime, exces)` de formes `(M,)`:
          - `ecrete` : booleens, vrai si `|a_voulue| > a_max` ;
          - `regime` : entiers `0` (relance), `1` (freinage), `2` (virage), `-1` si non ecrete ;
          - `exces`  : `max(0, |a_voulue| - a_max)` en m/s^2.
    """
    a_voulue = (u - v) / tau[:, None]
    norme_a = np.hypot(a_voulue[:, 0], a_voulue[:, 1])
    ecrete = norme_a > a_max + 1e-12
    exces = np.maximum(0.0, norme_a - a_max)

    norme_u = np.hypot(u[:, 0], u[:, 1])
    axe = np.where(
        (norme_u > 1e-12)[:, None], u / np.maximum(norme_u, 1e-12)[:, None], direction_guidage
    )
    norme_axe = np.hypot(axe[:, 0], axe[:, 1])
    axe = np.where((norme_axe > 1e-12)[:, None], axe / np.maximum(norme_axe, 1e-12)[:, None], 0.0)

    a_par = np.sum(a_voulue * axe, axis=1)
    a_perp_vec = a_voulue - a_par[:, None] * axe
    a_perp = np.hypot(a_perp_vec[:, 0], a_perp_vec[:, 1])

    regime = np.full(v.shape[0], -1, dtype=np.int64)
    est_virage = ecrete & (a_perp > np.abs(a_par))
    est_relance = ecrete & ~est_virage & (a_par >= 0.0)
    est_freinage = ecrete & ~est_virage & (a_par < 0.0)
    regime[est_relance] = 0
    regime[est_freinage] = 1
    regime[est_virage] = 2
    return ecrete, regime, exces


def _extraire_piscine(
    source,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, ParametresPiscine]:
    if hasattr(source, "parametres") and isinstance(source.parametres, ParametresPiscine):
        return source.t, source.x, source.v, source.etats, source.parametres
    if getattr(source, "etats", None) is None:
        raise ValueError(
            "l'analyse d'ecretage attend une simulation ou archive du scenario piscine"
        )
    if getattr(source, "pas_archivage", 1) != 1:
        raise ValueError("l'analyse d'ecretage exige une archive complete (tous les pas physiques)")
    config = source.metadonnees.get("configuration", {})
    if config.get("scenario") != "piscine":
        raise ValueError("l'archive doit provenir du scenario piscine")
    p = ParametresPiscine(**config["parametres"], graine=config["graine"])
    return source.t, source.x, source.v, source.etats, p


def _refuser_options_non_reconstruites(p: ParametresPiscine) -> None:
    """Refuse les options qui changent U_i sans que la trajectoire garde de quoi le refaire.

    Un agent au sol n'a plus de vitesse desiree et ses voisins le contournent ; le bruit
    s'ajoute a U_i a chaque pas. Ni l'etat au sol ni le bruit ne sont archives : le bilan
    compterait par exemple comme relance l'immobilite d'un agent tombe.
    """
    options = []
    if p.chutes is not None:
        options.append("chutes")
    if p.bruit_marche is not None and p.bruit_marche.amplitude > 0.0:
        options.append("bruit_marche")
    if options:
        raise ValueError(
            "l'analyse d'ecretage ne reconstruit pas la vitesse desiree avec "
            f"{' et '.join(options)} : relancer la simulation sans cette option"
        )


def analyser_ecretage(
    source,
    *,
    zone: Rectangle | None = None,
    pas: float = 0.25,
) -> BilanEcretage:
    """Mesure les accelerations ecretees sur la plage pour `ResultatPiscine` ou `Trajectoire`.

    Refuse les chutes et le bruit de marche (`_refuser_options_non_reconstruites`). Le temps
    de reaction ne pose pas ce probleme : personne n'est sur la plage avant d'avoir reagi.
    """
    exiger_scalaire_fini("pas", pas, strictement_positif=True)
    t, x, v, etats, p = _extraire_piscine(source)
    _refuser_options_non_reconstruites(p)
    piscine = p.piscine
    emprise_x = piscine.longueur_emprise + piscine.profondeur_porte
    emprise_y = piscine.largeur_emprise
    nx, ny = int(np.ceil(emprise_x / pas)), int(np.ceil(emprise_y / pas))

    cartes = {nom: np.zeros((nx, ny), dtype=float) for nom in REGIMES_ECRETAGE}
    duree_ecretee = {nom: 0.0 for nom in REGIMES_ECRETAGE}
    impulsion_perdue = {nom: 0.0 for nom in REGIMES_ECRETAGE}
    duree_plage = 0.0

    if len(t) < 2:
        return BilanEcretage(duree_plage, duree_ecretee, impulsion_perdue, cartes, float(pas))

    guidage = GuidagePiscine(
        piscine,
        p.parametres_milieux,
        p.rayon,
        p.pas_guidage,
        p.durees,
        p.facteur_vitesse,
    )
    carte_statique = CartePiscine(piscine)
    milieux = avec_frottement_marche(p.parametres_milieux, p.frottement_marche)
    taille = max(Milieu) + 1
    tau_sol = np.full(taille, np.nan)
    amax_sol = np.full(taille, np.nan)
    vitesse_sol = np.full(taille, np.nan)
    for m, pm in milieux.items():
        tau_sol[int(m)] = pm.relaxation
        amax_sol[int(m)] = pm.acceleration_max
        vitesse_sol[int(m)] = pm.vitesse

    navigation = p.navigation
    if navigation is not None:
        facteurs_nav = facteurs_individuels(p.n_agents, navigation, p.graine)
        scene = ScenePlage(
            boite=(0.0, emprise_x + navigation.horizon, 0.0, emprise_y),
            rectangles=(piscine.bassin, *piscine.montants, *piscine.obstacles),
        )

    eau_sol = getattr(source, "eau_sol", None)
    t_eau = getattr(source, "t_eau", None)
    pas_eau = p.egouttage["pas"] if (p.egouttage is not None and eau_sol is not None) else None
    seuil_eau = p.egouttage["seuil"] if (p.egouttage is not None and eau_sol is not None) else None

    rayons = np.full(p.n_agents, p.rayon)
    ecarts_t = np.diff(np.asarray(t, dtype=float))

    for k, dt_k in enumerate(ecarts_t):
        plage = np.flatnonzero(etats[k] == PLAGE)
        if plage.size == 0:
            continue
        xk = x[k, plage]
        vk = v[k, plage]
        rk = rayons[plage]

        m = carte_statique(xk)
        if pas_eau is not None and t_eau is not None:
            idx_eau = int(np.searchsorted(t_eau, t[k], side="right") - 1)
            idx_eau = max(0, min(idx_eau, eau_sol.shape[0] - 1))
            grille_eau = eau_sol[idx_eau]
            ie = np.clip(np.floor(xk[:, 0] / pas_eau).astype(np.int64), 0, grille_eau.shape[0] - 1)
            je = np.clip(np.floor(xk[:, 1] / pas_eau).astype(np.int64), 0, grille_eau.shape[1] - 1)
            mouille_dyn = (m == int(Milieu.SEC)) & (grille_eau[ie, je] >= seuil_eau)
            m = np.where(mouille_dyn, int(Milieu.MOUILLE), m)

        etat_k = State(x=xk, v=vk, r=rk, t=float(t[k]))
        e = guidage(etat_k)
        v_nom = p.facteur_vitesse * vitesse_sol[m]
        if navigation is not None:
            v_nom = v_nom * facteurs_nav[plage]

        v_des = v_nom
        if p.temps_espacement is not None:
            avance = guidage.temps(xk)
            v_des = v_des * facteur_espacement(xk, rk, e, avance, v_des, p.temps_espacement)
        u = v_des[:, None] * e
        if navigation is not None:
            u = vitesses_souhaitees(
                xk, vk, rk, v_nom, e, tau_sol[m], scene, navigation, guidage.temps(xk)
            )

        if zone is not None:
            dans_zone = (
                (xk[:, 0] >= zone.x_min)
                & (xk[:, 0] <= zone.x_max)
                & (xk[:, 1] >= zone.y_min)
                & (xk[:, 1] <= zone.y_max)
            )
        else:
            dans_zone = np.ones(plage.size, dtype=bool)

        if not np.any(dans_zone):
            continue

        ecrete, regime, exces = classer_ecretage(
            vk[dans_zone], u[dans_zone], e[dans_zone], tau_sol[m[dans_zone]], amax_sol[m[dans_zone]]
        )
        xz = xk[dans_zone]
        duree_plage += float(xz.shape[0]) * float(dt_k)

        for code, nom in enumerate(REGIMES_ECRETAGE):
            sel = ecrete & (regime == code)
            if not np.any(sel):
                continue
            n_sel = int(np.sum(sel))
            duree_ecretee[nom] += n_sel * float(dt_k)
            impulsion_perdue[nom] += float(np.sum(exces[sel])) * float(dt_k)
            xs = xz[sel]
            ic = np.clip(np.floor(xs[:, 0] / pas).astype(np.int64), 0, nx - 1)
            jc = np.clip(np.floor(xs[:, 1] / pas).astype(np.int64), 0, ny - 1)
            np.add.at(cartes[nom], (ic, jc), float(dt_k))

    return BilanEcretage(duree_plage, duree_ecretee, impulsion_perdue, cartes, float(pas))
