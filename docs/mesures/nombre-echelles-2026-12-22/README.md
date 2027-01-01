# Nombre d'échelles, de 0 à 8 (22 décembre 2026, #59)

**Pourquoi.** Le nombre d'échelles était le dernier paramètre d'E4 sans balayage. Il se règle depuis
#174 (`geometrie.echelles`), mais rien n'avait été mesuré.

**Protocole**, écrit avant le calcul dans [`mesurer.py`](mesurer.py) : référence (100 baigneurs, porte
de 1,2 m), 0, 2, 4, 6 et 8 échelles réparties sur les deux grands côtés, graines 1 à 10, mouillé et
témoin sec. 100 évacuations, toutes complètes. Fichiers : [`bilan.json`](bilan.json),
[`sortie.txt`](sortie.txt).

**À savoir.** `n = 2` n'est pas la référence, dont les deux échelles sont près de la porte (#174). On
compare les `n` entre eux, jamais à la référence. Balayage exploratoire (§ 3 des
[critères](../../criteres-acceptation.md)) : on donne le décompte des graines, sans parler d'effet
détecté.

| Échelles | t50 mouillé (s) | t100 mouillé (s) | Sortis par une échelle | Δt50 mouillé − sec (s) | Δt100 mouillé − sec (s) |
|---|---|---|---|---|---|
| 0 | 32,31 ± 0,63 | 51,42 ± 1,38 | 0 % | +0,25 ± 0,17 (10/10) | +0,37 ± 0,38 (9/10) |
| 2 | 32,25 ± 0,60 | 54,47 ± 2,58 | 29 % | +0,31 ± 0,15 (10/10) | +0,81 ± 1,86 (7/10) |
| 4 | 31,96 ± 0,43 | 56,00 ± 3,48 | 53 % | +0,31 ± 0,19 (9/10) | +0,72 ± 0,84 (9/10) |
| 6 | 31,96 ± 0,65 | 53,55 ± 2,96 | 63 % | +0,40 ± 0,16 (10/10) | +1,76 ± 2,11 (10/10) |
| 8 | 31,83 ± 0,33 | 52,29 ± 1,13 | 71 % | +0,33 ± 0,27 (8/10) | +0,54 ± 0,62 (9/10) |

## Lecture

- **Le retard du mouillé garde son signe quel que soit le nombre d'échelles** : Δt50 et Δt100 sont positifs en moyenne
  à chaque valeur. Δt50 va de 0,25 à 0,40 s, autour du seuil de pertinence de 0,3 s.
- **Ajouter des échelles ne raccourcit pas nettement l'évacuation.** De 2 à 8 échelles, t50 baisse de
  0,42 ± 0,56 s (7 graines sur 10) et t100 de 2,2 ± 2,4 s (8 sur 10) : le critère 1 (9 sur 10) n'est
  pas rempli. Parmi 4, 6 et 8 échelles, seul `n = 6` le remplit face à `n = 2`, sur t50 (9 graines
  sur 10), avec un écart sous le seuil de pertinence (−0,29 ± 0,42 s).
- **Sans échelle, t100 est plus court qu'avec deux** : −3,0 ± 2,5 s, sur 9 graines sur 10. La cause
  n'a pas été cherchée.

Les durées de franchissement (4 s au rebord, 2 s à l'échelle) n'ont pas de source. Ces chiffres
décrivent le modèle, pas une vraie piscine.
