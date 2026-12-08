"""Balayages E3/E4 de la piscine (M6) : appariement, temoin, cache et commande.

La plupart des tests remplacent `mesurer` par une mesure factice qui lit les
parametres recus : on verifie ainsi ce que le balayage simule, et combien de fois,
sans payer une evacuation par cas. Les tests marques « simulation reelle » justifient
les deux raccourcis du module sur de vraies evacuations de quelques agents.
"""

import json
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import yaml

import viscocrowd.scenarios.balayage_piscine as balayage
from viscocrowd.cli import main
from viscocrowd.io.configuration import lire_configuration
from viscocrowd.model.milieu import Milieu
from viscocrowd.observables.sortie import Sorties
from viscocrowd.scenarios.piscine import ParametresPiscine, simuler_piscine

EXEMPLE = Path(__file__).parents[1] / "experiments/piscine.yaml"


@pytest.fixture
def configuration():
    config = lire_configuration(EXEMPLE)
    config["parametres"]["n_agents"] = 4
    # Les balayages d'adherence (#137, #172) portent sur l'adherence disponible pour
    # manoeuvrer, jusqu'a 1 m/s^2 : sans frottement de marche (#201), qui n'en laisserait
    # aucune a cette valeur.
    config["parametres"]["frottement_marche"] = None
    return config


@pytest.fixture
def appels(monkeypatch):
    """Remplace `mesurer` : chaque mesure encode les parametres qui l'ont produite.

    t50 = graine, t90 = a_max du mouille, t100 = facteur de panique, debit = largeur
    mouillee, non_sortis = 0 : une erreur d'appariement ou de temoin se lit directement
    dans les ecarts.
    """
    recus = []

    def factice(p):
        recus.append(p)
        return {
            "t50": float(p.graine),
            "t90": p.parametres_milieux[Milieu.MOUILLE].acceleration_max,
            "t100": p.facteur_vitesse,
            "debit": p.piscine.largeur_mouillee,
            "non_sortis": 0.0,
            **{f"chutes_{cause}": 0.0 for cause in balayage.CAUSES_CHUTE},
        }

    monkeypatch.setattr(balayage, "mesurer", factice)
    return recus


