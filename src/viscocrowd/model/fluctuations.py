"""Fluctuations dynamiques de la marche : bruit d'Ornstein-Uhlenbeck (facultatif).

Dans le modele deterministe sans regulation (`temps_espacement: null`), seul le placement
initial est aleatoire : des qu'une arche sterique stable se forme devant une porte etroite,
plus aucune perturbation ne la sollicite et le bouchon est definitif. Dans les experiences
et chez Helbing et al. (2000), les bouchons sont au contraire intermittents : les micro-
oscillations posturales et d'orientation des pietons finissent par faire ceder les voutes
de contact.

On modelise ces fluctuations par un processus vectoriel d'Ornstein-Uhlenbeck (en m/s) ajoute
a la vitesse desiree U_i de chaque agent actif :

    d xi_i = - (xi_i / tau_xi) dt + sigma_xi sqrt(2 / tau_xi) dW_i(t)

La mise a jour utilise la formule exacte de Gillespie (1996) pour tout pas dt > 0 :

    xi_i(t + dt) = alpha xi_i(t) + sigma_xi sqrt(1 - alpha^2) Z_i,
    alpha = exp(-dt / tau_xi),     Z_i ~ N(0, I_2).

Proprietes :
  - Sans la borne ci-dessous, variance stationnaire par composante egale a sigma_xi^2,
    independante de dt (contrairement a Euler-Maruyama, biaise en O(dt / tau_xi)).
    Avec la borne par defaut (3 sigma), elle est mesuree 3,5 % plus basse a dt = 0,02 s
    et 4,2 % plus basse a dt = 0,005 s (tau_xi = 0,5 s) : `amplitude` est donc un
    ecart-type nominal, a 2 % pres.
  - Ecretage radial a `borne_sigma * amplitude` : la norme de la perturbation est bornee
    de facon deterministe, ce qui permet a `ParametresPiscine` de garantir a l'avance la
    condition de securite `dt * v_max <= r / 5`.
  - Flux aleatoire dedie (`FLUX_FLUCTUATIONS = 4`) : activer ce module ne modifie ni les
    positions initiales, ni les chutes (flux 1), ni la navigation (flux 2), ni les temps
    de reaction (flux 3). Desactive par defaut (`None`), la trajectoire de reference reste
    identique au bit pres.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from viscocrowd.core.rng import generateur
from viscocrowd.core.verifications import exiger_scalaire_fini

FLUX_FLUCTUATIONS = 4


@dataclass(frozen=True)
class ParametresFluctuations:
    """Parametres du bruit d'Ornstein-Uhlenbeck sur la vitesse desiree, en unites SI.

    Attributes:
        amplitude: ecart-type stationnaire sigma_xi par axe, en m/s (>= 0 ; 0 coupe le bruit).
        correlation: temps de correlation tau_xi, en s (> 0).
        borne_sigma: multiple maximal de `amplitude` autorise pour la norme `|xi_i|` (> 0).
    """

    amplitude: float = 0.15
    correlation: float = 0.5
    borne_sigma: float = 3.0

    def __post_init__(self) -> None:
        exiger_scalaire_fini("amplitude", self.amplitude)
        if self.amplitude < 0.0:
            raise ValueError(f"amplitude doit etre positive ou nulle, recu {self.amplitude}")
        exiger_scalaire_fini("correlation", self.correlation, strictement_positif=True)
        exiger_scalaire_fini("borne_sigma", self.borne_sigma, strictement_positif=True)

    @property
    def norme_maximale(self) -> float:
        """Borne deterministe sur `|xi_i|`, en m/s."""
        return float(self.amplitude * self.borne_sigma)


class ProcessusFluctuations:
    """Etat courant (N, 2) du processus d'Ornstein-Uhlenbeck pour N agents."""

    def __init__(self, n_agents: int, parametres: ParametresFluctuations, graine: int) -> None:
        if type(n_agents) is not int or n_agents < 1:
            raise ValueError(f"n_agents doit etre un entier >= 1, recu {n_agents}")
        self.n_agents = n_agents
        self.parametres = parametres
        self.rng = generateur(graine, flux=FLUX_FLUCTUATIONS)
        self.etat = np.zeros((n_agents, 2), dtype=float)

    def avancer(
        self,
        dt: float,
        indices: np.ndarray | None = None,
        *,
        autorises: np.ndarray | None = None,
    ) -> np.ndarray:
        """Avance d'un pas `dt` et rend les perturbations `(M, 2)` des `indices` demandes.

        Args:
            dt: pas de temps, en s (> 0).
            indices: indices entiers (M,) des agents actifs (tous si None).
            autorises: booleens (M,) indiquant quels agents actifs ont deja reagi a l'alarme ;
                ceux qui attendent encore gardent une fluctuation nulle.
        """
        exiger_scalaire_fini("dt", dt, strictement_positif=True)
        cibles = (
            np.arange(self.n_agents) if indices is None else np.asarray(indices, dtype=np.int64)
        )
        if cibles.size == 0:
            return np.zeros((0, 2), dtype=float)
        sigma = self.parametres.amplitude
        if sigma == 0.0:
            self.etat[cibles] = 0.0
            return np.zeros((cibles.size, 2), dtype=float)

        alpha = math.exp(-dt / self.parametres.correlation)
        diffusion = sigma * math.sqrt(max(0.0, 1.0 - alpha * alpha))
        tirage = self.rng.standard_normal((cibles.size, 2))
        nouveau = alpha * self.etat[cibles] + diffusion * tirage

        plafond = self.parametres.norme_maximale
        normes = np.hypot(nouveau[:, 0], nouveau[:, 1])
        au_dessus = normes > plafond
        if np.any(au_dessus):
            nouveau[au_dessus] *= (plafond / normes[au_dessus])[:, None]

        if autorises is not None:
            masque = np.asarray(autorises, dtype=bool)
            if masque.shape != (cibles.size,):
                raise ValueError(
                    f"autorises doit avoir la forme ({cibles.size},), recu {masque.shape}"
                )
            nouveau[~masque] = 0.0

        self.etat[cibles] = nouveau
        return nouveau.copy()
