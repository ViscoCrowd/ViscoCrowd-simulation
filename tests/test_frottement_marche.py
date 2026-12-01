"""Frottement consomme par la marche (#201) : adherence disponible pour manoeuvrer."""

from pathlib import Path

import numpy as np
import pytest

from utilitaires import parametres_reduits
from viscocrowd.io.configuration import lire_configuration
from viscocrowd.model.milieu import (
    PESANTEUR,
    Milieu,
    ParametresMilieu,
    avec_frottement_marche,
    pas_libre_milieux,
)
from viscocrowd.scenarios import balayage_piscine as balayage
from viscocrowd.scenarios.goulot import parametres_goulot, simuler_goulot
from viscocrowd.scenarios.piscine import ParametresPiscine, simuler_piscine

GOULOT = lire_configuration(Path(__file__).parents[1] / "experiments/goulot.yaml")
MILIEUX = {
    Milieu.EAU: ParametresMilieu(relaxation=0.5, acceleration_max=1.67, vitesse=0.69),
    Milieu.MOUILLE: ParametresMilieu(relaxation=0.5, acceleration_max=3.3, vitesse=1.34),
    Milieu.SEC: ParametresMilieu(relaxation=0.5, acceleration_max=5.9, vitesse=1.34),
}


class TestAvecFrottementMarche:
    def test_none_ne_change_rien(self):
        assert avec_frottement_marche(MILIEUX, None) == MILIEUX

    def test_retire_le_frottement_sur_les_sols_de_marche_seulement(self):
        effectifs = avec_frottement_marche(MILIEUX, 0.2)
        assert effectifs[Milieu.MOUILLE].acceleration_max == pytest.approx(3.3 - 0.2 * 9.81)
        assert effectifs[Milieu.SEC].acceleration_max == pytest.approx(5.9 - 0.2 * 9.81)
        assert effectifs[Milieu.EAU] == MILIEUX[Milieu.EAU]  # on ne marche pas dans l'eau
        # Le reste du milieu est inchange, et l'original n'est pas modifie.
        assert effectifs[Milieu.MOUILLE].vitesse == 1.34
        assert MILIEUX[Milieu.MOUILLE].acceleration_max == 3.3

    def test_carrelage_mouille_ordinaire_entre_les_adherences_de_137(self):
        """0,34 g moins 0,20 : 1,34 m/s^2, entre les 1 et 2 m/s^2 de #137 et #172."""
        reste = avec_frottement_marche(MILIEUX, 0.2)[Milieu.MOUILLE].acceleration_max
        assert 1.0 < reste < 2.0
        assert PESANTEUR == 9.81

    @pytest.mark.parametrize("frottement", [-0.01, 0.34, float("nan"), float("inf")])
    def test_refuse_un_frottement_impossible(self, frottement):
        with pytest.raises(ValueError, match="frottement_marche"):
            avec_frottement_marche(MILIEUX, frottement)

    def test_le_plafond_reduit_borne_l_acceleration(self):
        """Depart arrete vers 2 m/s : 4 m/s^2 voulus, ramenes a 3,3 - 1,962 m/s^2."""
        from viscocrowd.core.state import State

        etat = State(x=np.zeros((1, 2)), v=np.zeros((1, 2)), r=np.array([0.2]))
        libre = pas_libre_milieux(
            lambda e: np.array([[1.0, 0.0]]),
            lambda x: np.full(len(x), Milieu.MOUILLE),
            avec_frottement_marche(MILIEUX, 0.2),
            facteur_vitesse=1.5,
        )
        v = libre(etat, 0.01)
        assert v[0, 0] / 0.01 == pytest.approx(3.3 - 0.2 * 9.81)


class TestPiscine:
    def test_frottement_nul_identique_au_bit_pres(self):
        a = simuler_piscine(parametres_reduits(frottement_marche=None))
        b = simuler_piscine(parametres_reduits(frottement_marche=0.0))
        np.testing.assert_array_equal(a.x, b.x)
        np.testing.assert_array_equal(a.etats, b.etats)

    def test_le_frottement_change_la_marche(self):
        a = simuler_piscine(parametres_reduits(frottement_marche=None))
        b = simuler_piscine(parametres_reduits(frottement_marche=0.2))
        assert not np.array_equal(a.x, b.x)

    def test_serialise_et_relu(self):
        p = parametres_reduits(frottement_marche=0.2)
        d = p.en_dictionnaire()
        assert d["frottement_marche"] == 0.2
        assert ParametresPiscine(**d).frottement_marche == 0.2

    @pytest.mark.parametrize("frottement", [-0.1, 0.4, True, "0.2"])
    def test_refuse_un_frottement_invalide(self, frottement):
        with pytest.raises(ValueError, match="frottement_marche"):
            parametres_reduits(frottement_marche=frottement)

    def test_reference_avec_frottement_de_marche(self):
        """`piscine.yaml` retire 0,20 de l'adherence des sols de marche (#201)."""
        assert parametres_reduits().frottement_marche == 0.2

    def test_balayable(self):
        base = parametres_reduits(frottement_marche=None).en_dictionnaire()
        nouveau = balayage._appliquer(base, "frottement_marche", 0.25)
        assert nouveau["frottement_marche"] == 0.25
        assert "frottement_marche" not in base or base["frottement_marche"] != 0.25


class TestGoulot:
    def test_frottement_nul_identique_au_bit_pres(self):
        reduit = {"n_agents": 10, "duree": 3.0, "temps_espacement": 0.35}
        a = simuler_goulot(parametres_goulot(GOULOT, **reduit, frottement_marche=None))
        b = simuler_goulot(parametres_goulot(GOULOT, **reduit, frottement_marche=0.0))
        np.testing.assert_array_equal(a.x, b.x)

    def test_refuse_un_frottement_qui_ne_laisse_rien(self):
        with pytest.raises(ValueError, match="frottement_marche"):
            parametres_goulot(GOULOT, frottement_marche=0.7)
