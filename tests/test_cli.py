"""Le verdict de `viscocrowd valider-moteur` et son code de retour.

La commande affichait ses mesures et rendait toujours 0 : une regression du
moteur aurait donc laisse la CI verte. Ces tests portent sur la decision
elle-meme, pas sur les quatorze secondes de simulation qui la precedent — le
parcours complet est exerce par le job « Reproductibilite des figures ».
"""

import numpy as np
import pytest

from utilitaires import EXEMPLE, piscine_reduite
from viscocrowd.cli import conclure, hors_seuil, main
from viscocrowd.io.trajectoires import lire_trajectoire


class TestHorsSeuil:
    def test_une_valeur_sous_le_seuil_ne_produit_aucun_message(self):
        assert hors_seuil("recouvrement", 1e-9, 1e-6) is None

    def test_une_valeur_egale_au_seuil_passe(self):
        """La tolerance est le recouvrement ACCEPTE, pas celui qui est refuse."""
        assert hors_seuil("recouvrement", 1e-6, 1e-6) is None

    def test_une_valeur_au_dessus_du_seuil_est_signalee(self):
        message = hors_seuil("recouvrement", 2e-6, 1e-6)

        assert message is not None
        assert "recouvrement" in message
        assert "2.000e-06" in message  # la valeur mesuree figure dans le message
        assert "1.0e-06" in message  # et le seuil qu'elle depasse

    def test_un_nan_compte_comme_un_echec(self):
        """Un NaN echoue toutes les comparaisons : il ne doit pas passer pour bon.

        C'est le piege de `if valeur > seuil` : NaN > seuil est faux, donc un
        critere devenu NaN aurait ete declare conforme.
        """
        assert hors_seuil("energie", float(np.nan), 1e-12, "J") is not None

    def test_un_infini_compte_comme_un_echec(self):
        assert hors_seuil("energie", float(np.inf), 1e-12, "J") is not None

    def test_l_unite_est_reprise_telle_quelle(self):
        message = hors_seuil("remontee d'energie", 1.0, 0.0, "J")

        assert message is not None
        assert message.endswith("J")


class TestConclure:
    def test_aucun_echec_rend_zero(self, capsys):
        assert conclure([]) == 0
        assert "reussie" in capsys.readouterr().out

    def test_un_seul_echec_rend_un(self, capsys):
        assert conclure(["recouvrement : 2.000e-06 m > seuil 1.0e-06 m"]) == 1

        sortie = capsys.readouterr().out
        assert "ECHEC" in sortie
        assert "recouvrement" in sortie  # le critere fautif est nomme

    @pytest.mark.parametrize("nombre", [1, 2, 5])
    def test_tous_les_echecs_sont_rapportes_pas_seulement_le_premier(self, nombre, capsys):
        """On veut la liste complete : corriger un critere a la fois ferait perdre du temps."""
        echecs = [f"critere {k}" for k in range(nombre)]

        assert conclure(echecs) == 1

        sortie = capsys.readouterr().out
        for echec in echecs:
            assert echec in sortie
        assert f"{nombre} critere(s)" in sortie


def test_sortie_redirigee_en_cp1252_ecrite_en_utf8(monkeypatch):
    """Sous Windows, une sortie redirigee est en cp1252, qui ne connait pas « Δ ».

    `comparer-piscine` y echouait a l'affichage, apres huit minutes de calcul.
    """
    import argparse
    import io
    import sys

    from viscocrowd import cli

    tampon = io.BytesIO()
    sortie_windows = io.TextIOWrapper(tampon, encoding="cp1252", newline="\n")
    monkeypatch.setattr(sys, "stdout", sortie_windows)
    analyseur = argparse.ArgumentParser()
    analyseur.set_defaults(fonction=lambda args: print("écart apparié Δ vs E1") or 0)
    monkeypatch.setattr(cli, "construire_analyseur", lambda: analyseur)
    assert cli.main([]) == 0
    sys.stdout.flush()
    assert tampon.getvalue().decode("utf-8") == "écart apparié Δ vs E1\n"


def test_simuler_accepte_fixer(tmp_path):
    sortie = tmp_path / "a.npz"
    commande = ["simuler", str(piscine_reduite(tmp_path)), "--sortie", str(sortie)]
    assert main([*commande, "--fixer", "n_agents=4", "largeur_porte=0.9"]) == 0
    donnees = lire_trajectoire(sortie)
    assert donnees.x.shape[1] == 4
    assert donnees.metadonnees["surcharges"] == {"n_agents": 4, "largeur_porte": 0.9}


def test_simuler_refuse_un_nom_inconnu(tmp_path, capsys):
    sortie = tmp_path / "a.npz"
    assert main(["simuler", str(EXEMPLE), "--sortie", str(sortie), "--fixer", "porte=0.9"]) == 1
    assert "--fixer attend" in capsys.readouterr().err
    assert not sortie.exists()


def test_tous_les_modules_viz_a_commande_sont_declares():
    """Une commande de visualisation s'ajoute dans viz.COMMANDES, pas dans cli.py."""
    import importlib
    import pkgutil

    from viscocrowd import viz

    trouves = {
        m.name
        for m in pkgutil.iter_modules(viz.__path__)
        if hasattr(importlib.import_module(f"viscocrowd.viz.{m.name}"), "ajouter_commande")
    }
    assert set(viz.COMMANDES) == trouves
    assert list(viz.COMMANDES) == sorted(viz.COMMANDES)


def test_les_commandes_de_visualisation_restent_disponibles():
    from viscocrowd.cli import construire_analyseur

    sous = next(
        a for a in construire_analyseur()._actions if a.__class__.__name__ == "_SubParsersAction"
    )
    attendues = {
        "attente",
        "bouchons",
        "comparer-variantes",
        "diagramme-anime",
        "duel",
        "ecretage",
        "figure-panique",
        "pose-longue",
        "pression",
        "trainee",
    }
    assert attendues <= set(sous.choices)


def test_construire_la_cli_n_impose_pas_le_rendu_hors_ecran():
    """Depuis #196, la CLI importait `viz.figures`, qui fait `matplotlib.use("Agg")` :
    `rejouer`, `lancer` et `menu` refusaient alors d'ouvrir leur fenetre sur tous les postes.

    Le test tourne dans un interpreteur neuf, avec un backend non interactif mais distinct
    d'Agg (svg) : il tient donc aussi en CI, sans ecran. Si un import force Agg, il le voit.
    """
    import os
    import subprocess
    import sys

    code = (
        "import matplotlib\n"
        "from viscocrowd.cli import construire_analyseur\n"
        "construire_analyseur()\n"
        "print(matplotlib.get_backend())\n"
    )
    env = os.environ | {"MPLBACKEND": "svg"}
    sortie = subprocess.run(
        [sys.executable, "-c", code], env=env, capture_output=True, text=True, check=True
    )
    assert sortie.stdout.strip().lower() == "svg"
