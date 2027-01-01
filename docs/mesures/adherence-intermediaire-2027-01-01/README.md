# Adhérences de 2 à 3,3 m/s² devant la porte saturée (1er janvier 2027)

**Question.** Le § 2 du rapport prévoit que la régulation d'espacement sature quand
Π_frein = U/(2T a_max) dépasse 1, soit sous a* = 2,87 m/s². Aucun calcul n'existait entre 2 et
3,3 m/s² : Shaleena l'a relevé dans la PR #244. Y a-t-il un seuil ?

## Protocole, fixé avant le calcul

- Porte de 0,8 m, plage mouillée sur 20 m, sans frottement de marche : la configuration
  `e4-adherence-porte-saturee` de la campagne finale.
- a_max du mouillé : 2,25, 2,5, 2,75 et 3 m/s². Les valeurs 1, 2 et 3,3 sont recalculées pour
  contrôle et doivent redonner la campagne finale.
- Graines 1 à 10, puis 11 à 20 pour confirmer. Témoin sec apparié graine par graine.
- Contrôle du pas de temps à Δt/2 pour 2,5 et 3 m/s², graines 1 à 10.
- Mesures : Δt50, Δt100, débit, et durée écrêtée en relance et en freinage dans la zone de la
  porte (1,8 × 2 m).

## Prévisions, écrites avant le calcul

1. **Si Π_frein = 1 est un seuil**, le freinage écrêté est nul à 3 et 3,3 m/s² et apparaît à
   2,75 m/s².
2. **Si la relance porte la perte de débit**, Δt100 croît sans saut quand a_max baisse, comme la
   perte par relance (U − a_max τ)²/(2 a_max U) : 0,010, 0,022, 0,036, 0,057, 0,087 et 0,127 s
   de 3,3 à 2 m/s².

## Conditions

- **Code** : commit `7c5b595`, `modifications_locales = False`. Ce commit contient le protocole et
  les prévisions ci-dessus, avant tout résultat.
- **Machine** : Windows 11, Python 3.12.10, BLAS sur un fil ; 190 évacuations en 270 s.
- **Commande** : `python docs/mesures/adherence-intermediaire-2027-01-01/mesurer.py`, puis
  `verifier.py` (sortie dans [`verification.txt`](verification.txt)).
- **Contrôles** : aucune évacuation incomplète. À 1, 2 et 3,3 m/s², les temps et le débit
  redonnent la campagne finale à 5·10⁻⁷ près, l'arrondi du bilan.

## Résultat

| a_max | Π_rel | Π_frein | Δt100, graines 1 à 10 | Δt100, graines 11 à 20 | Débit | Relance écrêtée | Freinage écrêté |
|---|---|---|---|---|---|---|---|
| 3,3 m/s² | 1,22 | 0,87 | +0,08 ± 0,41 s (6/10) | −0,33 ± 0,80 s (2/10) | −0,1 % | 0,08 pers·s | 0,05 pers·s |
| 3 m/s² | 1,34 | 0,96 | +0,01 ± 0,54 s (6/10) | −0,14 ± 0,76 s (5/10) | 0,0 % | 1,40 pers·s | 0,13 pers·s |
| 2,75 m/s² | 1,46 | 1,04 | +0,39 ± 0,55 s (8/10) | +0,34 ± 0,77 s (7/10) | −0,6 % | 4,32 pers·s | 0,21 pers·s |
| 2,5 m/s² | 1,61 | 1,15 | +0,68 ± 0,55 s (9/10) | +0,44 ± 0,59 s (8/10) | −1,1 % | 8,97 pers·s | 0,40 pers·s |
| 2,25 m/s² | 1,79 | 1,28 | +1,50 ± 0,66 s (10/10) | +1,21 ± 1,08 s (8/10) | −2,5 % | 15,41 pers·s | 0,85 pers·s |
| 2 m/s² | 2,01 | 1,44 | +2,47 ± 0,51 s (10/10) | +2,38 ± 1,12 s (10/10) | −4,0 % | 23,76 pers·s | 1,65 pers·s |
| 1 m/s² | 4,02 | 2,87 | +13,80 ± 1,62 s (10/10) | +13,48 ± 1,65 s (10/10) | −19,1 % | 53,34 pers·s | 18,76 pers·s |

Débit : graines 1 à 10, écart au témoin sec. Durées écrêtées : zone de la porte, moyenne des
graines 1 à 20 ; elles sont nulles sur le sol sec.

**Prévision 1 : réfutée.** Le freinage écrêté n'est pas nul au-dessus de 2,87 m/s² (18 graines
sur 20 à 3 m/s², 13 à 3,3 m/s²), et il ne saute pas en dessous : il double à peu près à chaque
quart de m/s². Π_frein = 1 n'est pas un seuil. Le modèle l'explique : la décélération demandée
vaut au plus U/τ = 4,02 m/s², quand le meneur est arrêté au contact. Le freinage peut donc être
écrêté dès que a_max < U/τ, la même borne que pour la relance. U/(2T) est la décélération
constante qui arrête l'agent sur le jeu U T ; ce n'est pas celle que la loi demande.

**Prévision 2 : confirmée.** Δt100 croît sans saut quand l'adhérence baisse, et la relance
porte 90 % ou plus de l'écrêtage de 2 à 3 m/s².

**Où l'effet devient-il net ?** À 2 m/s² : dix graines sur dix, deux fois. À 2,25 m/s², la
confirmation ne donne que huit graines sur dix. Au-dessus, rien n'est détecté.

## Limites

- Balayage exploratoire, une seule largeur de porte (0,8 m) et sans frottement de marche.
- À 2,5 m/s², l'effet de Δt/2 sur Δt100 (−0,28 s) dépasse l'erreur standard (0,18 s) : au pas
  fin, l'écart tombe à +0,40 s. Ce point n'est pas interprété. À 3 m/s², Δt50 change de signe à
  Δt/2 : l'écart est dans le bruit.
