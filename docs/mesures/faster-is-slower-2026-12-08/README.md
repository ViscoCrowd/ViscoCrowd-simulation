# *Faster-is-slower* sur les graines 1 à 10 (8 décembre 2026, #191)

**Question et critères**, écrits avant le calcul dans la docstring de [`mesurer.py`](mesurer.py)
(commit `22d9ff0`). Le balayage du 17 novembre (#166) n'avait que cinq graines, avec lesquelles
un test de signe exact ne descend pas sous p = 0,06. On le relance sur les graines 1 à 10 :

- **Q1** : sans régulation, t100 remonte-t-il entre les paniques 2,5 et 3 (*faster-is-slower*) ?
  Et avec la régulation ?
- **Q2** : sans régulation, à panique 1, le témoin sec se fige-t-il plus souvent que le mouillé ?

**Protocole.** Référence actuelle (`experiments/piscine.yaml`, **avec le frottement de marche de
#214**, absent de #166), porte de 0,8 m, 150 baigneurs, dt = 0,005 s, durée 180 s, panique 1 à 3.
Deux séries : la référence (« avec », T = 0,35 s) et la même sans régulation (« sans »,
`temps_espacement: null`). Mouillé et témoin sec appariés. 200 évacuations, 7 processus,
4 186 s, commit `22d9ff0` sans modification locale. Fichiers : [`bilan.json`](bilan.json)
(évacuation par évacuation, avec les instants de sortie) et [`sortie.txt`](sortie.txt).

**Comptage à part.** 197 évacuations complètes, **3 incomplètes**, toutes sans régulation à
panique 1 (sec graines 1 et 7, 30 et 59 baigneurs jamais sortis ; mouillé graine 10, 46),
**aucune projection non convergée**. Les incomplètes comptent dans les tests de signe (t = +∞),
pas dans les moyennes.

## t100 (s), médiane par panique

| Panique | 1 | 1,5 | 2 | 2,5 | 3 |
|---|---|---|---|---|---|
| Avec régulation, mouillé | 124,0 | 99,0 | 81,5 | 74,3 | 78,8 |
| Avec régulation, sec | 124,2 | 98,0 | 80,4 | 71,3 | 71,0 |
| Sans régulation, mouillé | 73,9 (9 complètes) | 54,4 | 51,1 | 52,2 | 53,6 |
| Sans régulation, sec | 79,7 (8 complètes) | 54,6 | 51,1 | 52,0 | 52,1 |

## Q1 : pas de *faster-is-slower* détecté

d = t100(3) − t100(2,5), graine par graine (critère 1 du § 3) :

| Série | Sol | Sens | p | Médiane de d | Critère |
|---|---|---|---|---|---|
| Sans régulation | mouillé | hausse 7/10 | 0,34 | +1,0 s | non |
| Sans régulation | sec | hausse 6/10 | 0,75 | +1,4 s | non |
| Avec régulation | mouillé | hausse 8/10 | 0,11 | +3,4 s | non |
| Avec régulation | sec | 5/10 | 1,00 | −0,6 s | non |

Sur t90, aucune série ne dépasse 7/10. **Sur dix graines, la remontée vue dans #166 (médianes
+2,8 et +5,2 s sur cinq graines) ne se confirme pas** : sans régulation, t100 atteint un plancher
vers 51 s à panique 2, puis reste plat, entre 52 et 54 s en médiane, avec un écart-type entre
graines de 4 à 8 s. Avec la régulation, t100 décroît jusqu'à 2,5, puis le sec plafonne (71 s).

## Q2 : bouchages, pas de conclusion possible

Sans régulation, à panique 1 : **sec 2/10, mouillé 1/10**. Trois paires discordantes seulement
(sec seul bouché 2, mouillé seul 1), quand le critère en demande au moins huit. Le sens est celui
de #166 (2/5 contre 0/5), mais la fréquence ne se distingue pas du hasard. Aucun bouchage à
partir de la panique 1,5, ni avec la régulation.

## Ce qui apparaît en plus : le mouillé coûte à forte panique, avec la régulation

Exploratoire, sans critère fixé d'avance pour cette lecture (balayage, § 3) : Δt100 mouillé − sec,
apparié.

| Panique | Avec régulation | Graines > 0 | Sans régulation | Graines > 0 |
|---|---|---|---|---|
| 1 | −0,03 ± 0,51 | 3/10 | −6,3 ± 8,2 (7 paires) | 2/10 |
| 1,5 | +0,72 ± 1,09 | 7/10 | −1,1 ± 2,6 | 3/10 |
| 2 | +1,02 ± 0,81 | 8/10 | +0,4 ± 2,2 | 4/10 |
| 2,5 | **+4,6 ± 5,2** | **9/10** | +2,2 ± 7,5 | 6/10 |
| 3 | **+6,5 ± 5,2** | **10/10** | −1,4 ± 5,8 | 5/10 |

Avec la régulation, à partir de la panique 2,5, la bande mouillée de référence (3 m, adhérence
3,3 − 0,20 × 9,81 = 1,34 m/s² depuis #214) retarde la dernière sortie sur 9 et 10 graines sur
10, et t90 sur 9/10 (+2,3 et +4,2 s). À panique 3, la vitesse souhaitée sur la plage est de
4,0 m/s : une relance depuis l'arrêt demande 8 m/s², six fois l'adhérence du mouillé et deux
fois celle du sec. C'est le mécanisme inertiel de #137, cette fois sans plage glissante jusqu'à
la porte. **À confirmer sur les graines 11 à 20 avant d'en faire un résultat.** Sans régulation,
le bruit des bouchons transitoires (écart-type de 2 à 8 s) masque tout écart.

## Intervalles entre sorties

Avec la régulation, aucun intervalle ne dépasse 1 s jusqu'à la panique 1,5 ; à 3, 4 à 6 % des
intervalles dépassent 1 s, et aucun ne dépasse 2 s. Sans régulation, les plus longs atteignent
7 à 10 s à panique 1 (bouchons transitoires avant les arches définitives), 2 à 5 s au-delà.
Détail dans [`sortie.txt`](sortie.txt), section 5.

## Limites

- Exploratoire au sens du § 3 : ni la remontée ni l'effet du mouillé à forte panique ne sont dits
  détectés sans confirmation sur les graines 11 à 20.
- La série sans régulation est un modèle volontairement moins réaliste (la régulation est
  étalonnée sur E0) : elle montre un mécanisme, pas la référence.
- Les bouchons sont définitifs dans ce modèle : sans bruit dynamique, une arche ne cède jamais.
