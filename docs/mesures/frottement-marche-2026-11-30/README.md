# Frottement consommé par la marche : validation (30 novembre 2026, #201)

Commit `2ee0133` (code de `frottement_marche`, YAML encore sans frottement), sans modification
locale, Windows, 6 processus. `mesurer.py`, `bilan.json` (graine par graine), `sortie.txt`.

## E0 : l'étalonnage de T ne bouge pas

`goulot.yaml` (T = 0,35 s), N = 20, 40 et 60, b = 0,8 à 1,2 m, graines 1 à 10. **Les 150 débits
sont identiques au bit près** avec et sans `frottement_marche: 0.20` : sur E0, l'accélération
voulue reste sous le plafond réduit (U/τ ≈ 2,7 m/s² < 5,9 − 1,96 = 3,94 m/s²). Écart moyen absolu
à Seyfried : 2,8 % (N = 60, étalonnage), 5,7 % (N = 40) et 7,3 % (N = 20), comme dans #141.

## Piscine : mouillé − témoin sec, graines 1 à 10

| RCOF | Pas | Δt50 (s) | Δt90 (s) | Δt100 (s) | Δ J_s |
|---|---|---|---|---|---|
| 0,20 | Δt | **+0,469 ± 0,362** (9/10) | +0,987 ± 0,681 (9/10) | +0,717 ± 0,806 (9/10) | −0,02 (4/10 > 0) |
| 0,20 | Δt/2 | **+0,474 ± 0,370** (9/10) | +1,015 ± 0,608 (10/10) | +0,763 ± 0,720 (9/10) | −0,03 (3/10 > 0) |
| 0,25 | Δt | +1,220 ± 0,378 (10/10) | +2,920 ± 0,772 (10/10) | +4,301 ± 2,361 (9/10) | −0,20 (1/10 > 0) |
| 0,25 | Δt/2 | +1,227 ± 0,463 (10/10) | +2,965 ± 0,720 (10/10) | +4,387 ± 2,257 (10/10) | −0,20 (0/10 > 0) |

Sans frottement, la référence donne Δt50 = −0,01 ± 0,07 s (E1/E2). Avec 0,20, Δt50 est
**détecté** (9/10, test de signe p = 0,021), **pertinent** (au-dessus de 0,3 s, 1 % de t50) et
**indépendant du pas** : l'effet du pas sur Δt50 vaut +0,005 s, soit 1 % de l'écart (critère 2 du
§ 3). Ces chiffres redonnent exactement ceux du prototype de #201.
