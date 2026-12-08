# Frottement de marche sur l'anneau (1er décembre 2026, M8, #201)

**Question**, écrite avant le calcul dans la docstring de [`mesurer.py`](mesurer.py) (commit
`ab68f33`) : depuis #214, E0 et la piscine retirent de l'adhérence du sol la part que la
marche consomme déjà (RCOF = 0,20). L'anneau gardait l'adhérence entière, alors qu'il reprend
les paramètres de marche de E0. Faut-il l'aligner, et cela change-t-il les chiffres de M8 ?

Commit `ab68f33` (le code de `dev`), sans modification locale, conteneur Python 3.12.15 aux
versions de `requirements.lock.txt`, 12 processus, 549 s. Sec de `anneau.yaml` tel quel
(a_max = 5,9 m/s²), puis réduit par `avec_frottement_marche` (5,9 − 0,20 × 9,81 = 3,938 m/s²),
mêmes graines 1 à 10. Fichiers : [`bilan.json`](bilan.json) (cas par cas, avec le contexte
d'exécution) et [`sortie.txt`](sortie.txt).

## Résultat : 250 simulations sur 250 identiques au bit près

Critère fixé avant le calcul : la série de vitesse moyenne et les distances au centre doivent
être égales au bit près avec et sans frottement.

| Série | Départ, vitesses | N | ρ (pers/m²) | Identiques |
|---|---|---|---|---|
| A, référence de M8 (16 novembre) | voies, v0 commune | 19 à 339 | 0,25 à 4,50 | 100/100 |
| B, variantes de #167 (20 novembre) | désordonné | 38 à 188 | 0,50 à 2,49 | 50/50 |
| B | voies, v0 dispersée (0,26 m/s) | 38 à 188 | 0,50 à 2,49 | 50/50 |
| B | désordonné et dispersée | 38 à 188 | 0,50 à 2,49 | 50/50 |

Les vitesses de la série A redonnent celles du 16 novembre, par exemple 0,582 ± 0,014 m/s à
2,49 pers/m² et 0,089 ± 0,007 m/s à 4,50 pers/m². Violation maximale : 10⁻⁶ m, la tolérance de
projection.

**Lecture.** L'accélération voulue ne dépasse jamais le plafond réduit. Partir arrêté vers v0
demande v0 / τ = 2,68 m/s², plus le terme centripète (v² / R ≈ 0,3 m/s²), soit moins de
3,94 m/s². C'est le même mécanisme que sur E0 (#214, 150 débits identiques). Même avec la
dispersion, le plus rapide (v0 + 2σ = 1,86 m/s) demande 3,72 m/s² au départ. **Aligner
`anneau.yaml` sur E0 et la piscine ne change donc aucun chiffre publié de M8.**

## Sonde, hors protocole : la navigation

La navigation (#158) n'entre pas dans le protocole ci-dessus. Elle est une option, et sert de
test de robustesse. Ses agents vont jusqu'à 1,45 v0 et changent de direction à chaque pas :
le plafond réduit peut y mordre. [`sonde-navigation.py`](sonde-navigation.py) a été lancée au
même commit, hors du dépôt et sans contexte enregistré (784 s). Elle couvre N = 19, 113 et
226, τ = 0,5 et 0,20 s, graines 1 et 2, sur 40 s comme dans #149 et #213. Sortie :
[`sonde-navigation.txt`](sonde-navigation.txt).

**11 cas sur 12 sont identiques au bit près.** Le dernier (N = 113, τ = 0,20 s, graine 2) passe
de 1,1730 à 1,1689 m/s, soit −0,004 m/s : sept fois moins que l'écart-type entre graines à
cette densité (± 0,030 m/s, #213). Les bilans de navigation de #149 et #213 restent ceux de
l'adhérence entière. `tests/test_anneau.py` rejoue celui du 17 novembre avec
`frottement_marche: None`.
