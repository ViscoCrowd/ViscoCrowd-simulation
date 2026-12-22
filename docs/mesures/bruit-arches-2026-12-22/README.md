# Le bruit de marche empêche-t-il les arches définitives ? (22 décembre 2026)

**Pourquoi.** Nous avions écrit que le bruit d'Ornstein-Uhlenbeck « débloquait » des arches figées
de 11,5 à 57,7 s. La mesure citée, `arches_bloquees.txt`
([18 décembre](../auto-mouillage-et-deblocage-2026-12-18/)), montre l'inverse : sans bruit, aucune
des cinq graines ne se bloque (interruption la plus longue : 8,5 s), et ces interruptions
apparaissent *avec* le bruit. On refait donc l'essai là où des évacuations se bloquent vraiment.

**Protocole**, écrit avant le calcul dans [`mesurer.py`](mesurer.py) (commit `6fccfc4`) : celui de
[#226](../faster-is-slower-2026-12-08/) à panique 1, sans régulation. Porte de 0,8 m,
150 baigneurs, dt = 0,005 s, 180 s, graines 1 à 10, mouillé et témoin sec, bruit de 0, 0,10 et
0,20 m/s. 60 évacuations, 27 min sur 22 processus. Fichiers : [`bilan.json`](bilan.json),
[`sortie.txt`](sortie.txt).

## Résultats

| Sol | Bruit (m/s) | Bloquées à 180 s | Plus long intervalle moyen* | Interruptions de plus de 10 s* |
|---|---|---|---|---|
| Sec | 0 | 1/10 | 2,65 s | 0 |
| Sec | 0,10 | 0/10 | 6,43 s | 1 (40,6 s) |
| Sec | 0,20 | 0/10 | 6,61 s | 2 (22,0 et 21,0 s) |
| Mouillé | 0 | 4/10 | 3,98 s | 2 |
| Mouillé | 0,10 | 0/10 | 2,54 s | 0 |
| Mouillé | 0,20 | 0/10 | 6,44 s | 2 (10,8 et 16,8 s) |

\* Évacuations complètes seulement.

- **Blocages (Q1) : pas de conclusion.** 5/20 sans bruit, 0/20 à chaque amplitude. Les cinq paires
  discordantes vont dans le même sens (p = 0,062), mais le critère en demande huit.
- **Interruptions (Q2) : pas d'effet détecté.** Le plus long intervalle augmente sur 10 paires sur
  15 à 0,10 m/s (p = 0,30) et 11 sur 15 à 0,20 m/s (p = 0,12). Le bruit ne le raccourcit pas.
- Sans bruit non plus, une arche n'est pas toujours définitive : à la graine 4 sur le mouillé, la
  porte repart après 16,2 s.

## Le contrôle prévu échoue : les blocages dépendent de la machine

Sans bruit, on devait retrouver les trois évacuations bloquées de #226 (sec 1 et 7, mouillé 10).
On trouve sec 8 et mouillé 1, 2, 6 et 10. Le code n'est pas en cause : relancé sur ce PC Windows
pour quatre cas (42 s simulées), celui de #226 (`4e604bf`) et celui d'aujourd'hui (`6fccfc4`)
donnent des sorties identiques au bit près. Seul l'environnement diffère : #226 a tourné sous
macOS arm64 (Python 3.14, NumPy 2.5.3), ce calcul sous Windows AMD64 (Python 3.12, NumPy 2.5.4).
Les sorties coïncident au début, puis divergent entre 22 et 38 s : c'est ce qu'on attend d'écarts
d'arrondi amplifiés par une foule sans régulation.

Conséquence : sans régulation, un blocage ne se cite pas graine par graine, et « le sec se bouche
plus que le mouillé » ne tient pas (2 contre 1 sous macOS, 1 contre 4 sous Windows).

**Avec la régulation, la machine ne change rien.** [`regule_deux_machines.py`](regule_deux_machines.py)
refait sous Windows 20 évacuations régulées de #226 (panique 1,5, porte de 0,8 m) : 0,04 s d'écart
au plus sur t50, t90 et t100, et la même différence mouillé − sec à 0,01 s près
([`regule_deux_machines.txt`](regule_deux_machines.txt)). La comparaison E1/E2 de la campagne
finale, relancée sur la même plateforme (Windows), redonne aussi les valeurs publiées :
Δt50 = 0,47 ± 0,36 s et Δt100 = 0,72 ± 0,81 s (9/10).

## À panique 1,5

Le bilan du 18 décembre ne donnait que des moyennes. [`panique_1_5.py`](panique_1_5.py) refait les
40 évacuations et applique le test de signe ([`panique_1_5.txt`](panique_1_5.txt)). C'est une
lecture exploratoire, ajoutée après avoir vu les moyennes. Aucune évacuation ne s'y bloque.

| Bruit 0 → 0,20 m/s | Moyenne | Graines en baisse | p |
|---|---|---|---|
| Mouillé, P(Δ > 1 s) | 3,64 → 1,21 % | 9/9 | 0,004 |
| Mouillé, plus long intervalle | 1,82 → 1,24 s | 9/10 | 0,021 |
| Sec, P(Δ > 1 s) | 3,13 → 1,82 % | 6/8 | 0,29 |
| Sec, plus long intervalle | 1,79 → 1,56 s | 7/10 | 0,34 |

Le bruit fluidifie donc la porte sur le mouillé à panique 1,5, mais rien ne montre qu'il débloque
une arche.
