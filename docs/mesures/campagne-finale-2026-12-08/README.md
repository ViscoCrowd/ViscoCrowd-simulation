# Campagne finale M7 sur la référence avec frottement de marche (8 décembre 2026)

Plan et critères, écrits avant le calcul : [`2026-12-06-campagne-finale-m7.md`](../../superpowers/plans/2026-12-06-campagne-finale-m7.md)
(#221, avec #222), [`criteres-acceptation.md`](../../criteres-acceptation.md) § 2 à 4.
Liste des calculs : [`experiments/campagne-finale.yaml`](../../../experiments/campagne-finale.yaml) (20 calculs, graines 1 à 10).

## Conditions

- **Code** : commit `8ef838e` (`dev`), `git status` vide. Les 18 bilans JSON portent tous ce
  commit, `modifications_locales = False` et la même empreinte des sources (`9a958242d52e`). Entre
  `8ef838e` et `dev` au moment du versement (`2876b9e`, après `jalon-4.2`), `src/` et
  `experiments/` sont identiques : les résultats valent pour `dev` et pour `jalon-4.2`.
- **Machine** : Intel Core Ultra 7 155H (16 cœurs, 22 fils), 15,6 Go de RAM, Windows 11
  (10.0.26300), Python 3.14.2, numpy 2.5.3, scipy 1.18.1.
- **Lancement** : un calcul par processus, au plus 5 en même temps, BLAS sur un fil
  (`OPENBLAS_NUM_THREADS = OMP_NUM_THREADS = MKL_NUM_THREADS = 1`), chaque calcul par
  `viscocrowd rejouer-campagne experiments/campagne-finale.yaml --seulement <id> --sortie data/finale`.
  Confirmation : `--graines 11 12 13 14 15 16 17 18 19 20 --sortie data/finale-11-20`, en parallèle.
- **Durée** : de 9 h 54 à 12 h 08, soit 2 h 14 au total ; durée de chaque calcul dans
  [`journaux/suivi-finale.json`](journaux/suivi-finale.json). Les 22 calculs et la lecture
  finissent avec le code 0, et tous les journaux d'erreur (`journaux/*.err`) sont vides.

## Fichiers

| Dossier | Contenu |
|---|---|
| [`finale/`](finale/) | Les 20 calculs, graines 1 à 10 : sortie console (`.txt`) et, pour les balayages et diagrammes, bilan graine par graine (`.json`) |
| [`finale-11-20/`](finale-11-20/) | Confirmation sur les graines 11 à 20 : `e4-mouille-porte-saturee` et `e3-frottement-marche` |
| [`lecture-navigation/`](lecture-navigation/) | Lecture graine par graine de `e1-e2-navigation` (voir plus bas) |
| [`journaux/`](journaux/) | Erreurs de chaque processus (`.err`, toutes vides) et suivi des débuts, fins et codes de retour. Les sorties de progression (`.log`) ne sont pas versées (`*.log` dans `.gitignore`) : elles redisent les `.txt` de `finale/` |
| [`verifier.py`](verifier.py), [`verification.txt`](verification.txt) | Recalcul de tous les verdicts depuis les bilans de ce dossier |

`comparer-piscine` n'écrit que des moyennes. Pour le test de signe :
- **`e1-e2`** est lu graine par graine dans `e3-frottement-marche` à la valeur 0,2 : c'est le même
  calcul (référence mouillée contre la même piscine toute sèche, mêmes graines), et ses moyennes
  redonnent celles de `e1-e2.txt` au centième ;
- **`e1-e2-navigation`** est relu par `balayer-piscine experiments/variantes/navigation.yaml
  --parametre frottement_marche --valeurs 0.2 --graines 1 … 10`, même commit. Ce calcul ne change
  rien à la configuration ; ses moyennes redonnent celles de `e1-e2-navigation.txt` au centième.

## Verdicts

Δ = mouillé − témoin sec, apparié graine par graine. « k/n » : graines du signe de la moyenne
parmi les n non nulles ; p : test de signe exact bilatéral.

### Critères jugés

| Calcul | Critère | Obtenu | Attendu | Verdict |
|---|---|---|---|---|
| `e0-n40` | écart moyen absolu de J_s à Seyfried ≤ 10 % | **5,7 %** | 5,7 % | rempli |
| `e0-n20` | idem | **7,4 %** | 7,3 % | rempli |
| `e0-n60` | ajustement de T, non jugé | 2,8 % | 2,8 % | — |
| `e1-e2`, Δt50 | détecté (critères 1 et 2), pertinent > 0,3 s | **+0,469 ± 0,362 s**, 9/10, p = 0,021 ; effet du pas 0,004 (Δt/2) et 0,017 s (Δt/4) | +0,47 ± 0,36 s, 9/10 | **détecté et pertinent** |
| `e1-e2`, Δt100 | détecté (critères 1 et 2), pertinent > 0,5 s | **+0,717 ± 0,806 s**, 9/10, p = 0,021 ; effet du pas 0,047 et 0,046 s | +0,72 ± 0,81 s, 9/10 | **détecté et pertinent** |
| `e1-e2-navigation`, Δt50 | même signe que `e1-e2` et détecté (critère 1) | **+0,759 ± 0,646 s**, 9/10, p = 0,021 | +0,50 à +0,75 s | **la conclusion tient** |
| `m9-dt` | écart à Δt/2 et Δt/4 < 1 erreur standard, grandeurs brutes et Δ | au plus 0,20 ES | < 1 | rempli |
| `m9-dt-effet` | écart à Δt/2 < 1 erreur standard | t50 : **1,54 ES** (brute), **1,57 ES** (Δ) ; t90, t100, débit : 0,35 à 0,64 ES | < 1 | **non rempli sur t50** (voir Anomalies) |

E0 : aucun bouchage ni non-convergence sur les 150 évacuations. Les sorties d'`etalonner-goulot`
donnent J_s au centième, et l'écart est recalculé sur ces valeurs arrondies : d'où 7,4 % au lieu
des 7,3 % de #214, calculés sur les valeurs exactes.

Δt90, non jugé, va dans le même sens : +0,987 ± 0,681 s (9/10) pour `e1-e2`, +1,657 ± 1,290 s
(9/10) avec la navigation. Δt100 avec la navigation (+0,717 ± 0,889 s, 10/10) n'est pas jugé :
il dépend du pas avec ce modèle (#213, #222).

### Balayages exploratoires (graines 1 à 10)

Décrits par leur décompte de graines, sans être dits détectés (§ 3).

| Calcul | Valeur | Δt50 (s) | Δt100 (s) |
|---|---|---|---|
| `e3-frottement-marche` | 0 | −0,014 ± 0,074 (7/10 > 0) | −0,077 ± 0,167 (4/10 > 0) |
| | **0,2 (réf.)** | +0,469 ± 0,362 (9/10) | +0,717 ± 0,806 (9/10) |
| | 0,25 | +1,220 ± 0,378 (10/10) | +4,301 ± 2,361 (9/10) |
| `e3-temps-espacement` | 0,25 s | +0,401 ± 0,369 (9/10) | +2,047 ± 1,050 (10/10) |
| | 0,5 s | +0,428 ± 0,218 (10/10) | +0,796 ± 0,638 (9/10) |
| `e3-relaxation` | 0,3 s | +0,568 ± 0,241 (10/10) | +1,529 ± 1,002 (10/10) |
| | **1,0 s** | **+0,015 ± 0,137 (6/10)** | +0,517 ± 1,203 (8/10) |
| `e3-vitesse-mouille` | 0,7 | +1,600 ± 0,731 (10/10) | +0,621 ± 0,953 (8/10) |
| `e4-largeur-porte` | 0,8 m | +0,288 ± 0,311 (8/10) | +0,479 ± 0,468 (8/10) |
| | 1,0 m | +0,501 ± 0,465 (10/10) | +0,852 ± 0,600 (10/10) |
| | 1,6 m | +0,626 ± 0,369 (9/10) | +0,807 ± 0,877 (9/10) |
| `e4-population` | 50 | +0,335 ± 0,087 (10/10) | +0,454 ± 0,316 (9/10) |
| | 150 | +0,482 ± 0,285 (10/10) | +0,593 ± 0,470 (8/10) |
| | 200 | +0,339 ± 0,401 (7/10) | +0,871 ± 1,041 (8/10) |
| `e4-mouille-porte-saturee` (porte 0,8 m) | bande de 3 m | +0,288 ± 0,311 (8/10) | +0,479 ± 0,468 (8/10) |
| | **mouillé sur 20 m** | **+3,803 ± 0,322 (10/10)** | **+9,538 ± 0,709 (10/10)** |
| `e4-adherence-porte-saturee` (porte 0,8 m, 20 m, sans frottement) | 1 m/s² | +6,523 ± 0,867 (10/10) | +13,796 ± 1,622 (10/10) |
| | 2 m/s² | +0,920 ± 0,448 (10/10) | +2,472 ± 0,509 (10/10) |
| | 3,3 m/s² | +0,051 ± 0,187 (6/10) | +0,083 ± 0,408 (6/10) |
| `e4-temoin-inertie` (porte 0,8 m, bande de 3 m, sans frottement) | 1 m/s² | +0,517 ± 0,483 (9/10) | +0,545 ± 0,546 (9/10) |
| | 2 m/s² | +0,163 ± 0,273 (8/10) | +0,257 ± 0,358 (8/10) |

Les lignes de référence (0,35 s, 0,5 s, 1,2 m, 100 baigneurs) redonnent `e1-e2` au millième près.
`m8-goulot`, `m8-piscine`, `m8-piscine-porte-saturee` et `m8-piscine-plage-glissante` sont des
données brutes pour les figures, sans critère.

### Confirmation sur les graines 11 à 20

| Calcul | Valeur | Δt50 (s) | Δt100 (s) | Constat |
|---|---|---|---|---|
| `e4-mouille-porte-saturee` | **mouillé sur 20 m** | **+3,742 ± 0,696 (10/10, p = 0,002)** | **+8,887 ± 0,863 (10/10, p = 0,002)** | **confirmé** |
| | bande de 3 m | +0,317 ± 0,306 (9/10) | +0,030 ± 0,528 (5/10, p = 1) | Δt100 non confirmé |
| `e3-frottement-marche` | **0,2 (réf.)** | **+0,435 ± 0,151 (10/10, p = 0,002)** | +0,632 ± 0,557 (9/10, p = 0,021) | **confirmé** |
| | 0,25 | +0,917 ± 0,424 (10/10) | +3,009 ± 1,401 (10/10) | confirmé |
| | 0 | +0,021 ± 0,027 (9/10) | −0,013 ± 0,149 (6/10) | signe constant sur t50, mais 0,02 s : non pertinent |

## Anomalies

1. **`m9-dt-effet` : Δt50 dépend du pas.** Sur la configuration à effet (porte de 0,8 m, plage
   glissante à 1 m/s² jusqu'à la porte, sans frottement), Δt50 passe de +6,523 à +6,093 s à
   Δt/2, soit 1,57 erreur standard de Δ ; t50 brut bouge de 1,54 erreur standard. t90, t100 et le
   débit tiennent le critère. **Ce n'est pas nouveau** : #140 trouvait le même décalage
   (6,53 → 6,07 s, 1,7 ES, voir [`balayages-piscine.md`](../../balayages-piscine.md), « Pas de
   temps »). Règle du § 2 : **Δt50 de cette configuration se publie au pas fin, +6,09 s**, avec
   l'écart signalé. L'effet reste de 10/10 graines à l'un et l'autre pas.
2. **`e1-e2-navigation`** : Δt50 = +0,759 s dépasse de 0,009 s le haut de la fourchette attendue
   (+0,50 à +0,75 s). Sans conséquence : le critère porte sur le signe et la détection, et l'écart
   est 70 fois plus petit que l'écart-type (0,646 s).
3. **Lecture graine par graine** : un calcul hors liste, `lecture-navigation/`, a été ajouté pour
   le test de signe de la navigation (voir « Fichiers »). Il ne change ni la liste ni les critères.

## Constats à reprendre dans le rapport

- **Conclusion principale, sur la référence finale** : le sol mouillé retarde l'évacuation de
  +0,47 s sur t50 et +0,72 s sur t100, détectés, pertinents et indépendants du pas ; la conclusion
  tient avec la navigation (+0,76 s sur t50).
- **Mouillé jusqu'à une porte saturée** : +3,7 à +3,8 s sur t50 et +8,9 à +9,5 s sur t100, confirmé
  sur 20 graines. Le mouillé **ralentit** la sortie au lieu d'augmenter le débit : l'hypothèse
  « tampon » de la problématique n'est pas observée.
- **L'effet vient de la file devant la porte** : à adhérence égale (1 m/s²), +6,5 s sur t50 quand
  le glissant va jusqu'à la porte, contre +0,5 s quand il se limite à la bande de 3 m.
- **Limite** : l'effet du mouillé disparaît à τ = 1,0 s (Δt50 = +0,015 s, 6/10). Il suppose des
  baigneurs qui accélèrent franchement (τ ≤ 0,5 s), puisque seul le plafond d'accélération
  distingue le mouillé du sec.
