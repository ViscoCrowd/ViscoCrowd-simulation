# Choix du site et profondeur du bassin (8 décembre 2026, #202, point 3)

**Question**, écrite avant le calcul dans la docstring de [`mesurer.py`](mesurer.py) (commit
`057ec27`). `couts_sites` estimait le trajet jusqu'à chaque site avec une vitesse de nage
uniforme, alors qu'avec `profondeur` (#186) le nageur avance à v_eau (d / 0,7)^−0,38, et que le
champ eikonal de l'eau en tient déjà compte. La correction (`6c14b91`) intègre la lenteur le
long du segment par la méthode de Simpson à cinq points. Change-t-elle l'évacuation ?

**Protocole.** Référence `experiments/piscine.yaml` (mouillée), choix local
{portee: 3, periode: 1, marge: 1} comme dans #188 et #204, bassin de #186 (1,0 m à gauche,
0,7 m côté porte), graines 1 à 10. Deux calculs sur deux commits propres, sans modification
locale : `avant` au commit `057ec27` (trajet à vitesse uniforme), `apres` au commit `6c14b91`
(trajet par la profondeur). Fichiers : [`avant.json`](avant.json), [`apres.json`](apres.json)
(graine par graine, avec la suite des sites franchis), [`comparaison.txt`](comparaison.txt).

**Critère**, fixé avant le calcul (comme #204) : la correction change l'évacuation si l'écart
apparié de t100 (après − avant) a le même signe sur au moins 9 graines sur 10.

## Résultat : aucun effet décelable sur l'évacuation

| Graine | t100 avant (s) | t100 après (s) | Δ (s) | Échelles avant | après |
|---|---|---|---|---|---|
| 1 | 51,59 | 51,05 | −0,53 | 5/100 | 5/100 |
| 2 | 51,96 | 51,98 | +0,02 | 7/100 | 7/100 |
| 3 | 50,17 | 50,95 | +0,78 | 5/100 | 5/100 |
| 4 | 51,01 | 50,93 | −0,08 | 6/100 | 6/100 |
| 5 | 48,43 | 48,26 | −0,17 | 4/100 | 4/100 |
| 6 | 52,19 | 52,14 | −0,05 | 6/100 | 6/100 |
| 7 | 54,03 | 54,04 | +0,01 | 6/100 | 6/100 |
| 8 | 50,97 | 50,97 | +0,0002 | 4/100 | 4/100 |
| 9 | 49,68 | 49,71 | +0,03 | 7/100 | 7/100 |
| 10 | 49,61 | 49,66 | +0,05 | 5/100 | 5/100 |

Δt100 = +0,01 ± 0,32 s (écart-type), même signe sur 6 graines sur 10 : **le critère n'est pas
rempli**. La part des échelles reste à 5,5 % avant comme après.

**Lecture.** La correction change bien des choix : aucune des dix graines ne franchit la même
suite de sites. Mais elle ne déplace que des nageurs entre sites voisins de même nature. À 3 m
de portée, deux sites candidats sont à des profondeurs qui diffèrent d'au plus
3 / 25 × 0,3 = 0,036 m sur ce bassin, soit environ 2 % de vitesse. Les écarts de t100 restent
dans le bruit d'une évacuation où un choix changé décale toute la suite (écart-type de 0,32 s,
contre 1,6 s entre graines).

**Ce que ça règle.** Le point 3 de #202 : le coût du choix est désormais cohérent avec la
vitesse que la profondeur donne au nageur et avec le champ de guidage. L'option reste
désactivée dans la référence, et rien ne change sans `profondeur` (tests au bit près).
