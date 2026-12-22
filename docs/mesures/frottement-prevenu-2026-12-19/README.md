# Frottement de marcheurs prévenus et τ = 0,8 s (19 décembre 2026)

**Pourquoi ces calculs.** Deux questions venues de la relecture de #232 et #233 :

1. La référence retire μ_m = 0,20 de l'adhérence, la valeur de marcheurs qui ne s'attendent pas
   à glisser (Beschorner et al. 2016). Or le rapport cite des marcheurs *prévenus* pour garder la
   même vitesse sur le mouillé. Cham et Redfern (2002,
   [doi](https://doi.org/10.1016/S0966-6362(01)00150-3)) mesurent un frottement requis maximal
   16 à 33 % plus bas quand on s'attend à un sol glissant, soit μ_m = 0,168 à 0,134.
2. Les critères de robustesse ([`criteres-acceptation.md`](../../criteres-acceptation.md) § 5)
   prennent τ de 0,3 à 0,8 s ; la campagne finale a calculé 0,3, 0,5 et 1,0 s, pas 0,8.

## Conditions

- **Code** : commit `3cf4e34`, `modifications_locales = False`, mêmes sources que la campagne
  finale (`9a958242d52e`).
- **Machine** : Windows 11, Python 3.12.10, BLAS sur un fil. Codes de retour 0, erreurs vides.
- **Commandes** (graines 1 à 10, en tête de chaque `.txt`) :

  ```bash
  viscocrowd balayer-piscine experiments/piscine.yaml --parametre frottement_marche \
    --valeurs 0.134 0.168 --graines 1 2 3 4 5 6 7 8 9 10 --sortie reference.json
  viscocrowd balayer-piscine experiments/piscine.yaml --parametre frottement_marche \
    --valeurs 0.134 0.168 --fixer largeur_porte=0.8 largeur_mouillee=20 \
    --graines 1 2 3 4 5 6 7 8 9 10 --sortie porte-saturee.json
  viscocrowd balayer-piscine experiments/piscine.yaml --parametre relaxation \
    --valeurs 0.8 --graines 1 2 3 4 5 6 7 8 9 10 --sortie relaxation.json
  ```

## Résultat

Recalcul : `python docs/mesures/frottement-prevenu-2026-12-19/verifier.py` (sortie dans
[`verification.txt`](verification.txt)). Les lignes 0,20 et τ = 0,5 s viennent de la
[campagne finale](../campagne-finale-2026-12-08/).

| μ_m | a_max mouillé | Δt50, référence | Δt50, porte saturée | Δt100, porte saturée | Δ débit, porte saturée |
|---|---|---|---|---|---|
| 0,20 (référence) | 1,34 m/s² | +0,47 ± 0,36 s (9/10) | +3,80 ± 0,32 s (10/10) | +9,54 ± 0,71 s (10/10) | −14 % |
| 0,168 | 1,65 m/s² | +0,21 ± 0,17 s (9/10) | +2,09 ± 0,54 s (10/10) | +5,51 ± 0,83 s (10/10) | −9 % |
| 0,134 | 1,99 m/s² | +0,15 ± 0,12 s (9/10) | +1,10 ± 0,40 s (10/10) | +2,97 ± 0,50 s (10/10) | −5 % |

« Porte saturée » : porte de 0,8 m, plage mouillée sur 20 m.

| τ | Δt50, référence | Δt100, référence |
|---|---|---|
| 0,5 s (référence) | +0,47 ± 0,36 s (9/10) | +0,72 ± 0,81 s (9/10) |
| 0,8 s | +0,23 ± 0,24 s (9/10) | +0,27 ± 1,38 s (7/10) |

**Lecture.** Le ralentissement de la porte saturée résiste à un frottement de marcheurs
prévenus, avec une ampleur réduite. Le retard de la référence garde son signe, mais passe sous le
seuil de pertinence (0,3 s sur t50), avec μ_m ≤ 0,168 comme avec τ = 0,8 s.

## Limites

- Balayages **exploratoires** (§ 3) : décrits par leur décompte de graines, sans être dits
  détectés, ni confirmés sur les graines 11 à 20. Pas de temps non vérifié à Δt/2.
- Cham et Redfern ont été lus sur le résumé, pas sur le texte intégral. Leurs essais mêlent sol
  plat et rampes descendantes, et leurs 16 sujets marchaient sans urgence : la réduction de 16
  à 33 % est transposée à une évacuation.
- μ_m est abaissé sur les deux sols, le sec compris. Sur le sec, la relance n'est presque pas
  écrêtée, donc l'effet est négligeable.
