"""Diagnostic et carte des accelerations ecretees (relance, freinage, virage)."""

from __future__ import annotations

import numpy as np
import pytest

from utilitaires import parametres_reduits, simuler_archive_reduite
from viscocrowd.cli import main
from viscocrowd.io.trajectoires import lire_trajectoire
from viscocrowd.observables.densite import Rectangle
from viscocrowd.observables.ecretage import analyser_ecretage, classer_ecretage
from viscocrowd.scenarios.piscine import simuler_piscine


class TestClassificationUnitaire:
    def test_separe_relance_freinage_virage_et_sous_seuil(self):
        v = np.array(
            [
                [0.0, 0.0],  # depart a l'arret vers +x -> relance (4 m/s^2 > 1.34)
                [2.0, 0.0],  # arret demande (U = 0) -> freinage (-4 m/s^2)
                [2.0, 0.0],  # virage a 90 deg vers +y -> |a_perp| = 4, |a_par| = 4 -> egalite?
                [1.8, 0.0],  # sous le seuil (0.4 m/s^2 < 1.34)
            ]
        )
        # Pour le 3e agent, U = (0, 2) et v = (0.5, 0) : d_i = (0, 1), a_voulue = (-1, 4),
        # donc a_par = 4 > |a_perp| = 1. Pour un pur virage transversal par rapport a U :
        # prenons v = (0, -1.5), U = (1.5, 0) -> d_i = (1, 0), a_voulue = (3, 3) ;
        # ou mieux v = (1.5, -1.5), U = (1.5, 0) -> d_i = (1, 0), a_voulue = (0, 3) -> pur virage !
        v[2] = [1.5, -1.5]
        u = np.array(
            [
                [2.0, 0.0],
                [0.0, 0.0],
                [1.5, 0.0],
                [2.0, 0.0],
            ]
        )
        direction = np.array([[1.0, 0.0]] * 4)
        tau = np.full(4, 0.5)
        a_max = np.full(4, 1.34)

        ecrete, regime, exces = classer_ecretage(v, u, direction, tau, a_max)
        np.testing.assert_array_equal(ecrete, [True, True, True, False])
        np.testing.assert_array_equal(regime, [0, 1, 2, -1])
        np.testing.assert_allclose(exces, [4.0 - 1.34, 4.0 - 1.34, 3.0 - 1.34, 0.0])


class TestAnalyseScenarioEtArchive:
    def test_egalite_entre_resultat_memoire_et_archive_npz(self, tmp_path):
        archive = simuler_archive_reduite(tmp_path / "piscine.npz", duree=12.0)
        donnees = lire_trajectoire(archive)
        p = parametres_reduits(duree=12.0)
        resultat = simuler_piscine(p)

        b_mem = analyser_ecretage(resultat, pas=0.5)
        b_npz = analyser_ecretage(donnees, pas=0.5)

        assert b_mem.duree_plage > 0.0
        assert b_mem.duree_ecretee["relance"] > 0.0  # relances au sortir de l'eau sur le mouille
        assert b_npz.duree_plage == pytest.approx(b_mem.duree_plage)
        for nom in ("relance", "freinage", "virage"):
            assert b_npz.duree_ecretee[nom] == pytest.approx(b_mem.duree_ecretee[nom])
            assert b_npz.impulsion_perdue[nom] == pytest.approx(b_mem.impulsion_perdue[nom])

    def test_somme_des_cartes_egale_la_duree_ecretee_indépendamment_du_pas(self):
        r = simuler_piscine(parametres_reduits(duree=12.0))
        b_grossier = analyser_ecretage(r, pas=0.5)
        b_fin = analyser_ecretage(r, pas=0.25)
        for nom in ("relance", "freinage", "virage"):
            assert float(np.sum(b_grossier.cartes[nom])) == pytest.approx(
                b_grossier.duree_ecretee[nom]
            )
            assert float(np.sum(b_fin.cartes[nom])) == pytest.approx(b_grossier.duree_ecretee[nom])

    def test_filtre_par_zone_borne_la_duree_plage(self):
        r = simuler_piscine(parametres_reduits(duree=12.0))
        b_tout = analyser_ecretage(r)
        b_porte = analyser_ecretage(r, zone=Rectangle(46.0, 47.8, 9.25, 11.25))
        assert 0.0 <= b_porte.duree_plage <= b_tout.duree_plage

    @pytest.mark.parametrize(
        "option, valeur",
        [("chutes", {"lambda_chute": 5.0}), ("bruit_marche", {"amplitude": 0.2})],
    )
    def test_option_non_reconstruite_refusee(self, tmp_path, capsys, option, valeur):
        """Chutes et bruit changent U_i sans etre archives : un bilan serait faux sans le dire."""
        surcharges = {"duree": 2.0, option: valeur}
        with pytest.raises(ValueError, match=option):
            analyser_ecretage(simuler_piscine(parametres_reduits(**surcharges)))

        archive = simuler_archive_reduite(tmp_path / "piscine.npz", **surcharges)
        with pytest.raises(ValueError, match=option):
            analyser_ecretage(lire_trajectoire(archive))
        image = tmp_path / "ecretage.png"
        assert main(["ecretage", str(archive), "--image", str(image)]) == 1
        assert option in capsys.readouterr().err
        assert not image.exists()

    def test_bruit_d_amplitude_nulle_accepte(self):
        """Une amplitude nulle ne change pas U_i : le bilan reste celui sans bruit."""
        sans = analyser_ecretage(simuler_piscine(parametres_reduits()))
        nul = analyser_ecretage(
            simuler_piscine(parametres_reduits(bruit_marche={"amplitude": 0.0}))
        )
        assert nul.duree_ecretee == sans.duree_ecretee

    def test_commande_cli_produit_une_image_et_refuse_ecrasement(self, tmp_path, capsys):
        archive = simuler_archive_reduite(tmp_path / "piscine.npz", duree=12.0)
        image = tmp_path / "ecretage.png"
        assert main(["ecretage", str(archive), "--image", str(image)]) == 0
        assert image.exists() and image.stat().st_size > 0
        assert "relance" in capsys.readouterr().out
        assert main(["ecretage", str(archive), "--image", str(image)]) == 1

    def test_style_rapport_axe_en_metres_sur_fond_blanc(self, tmp_path):
        import matplotlib.pyplot as plt

        from viscocrowd.viz.ecretage import figure_ecretage

        r = simuler_piscine(parametres_reduits(duree=12.0))
        fig, bilan = figure_ecretage(r, pas=0.5, style="rapport")
        try:
            ax = fig.axes[0]
            assert ax.get_xlabel() == "x (m)"
            assert ax.get_ylabel() == "y (m)"
            assert bilan.duree_ecretee_totale >= 0.0
        finally:
            plt.close(fig)

        archive = simuler_archive_reduite(tmp_path / "piscine.npz", duree=12.0)
        image = tmp_path / "ecretage_rapport.png"
        assert main(["ecretage", str(archive), "--image", str(image), "--style", "rapport"]) == 0
        assert image.exists() and image.stat().st_size > 0