class TestAppariement:
    def test_temoin_meme_graine_sol_entierement_sec(self, configuration, appels):
        (point,) = balayage.balayer(configuration, "adherence_mouille", [1.0], [7, 8])

        # Chaque ligne du temoin a la graine de la ligne du mouille (colonne t50).
        np.testing.assert_array_equal(point.temoin[:, 0], [7, 8])
        np.testing.assert_array_equal(point.mouille[:, 0], [7, 8])
        # Le temoin est tout sec : a_max du sec, bande de largeur nulle.
        np.testing.assert_array_equal(point.temoin[:, 1], [5.9, 5.9])
        np.testing.assert_array_equal(point.temoin[:, 3], [0.0, 0.0])
        np.testing.assert_array_equal(point.mouille[:, 1], [1.0, 1.0])
        np.testing.assert_array_equal(point.ecart[:, 1], [1.0 - 5.9] * 2)
        np.testing.assert_array_equal(point.ecart[:, 0], [0.0, 0.0])

    def test_seul_le_parametre_balaye_change(self, configuration, appels):
        balayage.balayer(configuration, "facteur_vitesse", [1.0, 2.0], [1])

        facteurs = sorted({p.facteur_vitesse for p in appels})
        assert facteurs == [1.0, 2.0]
        # Le mouille garde le reste du YAML : bande de 3 m, a_max de 3,3 m/s^2.
        mouilles = [p for p in appels if p.piscine.largeur_mouillee > 0]
        assert {p.piscine.largeur_mouillee for p in mouilles} == {3.0}
        assert {p.parametres_milieux[Milieu.MOUILLE].acceleration_max for p in mouilles} == {3.3}

    def test_balayage_vitesse_mouille_applique(self, configuration, appels):
        balayage.balayer(configuration, "vitesse_mouille", [0.8, 1.2], [1])
        mouilles = [p for p in appels if p.piscine.largeur_mouillee > 0]
        assert {p.parametres_milieux[Milieu.MOUILLE].vitesse for p in mouilles} == {0.8, 1.2}

    def test_balayage_lambda_chute_applique(self, configuration, appels):
        balayage.balayer(configuration, "lambda_chute", [1.0, 5.0], [1])
        mouilles = [p for p in appels if p.chutes is not None and p.piscine.largeur_mouillee > 0]
        assert {p.chutes.lambda_chute for p in mouilles} == {1.0, 5.0}

    def test_temoin_lambda_chute_garde_les_memes_chutes(self, configuration, appels):
        """Mouille et temoin ne different que par le sol, chutes comprises (revue de #104)."""
        (point,) = balayage.balayer(configuration, "lambda_chute", [5.0], [1, 2])

        assert len(appels) == 2 * 2
        mouilles = {p.graine: p for p in appels if p.piscine.largeur_mouillee > 0}
        temoins = {p.graine: p for p in appels if p.piscine.largeur_mouillee == 0}
        assert mouilles.keys() == temoins.keys() == {1, 2}
        for g, mouille in mouilles.items():
            assert mouille.chutes is not None
            assert mouille.chutes == temoins[g].chutes
        assert not point.equivaut_au_sec

    @pytest.mark.parametrize(
        ("parametre", "valeurs"),
        [
            ("lambda_domino", [2.0, 8.0]),
            ("lambda_bousculade", [0.0, 5.0]),
            ("facteur_rayon_terre", [1.0, 2.0]),
        ],
    )
    def test_hypotheses_des_chutes_balayees_avec_le_meme_temoin(
        self, configuration, appels, parametre, valeurs
    ):
        """Les hypotheses sans source du module se balaient comme lambda_chute (#130).

        Le module est active avec ses autres valeurs par defaut, et le temoin garde les
        memes chutes : Delta ne mesure que le sol.
        """
        balayage.balayer(configuration, parametre, valeurs, [1])
        assert len(appels) == 2 * len(valeurs)
        assert all(p.chutes is not None for p in appels)
        mouilles = [p for p in appels if p.piscine.largeur_mouillee > 0]
        temoins = [p for p in appels if p.piscine.largeur_mouillee == 0]
        assert {getattr(p.chutes, parametre) for p in mouilles} == set(valeurs)
        assert {p.chutes for p in mouilles} == {p.chutes for p in temoins}
        # Les autres valeurs du module restent celles par defaut.
        assert {p.chutes.lambda_chute for p in appels} == {2.0}

    @pytest.mark.parametrize(
        ("parametre", "valeur", "message"),
        [
            ("facteur_rayon_terre", 0.9, "facteur_rayon_terre"),
            ("lambda_bousculade", -1.0, "lambda_bousculade"),
        ],
    )
    def test_hypotheses_des_chutes_hors_domaine_refusees(
        self, configuration, appels, parametre, valeur, message
    ):
        with pytest.raises(ValueError, match=message):
            balayage.balayer(configuration, parametre, [valeur], [1])
        assert appels == []

    def test_section_scalaire_refusee(self, configuration, appels):
        configuration["parametres"]["chutes"] = 1.0
        with pytest.raises(ValueError, match="pas une section"):
            balayage.balayer(configuration, "lambda_chute", [5.0], [1])

    def test_balayage_temps_espacement_sur_le_yaml_de_reference(self, configuration, appels):
        """Le YAML de reference porte le champ : le balayage n'est pas refuse (revue de #100).

        La reference active T = 0,35 s (#57) ; le balayage remplace bien cette valeur.
        """
        assert configuration["parametres"]["temps_espacement"] == 0.35
        balayage.balayer(configuration, "temps_espacement", [0.25, 0.5], [1])

        mouilles = [p for p in appels if p.piscine.largeur_mouillee > 0]
        temoins = [p for p in appels if p.piscine.largeur_mouillee == 0]
        assert {p.temps_espacement for p in mouilles} == {0.25, 0.5}
        # Le temoin garde le meme temps d'espacement : seul le sol differe.
        assert {p.temps_espacement for p in temoins} == {0.25, 0.5}

    def test_parametres_fixes_appliques_au_mouille_et_au_temoin(self, configuration, appels):
        balayage.balayer(
            configuration, "largeur_mouillee", [3.0, 20.0], [1], fixes={"facteur_vitesse": 1.5}
        )
        assert {p.facteur_vitesse for p in appels} == {1.5}

    def test_relaxation_commune_aux_trois_sols_et_au_temoin(self, configuration, appels):
        """tau est le meme partout (journal du 6 novembre) : le balayage le change partout.

        Sinon on comparerait un mouille a tau = 0,3 s a un temoin sec a tau = 0,5 s, et
        l'ecart melangerait l'effet de tau et celui du sol.
        """
        balayage.balayer(configuration, "relaxation", [0.3, 1.0], [1])

        assert len(appels) == 4  # deux valeurs, un mouille et un temoin chacune
        for p in appels:
            taus = {m: q.relaxation for m, q in p.parametres_milieux.items()}
            assert len(set(taus.values())) == 1, taus
        assert sorted({p.parametres_milieux[Milieu.SEC].relaxation for p in appels}) == [0.3, 1.0]
        # Seul tau change : l'adherence et la vitesse du mouille restent celles du YAML.
        mouilles = [p for p in appels if p.piscine.largeur_mouillee > 0]
        assert {p.parametres_milieux[Milieu.MOUILLE].acceleration_max for p in mouilles} == {3.3}

    @pytest.mark.parametrize(
        ("parametre", "nature", "autre", "duree_autre"),
        [("duree_rebord", "rebord", "echelle", 2.0), ("duree_echelle", "echelle", "rebord", 4.0)],
    )
    def test_duree_de_franchissement_appliquee_au_mouille_et_au_temoin(
        self, configuration, appels, parametre, nature, autre, duree_autre
    ):
        """La duree change pour le mouille ET le temoin : Delta ne mesure que le sol.

        Le temoin depend donc de la valeur, et il est recalcule a chaque valeur.
        """
        balayage.balayer(configuration, parametre, [1.0, 6.0], [1])

        assert len(appels) == 4  # deux valeurs, un mouille et un temoin chacune
        mouilles = [p for p in appels if p.piscine.largeur_mouillee > 0]
        temoins = [p for p in appels if p.piscine.largeur_mouillee == 0]
        assert sorted(p.durees[nature] for p in mouilles) == [1.0, 6.0]
        assert sorted(p.durees[nature] for p in temoins) == [1.0, 6.0]
        # L'autre nature de site garde la duree du YAML.
        assert {p.durees[autre] for p in appels} == {duree_autre}

    def test_duree_negative_refusee_avant_calcul(self, configuration, appels):
        with pytest.raises(ValueError, match="durees"):
            balayage.balayer(configuration, "duree_rebord", [4.0, -1.0], [1])
        assert appels == []

    def test_adherence_eau_sans_toucher_au_mouille_ni_au_sec(self, configuration, appels):
        """Seul a_max de l'eau change, pour le mouille comme pour le temoin."""
        balayage.balayer(configuration, "adherence_eau", [1.0, 1.67], [1])

        assert sorted({p.parametres_milieux[Milieu.EAU].acceleration_max for p in appels}) == [
            1.0,
            1.67,
        ]
        mouilles = [p for p in appels if p.piscine.largeur_mouillee > 0]
        assert {p.parametres_milieux[Milieu.MOUILLE].acceleration_max for p in mouilles} == {3.3}
        assert {p.parametres_milieux[Milieu.SEC].acceleration_max for p in appels} == {5.9}

    def test_relaxation_plus_courte_que_dt_refusee_avant_calcul(self, configuration, appels):
        with pytest.raises(ValueError, match="relaxation"):
            balayage.balayer(configuration, "relaxation", [0.5, 0.005], [1])
        assert appels == []

    def test_configuration_d_entree_intacte(self, configuration, appels):
        avant = json.dumps(configuration, sort_keys=True)
        balayage.balayer(
            configuration, "largeur_mouillee", [10.0], [1], fixes={"facteur_vitesse": 1.5}
        )
        assert json.dumps(configuration, sort_keys=True) == avant

    def test_apres_point_dans_l_ordre_des_valeurs(self, configuration, appels):
        vus = []
        balayage.balayer(
            configuration, "largeur_porte", [1.6, 0.8], [1], apres_point=lambda p: vus.append(p)
        )
        assert [p.valeur for p in vus] == [1.6, 0.8]


