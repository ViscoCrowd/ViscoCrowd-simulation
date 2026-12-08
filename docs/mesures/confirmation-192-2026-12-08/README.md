# Confirmation sur les graines 11 à 20 : départs échelonnés, choix du site, hypothèse tampon (8 décembre 2026, #192)

**Questions et critères**, écrits avant le calcul dans la docstring de [`mesurer.py`](mesurer.py)
(commit `442a8a9`), selon `criteres-acceptation.md` § 3 : un effet de balayage n'entre dans la
conclusion du rapport que s'il est confirmé sur dix nouvelles graines (critère 1, test de signe
exact) et dépasse l'effet du pas de temps (critère 2, mesuré ici à dt/2).

**Calcul.** 270 évacuations, commit `442a8a9` sans modification locale, 8 processus, 714 s.
**270 complètes, aucune incomplète, aucune projection non convergée.** Fichiers :
[`bilan.json`](bilan.json) (évacuation par évacuation) et [`sortie.txt`](sortie.txt).

## A. Départs échelonnés (#187) : atténuation non confirmée

Configuration `experiments/variantes/reaction.yaml`, inchangée depuis #187 (porte de 0,8 m,
plage mouillée jusqu'à la porte, a_max du mouillé 1 m/s², sans frottement de marche), graines
11 à 20. Δ = mouillé − sec.

| Médiane de réaction | Δt50 (s) | Δt90 (s) | Δt100 (s) | Δt90 > 0 |
|---|---|---|---|---|
| 1 s | +6,76 ± 1,09 | +13,03 ± 1,60 | +14,02 ± 1,57 | 10/10 |
| 5 s | +4,37 ± 4,18 | +9,38 ± 8,23 | +10,35 ± 8,28 | 9/10 |
| 10 s | +3,19 ± 4,12 | +8,29 ± 7,71 | +7,35 ± 7,90 | 9/10 |
| 20 s | +2,41 ± 3,55 | +6,34 ± 6,88 | +2,08 ± 3,55 | 8/10 |
| 1 s, dt/2 | +6,60 ± 1,24 | +13,14 ± 1,43 | +14,00 ± 1,49 | 10/10 |
| 10 s, dt/2 | +3,02 ± 3,85 | +8,12 ± 7,62 | +7,16 ± 7,67 | 9/10 |

Critère fixé dans #192 : d = Δt90(10 s) − Δt90(1 s) = **−4,74 ± 7,70 s**, en baisse sur
**8 graines sur 10** (p = 0,11), contre au moins 9 requises. Le critère 2 est largement rempli
(effet du pas 0,28 s). **L'atténuation n'est donc pas confirmée.** Par graine : −5,8, −5,1, −1,6,
−4,3, −6,9, −1,7, −0,1, +1,9, −25,0, +1,1 s. Le sens est celui des graines 1 à 10 (−5,59 s,
10/10) et la baisse de 1 à 20 s de médiane est sur 10/10 (−6,69 ± 7,28 s), mais elle reste très
inégale d'une graine à l'autre. L'effet inertiel lui-même est retrouvé : +13,0 s sur Δt90 à 1 s
de médiane, contre +12,4 s sur les graines 1 à 10.

## B. Choix du site (#188) : le maître-nageur confirmé, le choix local non

Référence actuelle (**avec le frottement de marche de #214**, absent de #188), mouillée,
100 baigneurs. Δ = variante − sans choix.

| Variante | Graines | t100 (s) | Part des échelles | Δt100 (s) | En baisse | Critère |
|---|---|---|---|---|---|---|
| Sans choix | 1 à 10 | 52,03 ± 1,92 | 23,6 % | — | — | — |
| Sans choix | 11 à 20 | 52,45 ± 1,79 | 21,4 % | — | — | — |
| Choix local | 1 à 10 | 50,90 ± 1,56 | 6,0 % | −1,13 ± 1,20 | 9/10 | (exploratoire) |
| Choix local | 11 à 20 | 51,53 ± 1,80 | 5,4 % | −0,92 ± 1,36 | 8/10 | **non confirmé** (p = 0,11) |
| Maître-nageur | 1 à 10 | 49,61 ± 1,22 | 4,7 % | −2,42 ± 1,85 | 10/10 | (exploratoire) |
| Maître-nageur | 11 à 20 | 49,94 ± 1,08 | 4,3 % | −2,51 ± 2,04 | 9/10 | **confirmé** (p = 0,02 ; effet du pas 0,10 s) |

Sur la référence actuelle, le choix local passe le critère 1 sur les graines 1 à 10 (ce n'était
pas le cas dans #188 : 7/10), mais pas sur les graines 11 à 20 : il reste une indication
(environ −1 s, 2 % de t100). Le maître-nageur raccourcit l'évacuation de 2,5 s (5 % de t100),
confirmé, au-dessus du seuil de pertinence de 1 %. Comme le prévoit #192, il reste une
**illustration** : aucune source ne décrit ce comportement. Les deux réduisent la part des
échelles de 22 % à 5 % environ. Δt50 ne bouge presque pas (−0,1 à −0,3 s) : le gain porte sur
la fin de l'évacuation.

## C. Hypothèse tampon (#202, point 2) : aucun effet sur le débit de la porte

Première mesure, exploratoire. Référence, porte de 0,8 m saturée, 100 baigneurs, graines 1 à 10.

| Variante | J_s mouillé (pers/(m·s)) | J_s sec | t100 mouillé (s) | t100 sec |
|---|---|---|---|---|
| Sans choix | 2,233 ± 0,018 | 2,239 ± 0,019 | 71,05 | 70,57 |
| Choix local | 2,243 ± 0,029 | 2,255 ± 0,027 | 70,80 | 70,17 |
| Maître-nageur | 2,256 ± 0,021 | 2,257 ± 0,018 | 70,47 | 70,11 |

- Δ J_s (choix − sans) : +0,010 (local) et +0,023 (maître-nageur) pers/(m·s) sur le mouillé,
  +0,016 et +0,018 sur le sec, en hausse sur 7 ou 8 graines sur 10 : **sous le critère 1**, et
  1 % du débit au plus.
- Interaction (l'écart mouillé − sec change-t-il avec le choix ?) : −0,006 et +0,005, 5/10 :
  **nulle**.
- Δ J_s mouillé − sec : −0,006 à −0,001, 4 à 6 graines sur 10.

**L'hypothèse tampon telle que la pose la problématique n'est pas observée** : à porte saturée,
répartir l'extraction ne change pas le débit de la porte, ni sur le sec ni sur le mouillé. La
porte de 0,8 m écoule une seule file (#198, § 6.4) : ce qui arrive en amont n'y change rien tant
qu'il en arrive assez pour la saturer.

## Limites

- A garde la configuration de #187, d'avant le frottement de marche : c'est ce qu'il fallait
  confirmer, mais elle n'est plus la référence.
- Une seule dispersion du temps de réaction (0,5), des valeurs de réaction et de choix du site
  sans source ; le maître-nageur est un scénario illustratif.
- C ne porte que sur les graines 1 à 10 : un effet nul n'a pas besoin de confirmation, mais un
  effet inférieur à 1 % du débit ne peut pas être exclu.
