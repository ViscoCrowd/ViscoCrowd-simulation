# Jalon 5 — campagnes finales, diagramme fondamental et sensibilité

Fiche préparée le 19 décembre 2026 et mise à jour le 1er janvier 2027 pour la publication `jalon-5`. Conformément à
[CONTRIBUTING § 3.4](../../CONTRIBUTING.md#34-passer-de-dev-à-main), le tag annoté `jalon-5` et sa
GitHub Release désigneront le commit exact de fusion de la PR `dev` → `main` (**Create a merge
commit**, jamais squash), une fois les PR constitutives (#232 à #247) relues et intégrées dans `dev`.

Ce jalon clôt l'ensemble des mesures et validations scientifiques `M1` à `M9` de la
[spécification § 9](../superpowers/specs/2026-10-06-viscocrowd-design.md#9-jalons) sur la
référence finale avec frottement de marche (`frottement_marche: 0.20`, figée dans `jalon-4.2`).
La version contient également le rapport LaTeX complet du jalon 6 (sections 1 à 7, figures `fig01`
à `fig11`, 18 pages hors annexes et annexes A à F), dont la relecture collective finale avant remise Moodle (R5/R6,
5 janvier 2027) et les transparents de soutenance (R7, 18 janvier 2027) feront l'objet de la
clôture du jalon 6.

## Ce que livre le jalon 5

| Tâche | Contenu | PR principales |
|---|---|---|
| M1 | Densité et vitesse par cellules de Voronoï bornées par réflexions axiales (`observables.densite`) ; validation exacte sur réseaux cristallins et nuages aléatoires | #53 |
| M2 | Biais lié à la tolérance d'exclusion et aux contacts multiples mesuré au goulot E0 sur 10 graines appariées (`10⁻⁷` vs `10⁻⁶ m` : `p = 1,000`, écart max `6,9 × 10⁻⁴ pers/m²`) | #48, #101 |
| M3 | Vérification de la relation et des constantes de Weidmann (1993) sur la source primaire de l'ETH Zürich (`v0 = 1,34 m/s`, `γ = 1,913 pers/m²`, `D_max = 5,4 pers/m²`, `J_max = 1,225 pers/(m·s)`) | #51 |
| M4 | Étalonnage du goulot sec E0 face à Seyfried et al. (2009) : régulation vitesse–espacement de Tordeux ordonnée par le temps eikonal (`T = 0,35 s`, écart moyen `2,8 %` sur `N = 60`, `5,7 %` et `7,3 %` hors ajustement sur `N = 40` et `20`, identique au bit près avec et sans frottement de marche) | #56, #58, #100, #116, #141, #214 |
| M5 | Comparaison appariée piscine sèche (E1) contre piscine à bande mouillée de 3 m (E2) sur la référence finale : `Δ t50 = +0,47 ± 0,36 s` et `Δ t100 = +0,72 ± 0,81 s` (`9/10` graines, `p = 0,021`) | #77, #86, #128, #214, #232 |
| M6 | Balayages un paramètre à la fois (E3/E4) : frottement de marche, temps de relaxation `τ`, espacement `T`, vitesse sur mouillé, largeur de porte `b`, effectif `N`, adhérence jusqu'à une porte saturée, paliers géométriques sous `0,9 m` et essai *faster-is-slower* | #83, #104, #119, #136, #137, #140, #223, #226, #232 |
| M7 | Campagne finale exécutée selon le plan pré-enregistré (#221) sur les graines `1` à `10`, et confirmation indépendante sur les graines `11` à `20` (`Δ t50 = +0,44 ± 0,15 s`, `10/10` sur la référence ; `Δ t100 = +8,89 ± 0,86 s`, `10/10` et `-13 %` de débit devant la porte saturée) | #221, #227, #232 |
| M8 | Diagramme fondamental et domaine de validité : goulot E0 (`fig08`), porte saturée `0,8 m` sec contre glissant (`fig09`), anneau périodique sans goulot à densités imposées (`28` à `33 %` au-dessus de Weidmann entre `2,5` et `4 pers/m²` : une limite du modèle, pas une validation), plage ouverte `[34, 42] × [5, 15,5] m` (`100 %` sous `0,25 pers/m²`, `1,98 m/s` sur mouillé et `1,95 m/s` sur sec), et carte spatiale des accélérations écrêtées (`viscocrowd ecretage`, `fig11`) | #126, #133, #149, #203, #219, #234, #235, #237 |
| M9 | Sensibilité à la discrétisation et robustesse : `Δt/2` et `Δt/4` sur la référence (`≤ 0,20` erreur standard) et sur la porte saturée réaliste (`0,09` à `0,43` ES sur `Δ t50`, `Δ t100` et `Δ J_s`), `N` de `50` à `200`, navigation locale de Moussaïd et al. (`fig10`), auto-mouillage par égouttage, et bruit d'Ornstein–Uhlenbeck sans régulation (interruptions plus rares sur le mouillé à panique `1,5` ; aucune conclusion sur les blocages définitifs) | #84, #138, #163, #213, #232, #233, #234, #235 |

## Résultats scientifiques principaux

1. **Régime limité par l'extraction (`b > b_c ≈ 0,9–1,0 m`).** Dans la piscine de référence
   (`b = 1,2 m`, bande mouillée de `3 m`), le flux sortant du bassin plafonne à `2,74 pers/s`, la
   plage ouverte reste diluée (`< 0,25 pers/m²`) et la porte n'est pas saturée. Le carrelage
   mouillé retarde l'évacuation d'une demi-seconde (`Δ t50 = +0,47 ± 0,36 s`, confirmé à
   `+0,44 ± 0,15 s` sur les graines 11 à 20), en accord sans paramètre ajusté avec la perte
   cinématique d'une relance écrêtée au sortir de l'eau (`Δ t_rel = 0,33 s`, `Π_rel = 3,00`).
2. **Régime limité par la porte (`b = 0,8 m < b_c`) et auto-mouillage.** Lorsque le carrelage
   mouillé de référence (`a_max = 1,34 m/s²`, `Π_frein = 2,15`) atteint la file de la porte
   saturée, la porte perd **14 % de son débit** et `t100` s'allonge de **+9,54 ± 0,71 s** (`10/10`
   sur `1..10`, confirmé à `+8,89 ± 0,86 s`, `10/10` sur `11..20`). Même en partant d'une plage
   sèche hors de la bande de `3 m`, l'eau emportée par les baigneurs (`egouttage`) ne mouille que
   **5,7 %** de la salle mais reproduit intégralement ce retard (**+9,42 ± 0,64 s**, `10/10`).
3. **Séparation relance / freinage et absence d'effet tampon.** Dans la boîte `1,8 × 2,0 m` devant
   la porte saturée, `viscocrowd ecretage` mesure sur dix graines **86,9 %** de temps écrêté en
   **relance** (`47,56 ± 1,29 pers·s`) contre **13,0 %** en **freinage** (`7,10 ± 2,65 pers·s`,
   montant à `27,0 %` à `1 m/s²`), expliquant à la fois la baisse de vitesse à densité égale
   (`-20` à `-24 %` sur `fig09`) et la hausse de densité jusqu'à `3,9 pers/m²`. Aucun effet tampon
   augmentant le débit n'est observé. Entre `2` et `3,3 m/s²` (#246), le freinage écrêté croît sans
   saut et existe déjà au-dessus de `2,87 m/s²` : `Π_frein = 1` n'est pas un seuil.
4. **Correctif physique du module exploratoire de chutes (#236).** Le branchement de
   `GestionnaireChutes.mettre_a_jour` sur la vitesse désirée effectivement régulée `U_eff` élimine
   94 % des glissades parasites à l'arrêt de la campagne de novembre (`6,9` chutes au lieu de
   `115,0` sans RCOF), efface l'anomalie à `r_terre = r` et ramène la référence M7 à `4,1`–`33,8`
   chutes pour `λ_chute ∈ [0,5 ; 2,0] /s` (`Δ t100 = +1,48` à `+5,07 s`, `9` à `10/10`). Le module
   demeure désactivé par défaut faute de taux empiriques calibrés.

## Ce qui change depuis `jalon-4.2`

| PR | Contenu |
|---|---|
| #231 | Resynchronisation de `dev` après la publication de `jalon-4.2` |
| #232 | Campagne finale M7 (graines 1 à 10) et confirmation (graines 11 à 20) versées avec script de vérification |
| #233 | Passage complet du rapport sur la référence avec frottement de marche et vérification à `Δt/2` de la porte saturée réaliste (`m9-porte-saturee-2026-12-09`) |
| #234 | Zone libre paramétrable pour `diagramme-piscine`, fluctuations dynamiques d'Ornstein–Uhlenbeck (`model.fluctuations`) et diagnostic/carte des accélérations écrêtées (`observables.ecretage`, `viscocrowd ecretage`) |
| #235 | Trois campagnes 10 graines (plage libre, écrêtage devant la porte, auto-mouillage et bruit de marche) ; intégration au rapport des critères analytiques (`Π_rel`, `Π_frein`, `b_c`), de la navigation (#158) et de l'annexe A1 ; mesure des marcheurs prévenus et de `τ = 0,8 s` ; essai du bruit sur les évacuations bloquées (`bruit-arches-2026-12-22`) |
| #236 | Correctif du couplage physique de `chutes` sur `U_eff`, mode `--style rapport` de `viscocrowd ecretage` et remesure exploratoire sur 10 graines (`chutes-corrigee-2026-12-18`) |
| #237 | Mise aux normes scientifiques (§ 6 du cahier des charges) des figures 10 et 11, justification multi-échelle du RCOF, covariance de Voronoï, complétion de l'annexe A2 et nettoyage typographique du PDF compilé |
| #238 | Mise à jour de `README.md`, du registre `docs/livraisons.md`, du planning, de `make demo` (`ecretage.png`) et de ces notes de livraison `jalon-5` |
| #239 | Contrôles du dépôt : verdicts publiés recalculés, scripts de mesure et liens |
| #240 | `ecretage` refuse les archives dont la vitesse désirée ne se reconstruit pas |
| #241 | Balayage du nombre d'échelles, de 0 à 8 |
| #242 | Kendzior (2023) vérifié sur l'article : surfaces de laboratoire, ni sol de piscine ni sol sec |
| #243 | Actions GitHub épinglées par SHA et durée des jobs bornée |
| #244 | Relecture de #234 à #238 : `Π_frein` n'est plus présenté comme un critère, annexe A1 corrigée |
| #246 | Adhérences de 2 à 3,3 m/s² devant la porte saturée, graines 1 à 20 |
| #247 | Rapport ramené à 18 pages hors annexes, détails en annexes D à F |

## Validation du candidat

Mesurée les 1er et 2 janvier 2027 sous Python 3.12.10 (Windows 11), sur `dev` (`6bf7763`) réuni avec
#243, #244, #246 et #247. À confirmer sur `dev` une fois ces quatre PR fusionnées, et par les workflows GitHub Actions `CI` et `Rapport` (Ubuntu, Python 3.12, `requirements.lock.txt`).

| Contrôle | Résultat |
|---|---|
| Ruff et formatage (`ruff check .` et `ruff format --check .`) | conformes, 243 fichiers |
| Tests rapides et invariants (`pytest -m "not slow"`) | **1 355 passent** (`0` échec) |
| Tests lents (`pytest -m slow`, dont référence piscine et P6) | **12 passent** (`0` échec) |
| Validation du moteur (`viscocrowd valider-moteur`) | code retour `0`, violation paroi `3,331 × 10⁻¹⁶ m`, remontée d'énergie `0,0 J`, recouvrement `1,00 × 10⁻⁶ m` (`0/1500` non convergé) |
| Piscine de référence (`experiments/piscine.yaml`) | 100 baigneurs, inchangée au bit près depuis `jalon-4.2` (`test_reference_piscine.py`) |
| Rapport LaTeX (`report/main.tex`, `pdflatex` + `bibtex` en CI) | 18 pages hors annexes, sans référence manquante ; figures déclarées dans `experiments/manifeste.yaml` |
| Conteneur Docker (`docker build` + `make valider` + provenance SHA) | vert en CI sur chaque PR de la pile |

## Reproduire cette version

```bash
git switch --detach jalon-5
make install
make lint test valider
make test-lents
make simu                 # piscine de référence, 100 baigneurs
make campagne-finale      # rejoue le plan M7 complet avec reprise (data/finale)
make demo                 # génère les animations et cartes de soutenance (data/demo/)
docker compose run --rm viscocrowd make valider
```

## Limites connues

- **Partage additif de l'adhérence (`frottement_marche = 0,20`)** : fermeture multi-échelle à
  $\mu_{\text{m}}$ constant ; l'effet du mouillé disparaît sans ce retrait (`Δ t50 = -0,01 s`) et
  fait plus que doubler à `0,25` (`+1,22 s`).
- **Temps de relaxation commun (`τ = 0,5 s`)** : repris de Helbing et al. (2000) faute de mesure
  pieds nus sur sol mouillé ; l'effet de la bande de 3 m tombe à `Δ t50 = +0,23 s` à `τ = 0,8 s`
  (`9/10`) et n'est plus distinguable à `1,0 s`.
- **Marcheurs qui ne s'attendent pas à glisser** : prévenus, ils requièrent 16 à 33 % de frottement
  en moins (Cham et Redfern 2002, lu sur le résumé). Le retard de la référence tombe alors à
  `+0,15`–`+0,21 s`, sous le seuil de pertinence de `0,3 s`, et la perte de débit de la porte
  saturée à `5`–`9 %` ([mesure du 19 décembre](../mesures/frottement-prevenu-2026-12-19/)).
- **Étalonnage sur un seul banc sec (E0)** et **durées de franchissement non sourcées** (`4 s` au
  rebord, `2 s` à l'échelle, balayées en E4).
- **Disques durs de même rayon (`r = 0,2 m`) et population homogène** : paliers géométriques de
  débit sous `0,9 m` de largeur de porte (#223) et absence d'enfants ou de personnes âgées faute
  de loi sourcée en eau calme (#225).
- **Options hors référence (`null` par défaut)** : navigation locale (non retenue en référence car
  elle dégrade E0 ou l'anneau selon `τ_nav`, #213), égouttage, bruit d'Ornstein–Uhlenbeck, choix
  du site, temps de réaction et module de chutes (taux `λ_chute` et `λ_domino` non calibrés).