class TestCache:
    def test_temoin_commun_calcule_une_fois(self, configuration, appels):
        """Ni la bande ni l'adherence ne changent une piscine seche : un temoin par graine."""
        balayage.balayer(configuration, "largeur_mouillee", [3.0, 10.0, 20.0], [1, 2])
        assert len(appels) == 2 + 3 * 2

    def test_temoin_recalcule_quand_il_depend_de_la_valeur(self, configuration, appels):
        balayage.balayer(configuration, "facteur_vitesse", [1.0, 1.5], [1, 2])
        assert len(appels) == 2 * 2 * 2

    @pytest.mark.parametrize(
        "parametre, valeur", [("adherence_mouille", 5.9), ("largeur_mouillee", 0.0)]
    )
    def test_mouille_equivalent_au_sec_reprend_son_temoin(
        self, configuration, appels, parametre, valeur
    ):
        (point,) = balayage.balayer(configuration, parametre, [valeur], [1, 2])

        assert point.equivaut_au_sec
        assert len(appels) == 2  # les temoins seulement
        np.testing.assert_array_equal(point.ecart, 0.0)


class TestRefus:
    @pytest.mark.parametrize(
        "parametre, valeurs, message",
        [
            ("inconnu", [1.0], "parametre inconnu"),
            ("facteur_vitesse", [], "au moins une valeur"),
            ("facteur_vitesse", [1.0, math.nan], "finis"),
            ("facteur_vitesse", [1.0, 1.0], "distinctes"),
            ("n_agents", [2.5], "entiers"),
            ("n_agents", [1.0], "au moins 2"),
            # Hors domaine au SECOND point : refuse quand meme avant tout calcul.
            ("largeur_porte", [1.2, 30.0], "porte"),
            ("facteur_vitesse", [1.0, -1.0], "facteur_vitesse"),
        ],
    )
    def test_valeurs_refusees_avant_calcul(
        self, configuration, appels, parametre, valeurs, message
    ):
        with pytest.raises(ValueError, match=message):
            balayage.balayer(configuration, parametre, valeurs, [1])
        assert appels == []

    @pytest.mark.parametrize("graines", [[], [1, 1], [-1], [1.5]])
    def test_graines_refusees(self, configuration, appels, graines):
        with pytest.raises(ValueError, match="graine"):
            balayage.balayer(configuration, "facteur_vitesse", [1.0], graines)

    def test_parametre_balaye_ne_peut_pas_etre_fixe(self, configuration, appels):
        with pytest.raises(ValueError, match="parametre balaye"):
            balayage.balayer(
                configuration, "facteur_vitesse", [1.0], [1], fixes={"facteur_vitesse": 2.0}
            )

    def test_scenario_autre_que_piscine(self, configuration, appels):
        with pytest.raises(ValueError, match="piscine"):
            balayage.balayer(configuration | {"scenario": "couloir"}, "n_agents", [2], [1])


