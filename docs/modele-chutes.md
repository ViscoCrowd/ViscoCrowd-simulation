# Modèle de chute, de relevage et de contournement

**Addendum à la [spécification de conception](superpowers/specs/2026-10-06-viscocrowd-design.md)**
Statut : module désactivé par défaut (`viscocrowd.model.chutes`) ; inclusion dans le rendu validée par l'enseignant le 3 novembre 2026 ([trace](validation-sujet.md#trace-de-validation)) · mis à jour le 10 novembre 2026

**Planification : inclus dans le rendu, à calibrer.** L'enseignant a validé l'inclusion des
chutes en séance le 3 novembre ([#19](https://github.com/ViscoCrowd/ViscoCrowd-simulation/issues/19)).
Les jalons principaux ne dépendent toujours pas de ce module. Avant d'en tirer des résultats,
il reste à calibrer ses taux (§ 8) et à décider de son activation dans les campagnes ; ces
tâches sont suivies dans [#130](https://github.com/ViscoCrowd/ViscoCrowd-simulation/issues/130) et le [planning](planning/README.md#pistes-complémentaires-non-programmées).

---

**Ce qui est implémenté.** Glissade (§ 1), chute par bousculade et compression (§ 2),
état à terre et domino (§ 3), relevage (§ 4), contournement (§ 5) et observables de
cascade (§ 6). À excès donné, le taux de chute ne dépend pas de Δt pour les trois mécanismes
(glissade, domino, bousculade ; § 7). Dans une vraie évacuation, la bousculade en dépendait :
un choc ne dure qu'un pas, quel que soit Δt. Son risque est maintenant compté sur une durée
fixe par choc, `duree_bousculade` (§ 2) : il n'est plus divisé par deux quand le pas l'est, et
aucun écart n'est décelable sur 10 graines entre Δt, Δt/2 et Δt/4 (mesure du 14 novembre).
`λ_chute`, `λ_domino`,
`r_terre` et les paramètres du contournement restent des valeurs par défaut non calibrées (§ 8) ;
`λ_bousculade` vaut 0, ce qui éteint la bousculade même quand le module est actif. Aucun chiffre
obtenu avec ce module ne peut encore servir de résultat.

**Décision du 16 novembre (#130, journal).** La référence reste sans chutes. Les chutes sont
présentées dans une campagne exploratoire, qui balaie les quatre hypothèses sans source
(`docs/balayages-piscine.md`, section « Chutes ») : elles y donnent au sol mouillé son premier
effet net (t100 retardé de 6 à 25 s), mais avec des nombres de chutes qui ne sont pas
plausibles.

**Mise à jour du 18 décembre 2026 (couplage à la vitesse désirée régulée).** La revue finale du
couplage entre `scenarios/piscine.py` et `model/chutes.py` a révélé que `mettre_a_jour` recevait
la vitesse désirée nominale avant régulation d'espacement (`temps_espacement`), contournement
local et navigation (`vitesses_souhaitees`). Un baigneur arrêté dans une file (`v ≈ 0`,
`U_eff ≈ 0`) était donc évalué à chaque pas comme réclamant `2,01 / 0,5 = 4,02 m/s²`, tandis
qu'un freinage d'urgence (`v ≈ 2,01 m/s`, `U_eff → 0`) donnait une demande nulle. Une fois
branché sur `U_eff` ([`mesures/chutes-corrigee-2026-12-18/`](mesures/chutes-corrigee-2026-12-18/)),
94 % des chutes parasites du 16 novembre disparaissent sans RCOF (6,9 chutes au lieu de 115,0 au
point par défaut), l'anomalie non expliquée à `r_terre = r` s'efface, et la référence finale M7
(`frottement_marche = 0,20`) compte 4,1 à 33,8 chutes pour `λ_chute ∈ [0,5 ; 2,0] /s`
(`Δ t100 = +1,48` à `+5,07 s`, 9 à 10 graines sur 10). Les taux `λ_chute` et `λ_domino` restant
non calibrés, le module demeure désactivé par défaut.

---

## Pourquoi ce module change la nature du projet

La zone de carrelage mouillé était modélisée par une simple borne sur l'accélération disponible.
C'est correct, mais incomplet : sur un sol à faible adhérence, un piéton qui demande plus de
traction qu'il n'en dispose ne se contente pas d'accélérer moins — **il glisse et il tombe**.

Et une personne à terre n'est pas un agent ralenti : c'est un **obstacle**, qui réduit la section
utile du passage, que les autres doivent contourner, et qui peut en faire tomber d'autres. C'est
le mécanisme qui transforme une gêne locale en effondrement du débit.

Ce module est donc le chaînon qui relie physiquement la zone mouillée au goulot — c'est-à-dire
exactement ce que la problématique demande d'étudier. Sans lui, « l'inertie du carrelage
mouillé » reste une métaphore ; avec lui, elle a un mécanisme.

---

## 1. Déclenchement de la glissade

### Principe

La biomécanique du glissement repose sur le **coefficient de frottement requis** (RCOF, *required
coefficient of friction*) : la marche exige à chaque pas un rapport entre force tangentielle et
force normale. Si le sol ne peut pas le fournir, le pied part.

Nous transposons directement : l'agent glisse quand l'accélération qu'il **demande** dépasse
celle que le sol peut **fournir**.

```
a_demandée = |U - v| / τ          accélération voulue pour rejoindre la vitesse désirée
a_disponible = μ(x) · g           traction maximale offerte par le sol
```

### Calibration — valeurs transposées

μ n'est pas un paramètre inventé : ses deux valeurs viennent de seuils publiés, établis **pieds
nus** sur des surfaces **mouillées** (Kendzior, 2023, article lu en entier le 22 décembre 2026).
Les appliquer à une plage de piscine, et surtout au sol sec, est en revanche notre hypothèse.

| Conclusion de l'étude (p. 12) | DCOF mouillé | Ce que nous en faisons | `a_max = μg` |
|---|---|---|---|
| Perçu « glissant à très glissant » | ≤ 0,34 | Adhérence du carrelage mouillé : 0,34 | 3,3 m·s⁻² |
| Perçu « non glissant » | ≥ 0,60 | Adhérence du **sol sec** : 0,60 | 5,9 m·s⁻² |

Protocole : 70 sujets font quelques pas courts sur cinq surfaces posées dans un bac, avec une
main courante, au laboratoire du *National Floor Safety Institute* (NFSI). Toutes sont mouillées
par une solution à 0,1 % de laurylsulfate de sodium, donc de l'eau savonneuse. Le DCOF est mesuré
par trois tribomètres homologués par le NFSI.

| Surface | DCOF mouillé (trois appareils) | Note moyenne des sujets (10 = le plus glissant) |
|---|---|---|
| 1. Carreau émaillé mat | 0,30 à 0,34 | 5,3 |
| 2. Référence NFSI à forte adhérence | 0,60 à 0,73 | 2,0 |
| 3. Référence NFSI à faible adhérence | 0,17 à 0,19 | 3,8 |
| 4. Acier émaillé (baignoire) | 0,74 à 0,83 | 2,2 |
| 5. Carreau de grès cérame poli | 0,26 à 0,32 | 8,7 |

Ce que l'étude **ne dit pas** :

- **Rien sur le sol sec.** Les deux seuils portent sur des surfaces mouillées. Le rapport
  d'environ 2 entre nos adhérences sèche et mouillée est donc **choisi**, pas mesuré.
- **Rien sur une plage de piscine réelle.** L'article vise ces sols, mais n'en teste aucun.
- **Rien entre 0,34 et 0,60.** Ces nombres sont les mesures des surfaces 1 et 2 par l'un des
  trois appareils ; aucune surface intermédiaire n'a été essayée.
- **La perception ne suit pas toujours la mesure.** La surface 3, au DCOF le plus bas, est jugée
  moins glissante que les surfaces 1 et 5. L'article écrit que « tous » les sujets perçoivent
  comme glissantes les surfaces sous 0,34 ; les notes de son tableau 2 sont plus dispersées.

### Probabilité de chute

Glisser n'est pas tomber : on peut se rattraper. Nous proposons une probabilité croissante avec
le dépassement de traction, sur un pas de temps :

```
excès = max(0, a_demandée / a_disponible - 1)
p_chute(Δt) = 1 - exp(-λ_chute · excès · Δt)
```

La forme exponentielle garantit que **la probabilité par unité de temps ne dépend pas de Δt** :
sans cela, raffiner le pas de temps changerait le nombre de chutes, et l'étude de sensibilité à
Δt — exigée par les consignes — serait faussée. C'est un piège classique, et il mérite d'être
signalé dans le rapport.

`λ_chute` est le seul paramètre libre, à calibrer pour obtenir un taux de chute plausible.

---

## 2. Chute par bousculade

Second mécanisme, indépendant du sol : être poussé par la foule. La littérature sur les
mouvements de foule distingue explicitement ces deux voies — chute par perte d'équilibre, et
chute directe par compression (Chen et al., 2024).

Dans notre cadre à exclusion dure, la force de contact n'est pas calculée directement, mais la
**correction de projection** en tient lieu : plus un agent est comprimé, plus la projection doit
le déplacer. Nous utilisons donc la norme de la correction cumulée sur le pas comme indicateur
de compression, et déclenchons une chute au-delà d'un seuil.

C'est élégant parce que ça ne demande aucun mécanisme supplémentaire : l'information est déjà
produite par le solveur.

**Ce que l'indicateur mesure réellement** (implémentation, revue de #102) :

- *La correction du pas précédent.* La chute est évaluée en début de pas, avant la projection
  de ce pas : elle lit `|x_nouveau − x_libre| / Δt` du pas écoulé. Un agent immobile pendant ce
  pas, par exemple posé sur le bord pendant un franchissement, a une correction nulle.
- *Les murs comptent aussi.* La projection corrige les contacts entre agents, mais aussi les
  murs, le bord du bassin et les obstacles. Un agent poussé seul contre un mur peut donc
  dépasser le seuil sans foule. L'indicateur mesure une compression, pas uniquement une
  bousculade.
- *Le taux dépend de Δt (mesuré le 14 novembre, #130).* La forme `1 − exp(−λ · excès · Δt)`
  garantit l'indépendance à excès donné (test du § 7). Mais un choc ne dure qu'un pas, quel que
  soit Δt : son exposition, et donc son risque, sont proportionnels au pas (diagnostic dans
  #135). Mesure : porte de 0,8 m (saturée), bousculade
  seule active (λ = 20 /s), graines 1 à 10. À Δt = 0,01 s, 39 chutes (3,9 ± 1,6 par
  évacuation) ; à Δt = 0,005 s, 21 chutes (2,1 ± 1,0), moins sur 8 graines sur 10. Sur la
  référence (porte de 1,2 m, λ = 2 /s), elle est presque absente (3 chutes contre 1 sur
  10 graines) : la compression y dépasse rarement le seuil de 0,5 m/s. Mesures et scripts :
  `docs/mesures/chutes-dt-2026-11-14/`. Tant que l'indicateur n'est pas reformulé (par exemple
  sur une compression cumulée sur une durée fixe, et non sur un pas), aucun chiffre de
  bousculade n'est un résultat.
- *Pourquoi, et la correction (14 novembre).* Mesure sur la même porte (graine 1, Δt = 0,01 et
  0,005 s) : les épisodes au-dessus du seuil sont aussi fréquents (1,33 et 1,32 /s) et aussi
  forts (pic moyen 0,66 et 0,65 m/s) aux deux pas, mais chacun dure **exactement un pas**. Le
  risque cumulé, λ · excès · Δt, était donc proportionnel à Δt. Il est maintenant compté sur
  `duree_bousculade` (0,1 s, hypothèse) au premier pas d'un choc, puis sur Δt aux pas suivants.
  Même mesure, λ = 2 /s : **39 chutes à Δt = 0,01 s, 47 à Δt/2, 38 à Δt/4**, pour 3,9 par
  évacuation au pas de référence. Écart apparié à Δt : 0,8 ± 1,9 à Δt/2 (intervalle de
  confiance à 95 % : −0,5 à +2,1 chute par évacuation ; 5 graines en hausse, 3 en baisse) et
  −0,1 ± 2,0 à Δt/4 (−1,5 à +1,3 ; 5 et 5). Compté par pas, le taux aurait été divisé par
  deux puis par quatre : la mesure l'exclut nettement. Elle ne montre pas de tendance avec
  le pas, mais sur 10 graines elle ne peut exclure une dépendance résiduelle de quelques
  dizaines de pour cent (jusqu'à +55 % à Δt/2, ±35 % à Δt/4). Sortie : `par_choc_porte_08.txt` et `par_choc_porte_08_dt4.txt`.
- *Un seul paramètre identifiable.* Pour un choc d'un pas, le risque vaut
  `1 − exp(−λ_bousculade · excès · duree_bousculade)` : λ_bousculade et `duree_bousculade`
  n'y entrent que par leur **produit** (0,2 ici). Tant que presque tous les chocs durent un
  pas, on ne peut calibrer que ce produit, et c'est lui qui reste une hypothèse sans source.
  Balayer l'un des deux n'explore pas un second paramètre.

---

## 3. État « à terre »

Un agent tombé :

- **cesse de se diriger** vers la sortie (vitesse désirée nulle) ;
- **reste une contrainte d'exclusion**, avec un rayon augmenté `r_terre ≈ 1,5 · r` — un corps au
  sol occupe plus d'emprise au sol qu'un corps debout ;
- **se relève** après une durée tirée aléatoirement (§ 4).

### Effet domino

Les travaux sur les bousculades en escalier décrivent un **effet domino** : les chutes se
propagent de proche en proche, et les piétons déséquilibrés précèdent de peu les piétons tombés
(Chen et al., 2024). Nous le reproduisons simplement : un agent en mouvement rapide dont la
trajectoire croise un agent à terre à moins d'une distance d'arrêt a une probabilité de tomber à
son tour.

C'est le mécanisme qui peut faire basculer tout le scénario — et donc le résultat le plus
intéressant à mesurer.

---

## 4. Relevage

### Calibration — valeurs sourcées

| Population | Temps médian pour se relever |
|---|---|
| Adultes de 20 à 50 ans | **3,7 s** |
| Adultes de 60 ans et plus | **5,7 s** |

Source : Becker et al. (2016), analyse vidéo de séquences de relevage sur 14 sujets jeunes et
10 sujets âgés, avec décomposition en sept composantes de mouvement. L'écart entre les deux
groupes est significatif (p < 0,001).

Une étude par capteurs inertiels sur des chutes réelles donne une durée médiane au sol de 10,5 s
pour les chutes suivies d'un relevage réussi (Schwickert et al., 2017) — plus long que les 3,7 s
de laboratoire, ce qui est attendu : la mesure de terrain inclut l'hésitation et la
désorientation après l'impact, pas seulement le geste.

### Distribution retenue

Un temps de relevage est positif et asymétrique à droite : quelques personnes mettent beaucoup
plus longtemps que la médiane, personne ne met moins que zéro. Une **loi log-normale** est donc
le choix naturel, de médiane 3,7 s pour une population de nageurs (plutôt jeunes et valides).

Nous proposons de retenir une dispersion σ telle que le neuvième décile avoisine les 10 s, ce
qui reste cohérent avec les mesures de terrain.

**Tout tirage passe par `viscocrowd.core.rng`**, donc par la graine déclarée. C'est précisément
le genre de mécanisme stochastique qui rendrait les résultats irreproductibles s'il échappait au
contrôle de la graine — et les consignes l'exigent explicitement.

### Conséquence méthodologique

L'introduction d'aléa rend **obligatoire** le protocole multi-graines déjà prévu : au moins 10
graines par point de mesure, et des barres d'erreur sur toutes les figures. Un diagramme
fondamental tracé sur une seule réalisation ne voudrait plus rien dire.

---

## 5. Contournement

Un agent à terre est un obstacle que le champ de guidage ne connaît pas : recalculer l'équation
eikonale à chaque chute serait bien trop coûteux.

**Solution proposée** : une déviation locale. L'agent debout ajoute à sa direction désirée une
composante tangentielle qui l'écarte de l'agent à terre, d'intensité décroissante avec la
distance. Le champ global reste inchangé, le contournement est local.

C'est un compromis assumé, à documenter dans le rapport : le contournement est **réactif** et non
anticipé, donc un agent ne choisira pas un autre itinéraire en voyant un amas de personnes à
terre au loin. Pour notre question — le débit à travers un goulot, où les distances sont courtes
— cette limite est acceptable. Elle ne le serait pas pour étudier le choix de sortie.

---

## 6. Observables ajoutés

| Observable | Unité | Pourquoi |
|---|---|---|
| Taux de chute | chutes·s⁻¹ | mécanisme principal de dégradation du débit |
| Position des chutes | carte 2D | les chutes se concentrent-elles à la sortie de l'eau, sur le carrelage, ou au goulot ? |
| Nombre d'agents à terre | — | mesure directe de la réduction de section utile |
| Taille des cascades | agents | mesure de l'effet domino |
| Débit conditionné | pers·m⁻¹·s⁻¹ | diagramme fondamental avec et sans chutes |

La **carte des chutes** est sans doute la figure la plus parlante du rapport : elle montre
directement où l'enchaînement des milieux crée le danger.

---

## 7. Validation spécifique

Aux critères déjà prévus s'ajoutent :

1. **Indépendance à Δt du taux de chute** — c'est le test qui valide la forme exponentielle de la
   probabilité. Relancer à Δt/2 et Δt/4 : le taux de chute par seconde doit être stable.
   *Fait à excès donné pour les trois mécanismes* (`tests/test_chutes.py` : glissade, domino et
   bousculade, Δt = 0,02 et 0,01 s, à 10 % du taux théorique). *Dans une évacuation*, la
   bousculade ne le vérifie pas (§ 2). Elle seule est en cause, pour une raison de structure :
   la glissade et le domino lisent un état qui relaxe en τ ≫ Δt. Après un choc, `|v_d − v|`
   relaxe en τ = 0,5 s, soit 50 pas, et l'urgence du domino dépend de `v` et des distances,
   continues d'un pas à l'autre : leur exposition dure un temps physique. La bousculade lit
   la correction d'un seul pas, et un choc mou est absorbé en un pas, quel que soit Δt.
   *Mesuré en évacuation le 16 novembre* pour la glissade et le domino (référence régulée,
   λ_chute = 2 /s, graines 1 à 10) : 115,0 chutes par évacuation à Δt = 0,01 s, 108,5 à
   Δt/2. Écart apparié −6,5 ± 22,0 (p = 0,37) ; glissade +2 % (p = 0,88), domino −8 %
   (p = 0,15). Aucune dépendance décelable, mais 10 graines ne peuvent exclure un écart de
   l'ordre de 20 %.
2. **Cas limite sans chute** — en fixant μ très grand, le modèle doit redonner **exactement** les
   résultats du modèle sans chute. Un écart signale un couplage parasite.
3. **Cohérence de la distribution de relevage** — vérifier sur un grand nombre de tirages que la
   médiane empirique retrouve bien 3,7 s.
4. **Reproductibilité** — deux exécutions à même graine doivent donner des trajectoires
   identiques au bit près, malgré l'aléa.

---

## 8. Décisions (16 novembre 2026, #130)

- [x] **`λ_chute` : balayage assumé** (0,5 à 10 /s), pas de calibration. Aucun taux de chute
  observé en évacuation de piscine ne permet de le caler, et le caler sur un taux
  « plausible » reviendrait à ajuster le module pour obtenir le résultat attendu.
  `λ_domino` (1 à 16 /s) et `λ_bousculade` (0 à 10 /s) sont traités de la même façon.
- [x] **Rayon au sol `r_terre` : hypothèse assumée**, 1,5 · r par défaut, balayée de r à 2 r.
  Aucune source trouvée.
- [x] **Relevage systématique**, sans piétinement : c'est le plus simple, et cela suffit pour
  une question de débit.
- [x] **Population homogène**, médiane de relevage 3,7 s (adultes de 20 à 50 ans, Becker et
  al. 2016). La fraction de 60 ans et plus n'est pas modélisée : sa part dans une piscine
  serait une hypothèse de plus.
- [x] **Activation : la référence reste sans chutes** (`chutes: null`). Les chutes sont
  présentées dans une campagne exploratoire à part ([balayages](balayages-piscine.md),
  section « Chutes »), dont aucun chiffre n'est un résultat.

---

## Références

- Kendzior, R. J. (2023). *Assessment of Perceived and Measured Tribometer Readings in Evaluating
  Wet Barefoot Slip Resistance: A Gait-Based Approach*. Standardization: Journal of Research and
  Innovation, 2(2), 9–14. [doi:10.58831/2831-7920-2.2.9](https://doi.org/10.58831/2831-7920-2.2.9).
  **Vérifié sur la source primaire le 22 décembre 2026.**
- Chatterjee, S. et al. (2022). *Development of a Tribofidelic Human Heel Surrogate for Barefoot
  Slip Testing*. Journal of Bionic Engineering. — [Consensus](https://consensus.app/papers/details/47ae466b32a95bafad09c8dcc1f48180/)
- Beschorner, K. E. et al. (2022). *Validating the ability of a portable shoe-floor friction
  testing device, NextSTEPS, to predict human slips*. Applied Ergonomics. — [Consensus](https://consensus.app/papers/details/724bf8cc881d5f9b8edfb60b38c4ea93/)
- Becker, C. et al. (2016). *Model development to study strategies of younger and older adults
  getting up from the floor*. Aging Clinical and Experimental Research. — [Consensus](https://consensus.app/papers/details/2b202c77428a5ca8a7bbc75db14a3cf4/)
- Schwickert, L. et al. (2017). *Reading from the Black Box: What Sensors Tell Us about Resting
  and Recovery after Real-World Falls*. Gerontology. — [Consensus](https://consensus.app/papers/details/942c4dc4d5835b77b5b61f5f07449917/)
- Chen, C. et al. (2024). *An extended model for crowded evacuation considering stampede on
  inclined staircases*. Simulation Modelling Practice and Theory. — [Consensus](https://consensus.app/papers/details/6c809b383ee5534ebd552fc47b460414/)
- Chen, C. et al. (2023). *An extended model for crowd evacuation considering crowding and
  stampede damage under the internal crushing*. Physica A. — [Consensus](https://consensus.app/papers/details/03bfe04eccbb53159f9459f985c39754/)
- Guo, C. et al. (2024). *An evacuation model considering pedestrian crowding and stampede under
  terrorist attacks*. Reliability Engineering & System Safety. — [Consensus](https://consensus.app/papers/details/e3f2bce0982158c089981e5e76852d6a/)

> ⚠️ **Sauf mention contraire, ces références doivent être vérifiées sur la source primaire**
> avant d'être citées dans le rapport. Les métadonnées ci-dessus viennent d'un moteur de recherche académique : elles
> servent à retrouver les articles, pas à les remplacer. Les consignes exigent que vous puissiez
> justifier chaque affirmation du rendu.
