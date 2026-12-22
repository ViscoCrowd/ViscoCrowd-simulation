# M9 : pas de temps sur la configuration réaliste à effet (9 décembre 2026)

**Pourquoi ce calcul.** Avec le frottement de marche (#201, #214), le carrelage mouillé
ordinaire, posé jusqu'à une porte saturée de 0,8 m, a un effet net : Δt50 = +3,80 s et
Δt100 = +9,54 s, sur 10 graines sur 10, confirmés sur les graines 11 à 20 (campagne finale,
[`campagne-finale-2026-12-08/`](../campagne-finale-2026-12-08/), `e4-mouille-porte-saturee`).
Le plan de M7 (#221) ne vérifiait le pas de temps que sur la référence (`m9-dt`) et sur la
configuration à 1 m/s² sans frottement (`m9-dt-effet`). Ce calcul, hors de la liste figée,
comble ce manque avant que le rapport publie ces chiffres. Il ne change ni la liste ni les
critères.

**Critère** ([`criteres-acceptation.md`](../../criteres-acceptation.md) § 2, inchangé) :
l'écart apparié moyen entre Δt et Δt/2 doit rester sous une erreur standard (entre graines
pour une grandeur brute, celle de Δ pour un écart). Sinon, la grandeur se publie au pas fin
et l'écart est signalé.

## Conditions

- **Code** : commit `3cf4e34` (branche de #232, dont `src/` et `experiments/` sont identiques
  à `8ef838e` de la campagne finale et à `dev`), `modifications_locales = False`.
- **Machine et lancement** : ceux de la campagne finale (un processus, BLAS sur un fil).
  De 20 h 41 à 21 h 05 le 09/12/2026, code 0, journal d'erreur vide (`erreurs.err`).
- **Commande** :

  ```bash
  viscocrowd balayer-piscine experiments/piscine.yaml --parametre dt --valeurs 0.01 0.005 \
    --fixer largeur_porte=0.8 largeur_mouillee=20 --graines 1 2 3 4 5 6 7 8 9 10 \
    --sortie data/m9-porte-saturee/m9-dt-porte-saturee.json
  ```

  Au pas de 0,01 s, le calcul redonne au millième `e4-mouille-porte-saturee` (valeur 20).

## Résultat

Recalcul : `python docs/mesures/m9-porte-saturee-2026-12-09/verifier.py`
(sortie dans [`verification.txt`](verification.txt)).

| Grandeur | Δt = 0,01 s | Δt/2 | Écart en erreurs standard | Critère |
|---|---|---|---|---|
| Δt50 | +3,803 s | +3,795 s | 0,09 | rempli |
| Δt90 | +9,013 s | +8,863 s | **1,08** | non rempli |
| Δt100 | +9,538 s | +9,441 s | 0,43 | rempli |
| Δ débit | −0,317 | −0,314 pers/(m·s) | 0,33 | rempli |
| t50, t90, t100, débit bruts (mouillé) | | | 0,28 ; 0,41 ; 0,63 ; 0,96 | rempli |

À Δt/2, Δt50 et Δt100 restent positifs sur les 10 graines.

**Lecture.** Les trois grandeurs que publie le rapport (Δt50, Δt100 et Δ débit) ne dépendent
pas du pas. Δt90 bouge de 0,15 s, un peu plus d'une erreur standard (0,14 s) : le rapport ne
le publie pas pour cette configuration. S'il le faisait, ce serait au pas fin (+8,86 s). Le
débit brut est juste sous le seuil (0,96).
