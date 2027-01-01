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