class TestSimulationReelle:
    """Les raccourcis du module, verifies sur de vraies evacuations de 3 agents."""

    @staticmethod
    def evacuation(configuration, **changements):
        base = configuration["parametres"] | {"n_agents": 3, "facteur_vitesse": 1.5}
        base = base | changements
        return simuler_piscine(ParametresPiscine(**base, graine=1), archiver_tous=10_000)

    def test_temoin_sans_bande_identique_a_mouille_egal_au_sec(self, configuration):
        """Justifie le cache : avec mouille = sec, la largeur de la bande ne change aucun bit.

        Au facteur 1,5, la relance sature l'adherence du mouille (2,0 m/s > a_max tau =
        1,65 m/s) : si le temoin gardait le moindre carrelage mouille, ses sorties
        differeraient.
        """
        parametres = configuration["parametres"]
        sec_partout = parametres["parametres_milieux"] | {
            "MOUILLE": parametres["parametres_milieux"]["SEC"]
        }
        a = self.evacuation(configuration, parametres_milieux=sec_partout)
        temoin = balayage.temoin(parametres | {"n_agents": 3, "facteur_vitesse": 1.5})
        b = simuler_piscine(ParametresPiscine(**temoin, graine=1), archiver_tous=10_000)

        assert np.all(np.isfinite(a.sorties))
        np.testing.assert_array_equal(a.sorties, b.sorties)

    def test_bande_nulle_identique_au_temoin(self, configuration):
        """Justifie `mouille_equivaut_au_sec` : sans bande, l'adherence du mouille ne sert pas."""
        geometrie = configuration["parametres"]["geometrie"] | {"largeur_mouillee": 0.0}
        a = self.evacuation(configuration, geometrie=geometrie)
        temoin = balayage.temoin(configuration["parametres"] | {"n_agents": 3})
        b = simuler_piscine(
            ParametresPiscine(**(temoin | {"facteur_vitesse": 1.5}), graine=1),
            archiver_tous=10_000,
        )
        np.testing.assert_array_equal(a.sorties, b.sorties)

    def test_adherence_faible_ralentit_l_evacuation(self, configuration):
        """Le balayage voit un effet quand il existe : a_max = 1 m/s^2, relance saturee.

        Reintroduit a l'arret sur le mouille, un agent qui vise 1,34 m/s demande
        1,34 / 0,5 = 2,7 m/s^2 : a 1 m/s^2, il met plus longtemps a repartir.
        """
        config = configuration | {"parametres": configuration["parametres"] | {"n_agents": 3}}
        (point,) = balayage.balayer(config, "adherence_mouille", [1.0], [1])

        assert not point.equivaut_au_sec
        assert point.ecart[0, balayage.MESURES.index("t100")] > 0.1  # s

    def test_rebord_plus_lent_retarde_la_derniere_sortie(self, configuration):
        """Le balayage des durees voit leur effet : 1 s contre 8 s sur le rebord.

        Mesure le 13 novembre, graine 1, trois agents au facteur 1,5 : t100 passe de
        21,6 s a 31,2 s. Le seuil de 5 s laisse une marge sans accepter une duree ignoree.
        """
        config = configuration | {"parametres": configuration["parametres"] | {"n_agents": 3}}
        rapide, lent = balayage.balayer(config, "duree_rebord", [1.0, 8.0], [1])

        t100 = balayage.MESURES.index("t100")
        assert lent.mouille[0, t100] - rapide.mouille[0, t100] > 5.0  # s
        assert lent.temoin[0, t100] - rapide.temoin[0, t100] > 5.0  # s

    def test_evacuation_inachevee_conservee_sans_debit(self, configuration):
        """5 s ne suffisent a personne : rien n'est moyenne sur les seuls agents sortis."""
        base = configuration["parametres"] | {"n_agents": 3, "duree": 5.0}
        mesures = balayage.mesurer(ParametresPiscine(**base, graine=1))

        assert mesures["non_sortis"] == 3.0
        assert mesures["t100"] == math.inf
        assert math.isnan(mesures["debit"])

    def test_pas_de_debit_sur_les_seuls_agents_sortis(self, configuration, monkeypatch):
        """Deux sortis sur trois suffiraient a `debit_seyfried` : le debit doit rester indefini."""
        resultat = SimpleNamespace(
            sorties=np.array([10.0, 12.0, np.nan]),
            projection=SimpleNamespace(verifier_convergence=lambda: None),
            temps_evacuation=lambda fraction: Sorties(
                np.array([10.0, 12.0, np.nan])
            ).temps_evacuation(fraction),
            chutes=(),
        )
        monkeypatch.setattr(balayage, "simuler_piscine", lambda p, **options: resultat)
        base = configuration["parametres"] | {"n_agents": 3}
        mesures = balayage.mesurer(ParametresPiscine(**base, graine=1))

        assert mesures["non_sortis"] == 1.0
        assert mesures["t50"] == 12.0 and mesures["t100"] == math.inf
        assert math.isnan(mesures["debit"])
        assert all(mesures[f"chutes_{c}"] == 0.0 for c in balayage.CAUSES_CHUTE)

    def test_chutes_comptees_par_cause(self, configuration, monkeypatch):
        """Le balayage compte les chutes de chaque cause : c'est la mesure des chutes (#130)."""
        causes = ("glissade", "domino", "glissade", "bousculade", "glissade")
        resultat = SimpleNamespace(
            sorties=np.array([10.0, 12.0, 14.0]),
            projection=SimpleNamespace(verifier_convergence=lambda: None),
            temps_evacuation=lambda fraction: Sorties(
                np.array([10.0, 12.0, 14.0])
            ).temps_evacuation(fraction),
            chutes=tuple(SimpleNamespace(cause=c) for c in causes),
        )
        monkeypatch.setattr(balayage, "simuler_piscine", lambda p, **options: resultat)
        base = configuration["parametres"] | {"n_agents": 3}
        mesures = balayage.mesurer(ParametresPiscine(**base, graine=1))

        assert mesures["chutes_glissade"] == 3.0
        assert mesures["chutes_domino"] == 1.0
        assert mesures["chutes_bousculade"] == 1.0

    def test_vraies_chutes_comptees(self, configuration):
        """Simulation reelle : le decompte rend exactement l'historique du module."""
        base = configuration["parametres"] | {
            "n_agents": 6,
            "chutes": {"lambda_chute": 50.0},
            "facteur_vitesse": 1.5,
        }
        p = ParametresPiscine(**base, graine=3)
        mesures = balayage.mesurer(p)
        r = simuler_piscine(p, archiver_tous=math.ceil(p.duree / p.dt))
        total = sum(mesures[f"chutes_{c}"] for c in balayage.CAUSES_CHUTE)
        assert len(r.chutes) > 0  # sinon le test ne verifierait rien
        assert total == len(r.chutes)


