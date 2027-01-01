"""Fluctuations dynamiques d'Ornstein-Uhlenbeck : invariance a dt, flux RNG et non-regression."""

from __future__ import annotations

import numpy as np
import pytest

from utilitaires import parametres_reduits
from viscocrowd.model.fluctuations import (
    FLUX_FLUCTUATIONS,
    ParametresFluctuations,
    ProcessusFluctuations,
)
from viscocrowd.scenarios.balayage_piscine import appliquer_fixes
from viscocrowd.scenarios.piscine import positions_initiales, simuler_piscine


class TestParametresEtProcessus:
    @pytest.mark.parametrize(
        "champs",
        [
            {"amplitude": -0.1},
            {"amplitude": float("nan")},
            {"correlation": 0.0},
            {"correlation": -1.0},
            {"borne_sigma": 0.0},
            {"borne_sigma": float("inf")},
        ],
    )
    def test_parametres_invalides_refuses(self, champs):
        with pytest.raises(ValueError):
            ParametresFluctuations(**champs)

    def test_amplitude_nulle_rend_toujours_zero(self):
        proc = ProcessusFluctuations(5, ParametresFluctuations(amplitude=0.0), graine=42)
        for _ in range(10):
            bruit = proc.avancer(0.01)
            assert bruit.shape == (5, 2)
            np.testing.assert_array_equal(bruit, 0.0)

    def test_ecretage_radial_respecte_la_borne_deterministe(self):
        params = ParametresFluctuations(amplitude=0.2, correlation=0.1, borne_sigma=1.5)
        proc = ProcessusFluctuations(200, params, graine=7)
        for _ in range(30):
            bruit = proc.avancer(0.05)
            normes = np.hypot(bruit[:, 0], bruit[:, 1])
            assert float(np.max(normes)) <= params.norme_maximale + 1e-12

    def test_variance_stationnaire_independante_du_pas_de_temps(self):
        """La mise a jour exacte de Gillespie conserve Var(xi_x) = sigma^2 quel que soit dt."""
        params = ParametresFluctuations(amplitude=0.25, correlation=0.4, borne_sigma=6.0)
        variances = []
        for idx, dt in enumerate((0.02, 0.002)):
            proc = ProcessusFluctuations(4000, params, graine=100 + idx)
            n_pas = round(2.0 / dt)
            for _ in range(n_pas):
                echantillon = proc.avancer(dt)
            variances.append(float(np.var(echantillon)))
        assert variances[0] == pytest.approx(params.amplitude**2, rel=0.06)
        assert variances[1] == pytest.approx(params.amplitude**2, rel=0.06)
        assert variances[0] == pytest.approx(variances[1], rel=0.06)

    def test_agents_avant_reaction_gardent_une_perturbation_nulle(self):
        proc = ProcessusFluctuations(4, ParametresFluctuations(amplitude=0.2), graine=3)
        bruit = proc.avancer(0.01, np.array([0, 2, 3]), autorises=np.array([True, False, True]))
        assert np.any(bruit[0] != 0.0)
        np.testing.assert_array_equal(bruit[1], 0.0)
        assert np.any(bruit[2] != 0.0)


class TestIntegrationPiscine:
    def test_flux_dedie_et_option_absente_identique_au_bit_pres(self):
        assert FLUX_FLUCTUATIONS == 4
        p_sans = parametres_reduits(graine=1, bruit_marche=None)
        p_zero = parametres_reduits(graine=1, bruit_marche={"amplitude": 0.0})
        p_actif = parametres_reduits(graine=1, bruit_marche={"amplitude": 0.15})

        np.testing.assert_array_equal(positions_initiales(p_sans), positions_initiales(p_actif))
        r_sans = simuler_piscine(p_sans)
        r_zero = simuler_piscine(p_zero)
        np.testing.assert_array_equal(r_zero.x, r_sans.x)
        np.testing.assert_array_equal(r_zero.v, r_sans.v)

    def test_fluctuations_modifient_les_trajectoires_sans_violer_les_parois(self):
        p_sans = parametres_reduits(graine=2)
        p_bruit = parametres_reduits(graine=2, bruit_marche={"amplitude": 0.15, "correlation": 0.4})
        r_sans = simuler_piscine(p_sans)
        r_bruit = simuler_piscine(p_bruit)
        assert not np.array_equal(r_bruit.x, r_sans.x)
        assert r_bruit.violation_paroi_max() < 1e-13
        assert r_bruit.projection.non_convergences == 0

    def test_dt_trop_grand_avec_borne_de_bruit_refuse_a_la_construction(self):
        with pytest.raises(ValueError, match="rayon/5"):
            parametres_reduits(dt=0.018, bruit_marche={"amplitude": 0.3, "borne_sigma": 3.0})

    def test_surcharge_bruit_amplitude_dans_balayage(self):
        base = parametres_reduits().en_dictionnaire()
        modifie = appliquer_fixes(base, {"bruit_amplitude": 0.12})
        assert modifie["bruit_marche"] == {"amplitude": 0.12}