class TestCommande:
    @pytest.fixture
    def fichier(self, configuration, tmp_path):
        chemin = tmp_path / "piscine.yaml"
        chemin.write_text(yaml.safe_dump(configuration), encoding="utf-8")
        return chemin

    def test_bilan_graine_par_graine(self, fichier, tmp_path, appels, capsys):
        sortie = tmp_path / "data" / "balayage.json"
        code = main(
            [
                "balayer-piscine",
                str(fichier),
                "--parametre",
                "adherence_mouille",
                "--valeurs",
                "1",
                "5.9",
                "--graines",
                "3",
                "4",
                "--fixer",
                "facteur_vitesse=1.5",
                "--sortie",
                str(sortie),
            ]
        )

        assert code == 0
        bilan = json.loads(sortie.read_text(encoding="utf-8"))
        assert bilan["parametre"] == "adherence_mouille"
        assert bilan["fixes"] == {"facteur_vitesse": 1.5}
        assert bilan["graines"] == [3, 4]
        assert bilan["contexte"]["code"]["source"] in ("git", "environnement", "indisponible")
        premier, second = bilan["points"]
        assert premier["valeur"] == 1.0 and not premier["equivaut_au_sec"]
        assert bilan["mesures"] == list(balayage.MESURES)
        sans_chutes = [0.0] * len(balayage.CAUSES_CHUTE)
        assert premier["mouille"] == [
            [3.0, 1.0, 1.5, 3.0, 0.0, *sans_chutes],
            [4.0, 1.0, 1.5, 3.0, 0.0, *sans_chutes],
        ]
        assert premier["temoin"] == [
            [3.0, 5.9, 1.5, 0.0, 0.0, *sans_chutes],
            [4.0, 5.9, 1.5, 0.0, 0.0, *sans_chutes],
        ]
        assert second["equivaut_au_sec"]
        assert "(= temoin)" in capsys.readouterr().out

    def test_evacuation_incomplete_affichee_jamais_moyennee(
        self, fichier, tmp_path, monkeypatch, capsys
    ):
        """Graine 2 inachevee au facteur 2 : la case dit « incomplet », le balayage continue."""

        def mesure(p):
            bouche = p.graine == 2 and p.facteur_vitesse == 2.0
            return {
                "t50": 10.0,
                "t90": 20.0,
                "t100": math.inf if bouche else 30.0,
                "debit": math.nan if bouche else 1.5,
                "non_sortis": 4.0 if bouche else 0.0,
                **{f"chutes_{cause}": 0.0 for cause in balayage.CAUSES_CHUTE},
            }

        monkeypatch.setattr(balayage, "mesurer", mesure)
        sortie = tmp_path / "incomplet.json"
        args = ["balayer-piscine", str(fichier), "--parametre", "facteur_vitesse"]
        options = ["--valeurs", "2", "1", "--graines", "1", "2", "--sortie", str(sortie)]
        assert main([*args, *options]) == 0

        bouche, normal = capsys.readouterr().out.strip().splitlines()[-4:-2]
        assert "incomplet 1/2" in bouche and "±" not in bouche.split()[1]
        assert "4/4" in bouche  # non sortis : mouille/temoin, total sur les graines
        assert "incomplet" not in normal
        bilan = json.loads(sortie.read_text(encoding="utf-8"))
        assert bilan["points"][0]["mouille"][1] == [10.0, 20.0, None, None, 4.0, 0.0, 0.0, 0.0]
        assert [p["valeur"] for p in bilan["points"]] == [2.0, 1.0]

    @pytest.mark.parametrize(
        "options, message",
        [
            (["--fixer", "facteur_vitesse"], "NOM=VALEUR"),
            (["--fixer", "inconnu=1"], "NOM=VALEUR"),
            (["--fixer", "n_agents=5", "n_agents=6"], "deux fois"),
            (["--sortie", "bilan.txt"], ".json"),
        ],
    )
    def test_refus_de_la_commande(self, fichier, appels, capsys, options, message):
        args = ["balayer-piscine", str(fichier), "--parametre", "facteur_vitesse"]
        assert main([*args, "--valeurs", "1", "--graines", "1", *options]) == 1
        assert message in capsys.readouterr().err
        assert appels == []

    def test_bilan_existant_jamais_ecrase(self, fichier, tmp_path, appels):
        sortie = tmp_path / "deja.json"
        sortie.write_text("{}", encoding="utf-8")
        args = ["balayer-piscine", str(fichier), "--parametre", "facteur_vitesse"]
        assert main([*args, "--valeurs", "1", "--graines", "1", "--sortie", str(sortie)]) == 1
        assert sortie.read_text(encoding="utf-8") == "{}"
        assert appels == []


def test_lire_fixes_convertit_n_agents_en_entier():
    fixes = balayage.lire_fixes(["n_agents=150", "largeur_porte=0.8"])
    assert fixes == {"n_agents": 150, "largeur_porte": 0.8}
    assert type(fixes["n_agents"]) is int


def test_lire_fixes_refuse_un_entier_non_entier():
    with pytest.raises(ValueError, match="entier"):
        balayage.lire_fixes(["n_agents=150.5"])


def test_appliquer_fixes_laisse_l_original_intact():
    config = lire_configuration(EXEMPLE)["parametres"]
    nouveau = balayage.appliquer_fixes(config, {"largeur_porte": 0.8, "relaxation": 0.4})
    assert config["geometrie"]["largeur_porte"] == 1.2
    assert nouveau["geometrie"]["largeur_porte"] == 0.8
    sols = ("EAU", "MOUILLE", "SEC")
    assert {nouveau["parametres_milieux"][m]["relaxation"] for m in sols} == {0.4}
    assert {config["parametres_milieux"][m]["relaxation"] for m in sols} == {0.5}


def test_reaction_mediane_garde_la_dispersion():
    base = lire_configuration(EXEMPLE)["parametres"] | {
        "reaction": {"mediane": 1.0, "dispersion": 0.5}
    }
    nouveau = balayage._appliquer(base, "reaction_mediane", 10.0)
    assert nouveau["reaction"] == {"mediane": 10.0, "dispersion": 0.5}
    assert base["reaction"]["mediane"] == 1.0


def test_echelles_lues_et_balayees_en_entiers():
    assert balayage.lire_fixes(["echelles=4"]) == {"echelles": 4}
    assert balayage._valeurs_valides("echelles", [0.0, 2.0, 4.0]) == [0, 2, 4]
    with pytest.raises(ValueError):
        balayage._valeurs_valides("echelles", [1.5])


def test_lire_fixes_valeur_non_numerique_message_en_francais():
    """#195 : plus de message anglais de float() (« could not convert string to float »)."""
    with pytest.raises(ValueError, match="doit etre un nombre"):
        balayage.lire_fixes(["n_agents=abc"])
