# Journal des décisions

Les décisions de modélisation un peu structurantes, les options écartées, et les pistes qui
n'ont pas abouti.

> Les consignes précisent que les pistes explorées sans succès **font partie du travail et que
> leur analyse est valorisée**. Une impasse documentée en octobre est une section de rapport en
> décembre ; la même impasse oubliée n'est rien.

Format : une entrée par décision, la plus récente en haut.

---

## 2027-01-01 — Π_frein = 1 n'est pas un seuil : adhérences de 2 à 3,3 m/s² devant la porte saturée

**Contexte.** Le § 2 du rapport annonçait que la régulation sature sous
$a^* = U/(2T) = 2{,}87\text{ m/s}^2$. Shaleena a relevé dans #244 qu'aucun calcul n'existait entre
2 et $3{,}3\text{ m/s}^2$.

**Mesure** ([`docs/mesures/adherence-intermediaire-2027-01-01/`](mesures/adherence-intermediaire-2027-01-01/README.md),
prévisions écrites avant le calcul, graines 1 à 20) :
- le freinage écrêté ne s'annule pas au-dessus de $a^*$ et ne saute pas en dessous : 0,05, 0,13,
  0,21, 0,40, 0,85 puis $1{,}65\text{ pers}\cdot\text{s}$ de 3,3 à $2\text{ m/s}^2$ ;
- $\Delta t_{100}$ croît sans saut, et la relance porte 90 % ou plus de l'écrêtage de 2 à
  $3\text{ m/s}^2$ ;
- l'effet n'est net sur les deux lots de graines qu'à partir de $2\text{ m/s}^2$.

**Conclusion.** L'idée d'un seuil en $\Pi_{\text{frein}}$ est abandonnée. La décélération demandée
vaut au plus $U/\tau = 4{,}02\text{ m/s}^2$ : relance et freinage peuvent être écrêtés dès que
$a_{\max} < U/\tau$, soit $\Pi_{\text{rel}} > 1$. $\Pi_{\text{frein}}$ reste un ordre de grandeur
du freinage nécessaire, pas un critère. La référence et ses chiffres ne changent pas.

## 2026-12-18 — Mesure directe des accélérations écrêtées, auto-mouillage de la porte et bruit dynamique

**Statut.** Proposition documentée et mesurée sur dix graines (`modifications_locales: false`,
commit `9f32297`). La référence `experiments/piscine.yaml` et les chiffres M7 sont **inchangés au
bit près** (`tests/test_reference_piscine.py`).

### 1. Séparation directe relance / freinage / virage (`observables.ecretage`, `viz.ecretage`)

**Contexte.** Les § 6.3, § 6.4 et § 7 du rapport laissaient en suspens la séparation quantitative
entre la relance écrêtée (qui abaisse la vitesse moyenne à densité donnée) et le freinage écrêté
(qui empêche de tenir l'espacement $T$ et densifie la file).

**Mesure** (`docs/mesures/ecretage-file-porte-2026-12-18/`, graines 1 à 10, violation paroi
$\le 1{,}78 \times 10^{-15}\text{ m}$) :
- Dans la zone de $1{,}8 \times 2{,}0\text{ m}$ devant la porte saturée de $0{,}8\text{ m}$, le
  témoin sec et la bande mouillée de $3\text{ m}$ donnent **$0{,}00\text{ pers}\cdot\text{s}$**
  d'écrêtage.
- Avec le carrelage mouillé de référence jusqu'à la porte ($a_{\max,\text{eff}} = 1{,}34\text{ m/s}^2$,
  $\Pi_{\text{rel}} = 3{,}00$, $\Pi_{\text{frein}} = 2{,}14$), on mesure **$47{,}56 \pm 1{,}29\text{ pers}\cdot\text{s}$
  de relance ($86{,}9\,\%$)**, **$7{,}10 \pm 2{,}65\text{ pers}\cdot\text{s}$ de freinage ($13{,}0\,\%$)**
  et **$0{,}04\text{ pers}\cdot\text{s}$ de virage ($0{,}1\,\%$)**.
- Sur plage très glissante ($a_{\max} = 1{,}0\text{ m/s}^2$, RCOF $= 0$, configuration de la figure 9),
  la relance monte à **$52{,}28 \pm 2{,}75\text{ pers}\cdot\text{s}$ ($71{,}9\,\%$)** et le freinage
  triple à **$19{,}64 \pm 5{,}23\text{ pers}\cdot\text{s}$ ($27{,}0\,\%$)**.

**Conclusion.** Les deux mécanismes coexistent et sont désormais chiffrés : la **relance domine à
87 %** la perte de débit à l'adhérence de référence, tandis que le **freinage saturé** croît vite
quand l'adhérence chute sous $1{,}34\text{ m/s}^2$, expliquant la compression de la file jusqu'à
$3{,}9\text{ pers/m}^2$.

### 2. Auto-mouillage progressif devant la porte saturée (`egouttage` + porte $0{,}8\text{ m}$)

**Contexte.** Mouiller statiquement toute la plage sur $20\text{ m}$ (`largeur_mouillee = 20`)
pouvait sembler un cas d'école pessimiste. On teste le scénario où seule la bande de $3\text{ m}$
autour du bassin est initialement mouillée, mais où les baigneurs s'égouttent en marchant
(`volume = 0,4 L`, `duree = 30 s`, `pas = 0,1 m`, `seuil = 0,05` puis `0,15 L/m²`, paramètres de
`experiments/demo/trainee-plage.yaml`).

**Mesure** (`docs/mesures/auto-mouillage-et-deblocage-2026-12-18/`, graines 1 à 10 appariées au
témoin sec) :
- Sans égouttage (`statique_3m`) : $\Delta t_{50} = +0{,}29 \pm 0{,}31\text{ s}$ (8/10),
  $\Delta t_{100} = +0{,}48 \pm 0{,}47\text{ s}$ (8/10, non détecté).
- Avec égouttage (`seuil = 0,05 L/m²`) : seulement **$5{,}7\,\%$** de la plage sèche devient
  mouillée (les deux couloirs de marche et la zone d'attente devant la porte), mais
  $\Delta t_{50} = +4{,}09 \pm 0{,}47\text{ s}$ (**10/10**, $p = 0{,}002$) et
  $\Delta t_{100} = +9{,}42 \pm 0{,}64\text{ s}$ (**10/10**, $p = 0{,}002$), reproduisant à
  $0{,}12\text{ s}$ près la plage entièrement mouillée sur $20\text{ m}$ ($+9{,}54 \pm 0{,}71\text{ s}$).
  Le flux à la porte baisse en cours d'évacuation de $1{,}58\text{ pers/s}$ (première moitié) à
  $1{,}47\text{ pers/s}$ (seconde moitié).
- Tripler le seuil de film d'eau (`seuil = 0,15 L/m²`, $4{,}3\,\%$ de plage mouillée) donne le
  même résultat : $\Delta t_{50} = +4{,}08 \pm 0{,}17\text{ s}$ (**10/10**) et
  $\Delta t_{100} = +9{,}71 \pm 0{,}66\text{ s}$ (**10/10**).

**Conclusion.** Il n'est pas nécessaire que toute la plage soit inondée d'avance : le ruissellement
des premiers évacués le long des trajectoires convergentes suffit à mouiller les abords de la
porte saturée et à déclencher intégralement la pénalité inertielle. Les paramètres d'égouttage
restant non sourcés, ce résultat est présenté comme étude de mécanisme, hors référence.

### 3. Fluctuations dynamiques d'Ornstein-Uhlenbeck (`model.fluctuations`, flux RNG 4)

**Décision.** Ajout de l'option `bruit_marche: {amplitude, correlation, borne_sigma}` (`None` par
défaut), discrétisée par la formule exacte de Gillespie (1996), avec écrêtage radial déterministe à
`borne_sigma * amplitude` préservant le garde-fou $\Delta t \, v_{\max} \le r / 5$. Sans la borne,
la variance stationnaire vaut $\sigma_\xi^2$ quel que soit $\Delta t$ ; avec la borne par défaut
($3\sigma$), elle est plus basse de 3,5 à 4,2 %. Sans régulation à porte de $0{,}8\text{ m}$ et
panique $1{,}5$, $\sigma_\xi = 0{,}20\text{ m/s}$ réduit la queue de bouchons $P(\Delta > 1\text{ s})$ de $3{,}64\,\%$ à $1{,}21\,\%$ sur le mouillé (et le plus long
intervalle moyen de $1{,}82$ à $1{,}24\text{ s}$).

**Correction du 22 décembre** (`docs/mesures/bruit-arches-2026-12-22/`). La baisse à panique $1{,}5$
est détectée graine par graine sur le mouillé (9/9, $p = 0{,}004$), pas sur le sec (6/8). Nous
avions aussi écrit que le bruit débloquait des arches figées de 11,5 à 57,7 s : c'est **faux**. Ces
interruptions sont apparues *avec* le bruit, et les mêmes graines passaient sans lui. À panique 1,
5 évacuations sur 20 se bloquent sans bruit et 0 sur 40 avec, mais cinq paires discordantes ne
permettent pas de conclure (8 au moins, critère 1 du § 3). Les graines bloquées ne sont pas celles
de #226 : à code identique, macOS et Windows divergent après 22 à 38 s. Sans régulation, on ne cite
donc plus un blocage graine par graine. Avec la régulation,
20 évacuations refaites sur les deux systèmes diffèrent de 0,04 s au plus, et leur écart
mouillé − sec de 0,01 s au plus.

### 4. Écoulement libre sur la plage ouverte (M8, #124)

**Mesure** (`docs/mesures/diagramme-plage-libre-2026-12-18/`, zone `x ∈ [34 ; 42] m`,
`y ∈ [5 ; 15,5] m`, à $6\text{ m}$ de la porte, graines 1 à 10) : l'extraction répartie plafonnant
les arrivées à $2{,}74\text{ pers/s}$, $100\,\%$ des instants de la référence restent sous
$0{,}25\text{ pers/m}^2$, à $1{,}98\text{ m/s}$ sur le mouillé et $1{,}95\text{ m/s}$ sur le sec
($98$ et $97\,\%$ de $U$).
Hors de la file de la porte, le carrelage mouillé ne ralentit pas la marche établie.

---

## 2026-12-08 — Population hétérogène : pas de source suffisante, la limite est écrite (#194)

**Statut.** Recherche bibliographique, sans code. La population reste homogène ; la limite
est écrite au § 7.2 du rapport.

**Question** (#194, piste D4) : peut-on donner aux enfants et aux nageurs faibles un rayon, une
vitesse dans l'eau, une vitesse sur la plage et une durée de franchissement **sourcés** ? La
règle fixée dans l'issue : si rien n'est trouvé, pas de PR de code.

**Ce qui a été trouvé.**

| Paramètre | Source | Ce qu'elle donne | Pourquoi elle ne suffit pas |
|---|---|---|---|
| Vitesse dans l'eau, adultes | Bernardini et al. (2020), d'après `shirvani2021these` | V = a M^b en eau calme, 0,2 à 0,7 m, classes 21–28, 29–36 et 37–44 ans (entrée du 25 octobre) | Ni enfants ni plus de 44 ans |
| Vitesse dans l'eau, enfants | Chen et al. (2012), *IJERPH* 9, 2057 ; texte lu (MDPI) | 10 élèves de 8 à 12 ans (1,25 à 1,55 m), 0,20 à 0,60 m d'eau, **courant** de 0 à 0,77 m/s : 0,56 à 1,23 m/s | Eau courante, 10 sujets, une mesure par condition, aucune loi ajustée ; les jeunes adultes du même essai (0,30 à 1,00 m/s) marchaient dans des courants plus forts (jusqu'à 1,41 m/s), on ne peut donc pas comparer les deux groupes : rien à transposer à une piscine |
| Vitesse dans l'eau, personnes âgées | Lee, Hong et Lee (2019), *IJDRR* 39, 101198 ; **résumé seul** | 32 jeunes équipés de simulateurs de vieillissement, 10 à 50 cm d'eau, marche et course, une régression | Sujets simulés, et ni les vitesses ni la régression ne sont accessibles |
| Encombrement des enfants | Li et al. (2021), *Sci. Rep.* 11, 5096 ; texte lu en partie (PMC) | 40 enfants de 3 à 5 ans, 1,11 ± 0,08 m | La largeur d'épaules est dans une annexe non lue : non vérifiée |
| Durée de franchissement par âge | — | Rien | Les durées des adultes n'ont déjà pas de source (§ 7.2) |

**Décision.** Ne pas coder de population hétérogène : chaque catégorie aurait au moins un
paramètre sans source, et deux (la vitesse des enfants dans une eau calme, le franchissement)
n'en ont aucune. Le rapport (§ 7.2, « La population est homogène ») le dit en citant
`bernardini2020`, `shirvani2021these`, `chen2012` et `lee2019`. Si une source arrive, le
crochet `facteur_individuel` de `pas_libre_milieux` (#163, #186) donne déjà une vitesse par
agent.

---

## 2026-12-08 — Le choix du site estime le trajet avec la vitesse de la profondeur (#202)

**Statut.** Correction d'une option désactivée dans la référence. Aucun chiffre publié ne change.

**Contexte.** Relecture de #188, point 3 de #202 : avec `profondeur` (#186), le nageur avance à
v_eau (d / 0,7)^−0,38 et le champ eikonal de l'eau en tient compte, mais `couts_sites`
estimait encore le trajet jusqu'à chaque site à vitesse uniforme.

**Décision.** Brancher le coût sur la profondeur plutôt que l'écrire comme limite. Le trajet
vaut |x − attente_k| / v_eau multiplié par la moyenne de 1 / f le long du segment, calculée par
Simpson à cinq points (écart à l'intégrale exacte : 5,5e-5 en relatif sur la pente la plus forte
acceptée). Sans profondeur, ou à 0,7 m partout, le coût et la simulation sont identiques au bit
près.

**Mesure** (bassin de #186, 1,0 → 0,7 m, choix local, graines 1 à 10 ;
[`mesures/choix-site-profondeur-2026-12-08/`](mesures/choix-site-profondeur-2026-12-08/)) :
Δt100 = +0,01 ± 0,32 s, même signe sur 6 graines sur 10 ; part des échelles inchangée (5,5 %).
Les choix changent (aucune graine aux mêmes sites), pas l'évacuation : deux sites à portée
(3 m) ne diffèrent que de 0,04 m de profondeur au plus.

---

## 2026-12-01 — Le frottement de marche aussi sur l'anneau (M8, #201)

**Statut.** Alignement de configuration, sans changement des chiffres publiés.

**Contexte.** Depuis #214, E0 et la piscine retirent 0,20 g de l'adhérence des sols de marche.
L'anneau de M8 reprenait les paramètres de marche de E0, mais il gardait l'adhérence entière.
La campagne de S10 aurait donc comparé à Weidmann un banc qui n'avait pas la marche de la
référence.

**Mesure** ([`mesures/frottement-anneau-2026-12-01/`](mesures/frottement-anneau-2026-12-01/),
script écrit avant le calcul) : sans et avec frottement, mêmes graines 1 à 10. Sur la
référence de M8 (N = 19 à 339) et sur les trois variantes de #167, **les 250 simulations sont
identiques au bit près**. Partir arrêté demande au plus 2,68 m/s², ou 3,72 m/s² pour le plus
rapide avec la dispersion, toujours sous le plafond réduit de 3,94 m/s². Une sonde hors
protocole avec la navigation donne 11 cas identiques sur 12. Le dernier s'écarte de
−0,004 m/s, sept fois moins que l'écart-type entre graines.

**Décision.** `frottement_marche: 0.20` dans `anneau.yaml`, appliqué au plafond du pas libre
comme dans `goulot.py`. Le test du bilan de navigation du 17 novembre garde l'adhérence entière
(`frottement_marche: None`), puisqu'il rejoue un calcul d'avant #201.

---

## 2026-11-30 — Retirer de l'adhérence le frottement consommé par la marche (#201)

**Statut.** Adoptée le 1er décembre 2026 : proposée par Shaleena, soutenue par Lenny
dans #201, acceptée par Hamza à la relecture de #214. C'est **le seul changement de la référence
avant la campagne finale de S10** (avis de Lenny) : la marche reste celle de T, et la
navigation devient un test de robustesse (#158).

**Contexte.** Le mouillé ne différait du sec que par a_max = μ g, et ce plafond ne freinait que
0,5 % des pas des baigneurs sur la bande mouillée, environ un dixième de seconde chacun (#163,
mesure du 19 novembre). Le modèle comparait l'accélération du corps au frottement disponible,
comme si marcher droit à vitesse constante n'en consommait pas. Or chaque pas demande déjà
environ 0,20 de frottement (Beschorner et al. 2016 : 0,207 ± 0,027 ; NIOSH, Cham 2009 : 0,19 à
1,46 m/s ; Vidal et al. 2017 : 0,24 en course pieds nus à 3,5 m/s, sans différence avec les
chaussures).

**Décision.** `frottement_marche: 0.20` dans `piscine.yaml` et `goulot.yaml`. Sur les
sols de marche (mouillé et sec), l'accélération disponible pour manœuvrer devient
`acceleration_max − RCOF g` : 1,34 m/s² sur le mouillé, 3,94 m/s² sur le sec. L'eau est
inchangée. Le budget additif (la marche et la manœuvre se partagent la traction du sol) est
notre hypothèse ; les valeurs sont sourcées. La vitesse souhaitée du mouillé reste celle du sec :
prévenus d'un sol glissant, les gens ne ralentissent pas, ils changent de cadence (NIOSH).

**Mesure** (`docs/mesures/frottement-marche-2026-11-30/`) : E0 inchangé au bit près sur 150
points, donc l'étalonnage de T tient ; mouillé − sec sur la référence, Δt50 = +0,47 ± 0,36 s
(9/10), identique à Δt/2 (+0,47 s). Le carrelage mouillé ordinaire a désormais un effet détecté,
pertinent et indépendant du pas. À RCOF = 0,25 (borne haute, course), +1,22 s.

**Conséquences.** La référence figée (#175) est régénérée : à 20 baigneurs, t50 passe de 21,80 à
22,13 s et t100 de 30,03 à 30,95 s. Les campagnes de S10 (M7, M9) se feront sur cette référence.
Les adhérences de 1 et 2 m/s² de #137 et #172 encadrent maintenant le cas réaliste (1,34 m/s²),
au lieu de représenter des « sols savonneux ».

**Rejouer les anciennes campagnes.** Les adhérences balayées par #137 et #172 (1 et 2 m/s²)
étaient l'adhérence disponible pour manœuvrer. Avec la référence actuelle, une adhérence du sol
sous 0,20 g (1,96 m/s²) ne laisse plus aucune marge et est refusée. Pour les rejouer à
l'identique : `--fixer frottement_marche=0`, qui redonne les trajectoires d'avant au bit près.
Les configurations de démonstration et de variantes, qui ne déclarent pas la clé, sont
inchangées.

**Options écartées.**
- *Ralentir la marche sur le mouillé* : non soutenu par les sources (les gens prévenus ne
  ralentissent pas).
- *Interpoler le RCOF selon la vitesse* (0,21 à 2 m/s) : une hypothèse de plus pour un gain de
  0,01 ; 0,25 est balayé comme borne haute.
- *Appliquer la loi de glissade de Beschorner* : elle donne 160 à 430 glissades par évacuation
  si on l'applique à l'accélération voulue. Chantier séparé (#130) ; le module de chutes garde
  pour l'instant l'adhérence entière du sol.

---

## 2026-11-24 — Navigation comme référence : les deux conditions de Lenny échouent (#158)

**Statut.** Mesure, sans changement du modèle. Décision à prendre dans #158 (Hamza).

**Contexte.** Avant d'adopter la navigation de Moussaïd et al. (2011) à τ = 0,20 s comme
modèle de référence, Lenny demandait deux vérifications : l'anneau à ce τ, contre Weidmann ;
et l'effet du mouillé du prototype de #201 à Δt/2.

**Mesures** (graines 1 à 10 ; [`mesures/navigation-2026-11-24/`](mesures/navigation-2026-11-24/) ;
détail dans [`navigation.md`](navigation.md), § « Les deux conditions de Lenny ») :
- **Anneau** : l'écart à Weidmann passe de +23 à +67 % (τ = 0,5 s) à **+47 à +206 %**
  au-delà de 1,5 pers/m², contre +28 à +33 % pour la référence sur la branche congestionnée.
- **Mouillé à Δt/2** : avec la référence, Δ = mouillé − sec ne bouge pas (t50 +0,469 →
  +0,474 s). Avec la navigation, **Δt100 passe de +0,72 s (10/10) à −0,01 s (7/10)**, et
  Δt90 de +1,66 à +0,54 s. Le critère 2 du § 3 n'est pas rempli.

**Lecture.** Le τ qui valide E0 éloigne l'anneau de Weidmann, et l'effet du mouillé obtenu
avec la navigation dépend en partie du pas de temps. Pour une étude dont la comparaison
principale est le mouillé, la navigation ne peut pas servir de référence.

**Proposition** (celle de Lenny dans #158) : garder T comme référence ; la navigation à
τ = 0,20 s sert de test de robustesse, avec une sous-section au § 6 du rapport (figure
avant/après, ces deux limites).

---

## 2026-11-20 — Débit par paliers aux goulots étroits : E0 aussi (#198)

**Statut.** Mesure, sans changement du modèle. Une limite à écrire au § 6 du rapport.

**Contexte.** Dans la piscine, le débit de la porte saturée reste à 1,79 pers/s de 0,75 à
0,82 m, passe à 1,92 pers/s à 0,85 et 0,88 m, et la porte ne sature plus à 0,90 m (mesure de
Shaleena dans #198). Piste : des disques durs ne passent que par files entières. E0 n'avait été
mesuré qu'au pas de 0,1 m, trop large pour le voir.

**Mesure** (E0 de référence, `experiments/goulot.yaml`, N = 60, T = 0,35 s, graines 1 à 10 ;
commit `d4d3fb1`, qui écrit la question et le critère avant le calcul ; 90 simulations, 53 s ;
[`mesures/e0-paliers-2026-11-20/`](mesures/e0-paliers-2026-11-20/)). Q = J_s · b, en pers/s :

| b (m) | 0,75 | 0,78 | 0,80 | 0,82 | 0,85 | 0,88 | 0,90 | 0,95 | 1,00 |
|---|---|---|---|---|---|---|---|---|---|
| Q (pers/s) | 1,262 | 1,261 | 1,331 | 1,341 | 1,379 | 1,401 | 1,678 | 1,727 | 1,968 |
| J_s (pers/(m·s)) | 1,68 | 1,62 | 1,66 | 1,64 | 1,62 | 1,59 | 1,86 | 1,82 | 1,97 |

Écarts-types entre graines de 0,005 à 0,08 pers/s ; 90 écoulements sur 90. Entre largeurs
voisines, trois paliers (moins de 2 % d'écart) : 0,75 → 0,78, 0,80 → 0,82 et 0,85 → 0,88 m.
Le dernier est plutôt presque plat : +1,6 %, avec un écart apparié de +0,022 ± 0,009 pers/s
(erreur standard), donc pas nul, mais sous le seuil fixé avant le calcul.
Trois sauts, chacun plus de deux fois la hausse relative de largeur et plus de deux erreurs
standard de l'écart apparié : +5,6 % de 0,78 à 0,80 m, **+19,8 % de 0,88 à 0,90 m** et +14,0 %
de 0,95 à 1,00 m. **Selon le critère fixé avant le calcul, E0 montre la même quantification que
la porte de la piscine.**

**Lecture.** Sous 1 m, le débit d'un goulot avance par paliers, et presque pas avec la largeur
entre deux seuils. Dans un palier, J_s = Q / b baisse donc quand la largeur augmente (de 1,68 à
0,75 m à 1,59 à 0,88 m). La cause n'est établie que pour le premier saut : 0,80 m, c'est deux
diamètres de 0,40 m, deux disques de front. Ceux de 0,90 et 1,00 m restent inexpliqués (il en
faudrait 1,20 m pour trois de front) ; des arrangements en quinconce sont possibles, mais on ne
les a pas regardés. Seyfried mesure au contraire un débit qui croît continûment : son résumé
cite d'autres données qui suggèrent une croissance par paliers, mais conclut « The data show a
linear growth of the flow with the width » (Seyfried et al. 2009, arXiv physics/0702004).
Les paliers sont donc un effet de nos disques durs de rayon identique, pas un comportement des
piétons qu'il mesure. Les seuils ne sont pas tout à fait les mêmes dans E0
(parois droites, goulot de 2,8 m) et à la porte de la piscine (montants arrondis) : ils tiennent
à la forme de l'entrée, pas seulement au diamètre de 0,40 m.

**Conséquences.**
- **Validation E0 (#141).** Le protocole compare le modèle à Seyfried à 0,8, 0,9, 1,0, 1,1 et
  1,2 m. Or 0,80 et 0,90 m tombent juste après un saut. À 0,88 m, le modèle donne
  1,59 pers/(m·s), contre 1,81 pour Seyfried interpolé linéairement entre 0,8 et 0,9 m
  (N = 60), largeur qu'il n'a pas mesurée, mais conformément à la croissance linéaire qu'il
  conclut : 12 % en dessous, alors que l'écart moyen aux largeurs du protocole vaut 2,8 %. L'accord publié reste
  juste aux largeurs mesurées par Seyfried, mais il ne se généralise pas entre elles.
- **Rapport (§ 6, limites).** Avec des disques durs de rayon identique, le débit d'un goulot
  étroit avance par paliers, contrairement à Seyfried. Sous 1 m environ, J_s = débit / largeur n'a de sens qu'aux largeurs mesurées.
- **Piscine.** L'effet inertiel n'en dépend pas : Δt100 vaut de +13,5 à +14,3 s, 10/10, pour
  toute porte de 0,75 à 0,88 m (#198).

**Limites.** Un seul effectif (N = 60) et une seule régulation (T = 0,35 s). Un rayon dispersé
(`dispersion_rayon`) devrait lisser les seuils ; c'est à vérifier avant de l'écrire.

---

## 2026-11-18 — Temps de réaction à l'alarme, facultatif (feuille de route, D1)

**Statut.** Proposition de Hamza, à valider en relecture. Option désactivée par défaut
(`reaction` absent ou `null`) : la référence, E1/E2 et les balayages ne changent pas.

**Contexte.** Tous les baigneurs partent à t = 0. Dans une vraie évacuation, chacun met un
temps à entendre l'alarme, comprendre et décider (temps de « pre-mouvement »). Étaler les
départs désynchronise les arrivées à la porte : on peut ainsi tester si l'effet inertiel
dépend de la synchronisation des arrivées. Ce n'est pas l'hypothèse « tampon » de la
problématique, où ce sont l'extraction répartie et la traversée du mouillé qui étalent les
arrivées. Limite : le tirage ne dépend pas de la position du baigneur.

**Décision proposée.** `reaction: {mediane: s, dispersion: -}` dans `piscine.yaml`. Chaque
agent tire un instant t_i = exp(log(mediane) + dispersion · Z), Z ~ N(0, 1), sur son propre
flux de tirage (3) : les positions initiales, les chutes et la navigation ne changent pas.
Tant que t < t_i, sa direction est nulle (il reste sur place, ou freine sous a_max), il ne
saisit aucun site, et il ne compte pas comme « immobile » pour la règle de déblocage (#127) :
attendre l'alarme n'est pas être bloqué.

**Hypothèses.** La loi log-normale est la forme habituelle des temps de pré-mouvement
(ISO/TR 16738 ; Purser et Bensilum, 2001, *Safety Science* 38) : **à vérifier sur les
originaux** avant de citer. Aucune valeur n'existe pour une piscine : mediane et dispersion
sont à balayer, sans conclusion avant.

**Mesure** (graine du YAML, 100 baigneurs, référence régulée, dispersion 0,5) :

| Médiane (s) | Réactions (s) | t50 mouillé / sec (s) | t100 mouillé / sec (s) |
|---|---|---|---|
| sans | — | 31,55 / 31,54 | 53,66 / 53,52 |
| 1 | 0,3 à 3,3 | 32,44 / 32,43 | 54,53 / 54,53 |
| 5 | 1,4 à 16,3 | 35,19 / 35,15 | 56,30 / 56,44 |
| 10 | 2,8 à 32,6 | 39,44 / 39,42 | 59,90 / 59,88 |

Une médiane de 10 s ne retarde t100 que de 6,2 s : la porte absorbe une partie de
l'étalement. À la référence, l'écart mouillé − sec reste nul, comme sans réaction. Une graine,
un contrôle de fonctionnement : l'effet de la synchronisation se mesure à porte saturée, dans une
campagne à part (graines 1 à 10, médianes 1 à 20 s).

---

## 2026-11-18 — Choisir son site de sortie selon la file, et maître-nageur (D3, D5)

**Statut.** Proposition de Hamza, à valider en relecture. Option désactivée par défaut
(`choix_site` absent ou `null`) : la référence ne change pas.

**Contexte.** Le champ eikonal de l'eau est statique : il ignore la file devant un site
occupé. Un vrai nageur près du bord voit la file devant l'échelle et va au rebord libre
d'à côté. C'est le cœur de l'« extraction répartie » de la problématique.

**Décision proposée.** `choix_site: {portee: 3, periode: 1, marge: 1, mode: local}`. Toutes
les `periode` secondes, chaque nageur estime, pour les sites à moins de `portee` mètres, le
temps jusqu'à la porte : trajet à la vitesse de l'eau, attente (fin du franchissement en
cours, plus la durée de franchissement de chaque nageur qui vise déjà ce site et en est plus
près que lui, voir le correctif du 20 novembre), puis le
franchissement et la plage. Il nage droit vers le meilleur, et n'en change que si le gain
dépasse `marge` secondes, sinon il oscillerait entre deux sites voisins. En mode
`coordonne` (D5), un maître-nageur voit tout le bassin et répartit les nageurs du plus
avancé au moins avancé, chacun vers le site le moins coûteux compte tenu des envois
précédents. **Aucune source ne décrit ce comportement** : `portee`, `periode` et `marge`
sont des hypothèses, et le mode coordonné un scénario illustratif.

**Mesure** (graines 1 à 10, référence mouillée, 100 baigneurs) :

| Variante | t100 (s) | Sorties par les échelles | Δt100 apparié (s) | Graines en baisse |
|---|---|---|---|---|
| Sans choix (référence) | 51,28 ± 1,87 | 23,7 % | — | — |
| Choix local | 50,88 ± 1,60 | 6,0 % | −0,40 ± 1,01 | 7/10 |
| Maître-nageur | 49,44 ± 1,15 | 4,7 % | −1,84 ± 1,78 | 8/10 |

Quand ils voient la file, les nageurs délaissent les échelles (4 fois moins de sorties par
elles) pour le rebord, plus lent mais libre, et l'évacuation tend à raccourcir. Selon
`criteres-acceptation.md` (§ 3), ni l'un ni l'autre n'est un effet détecté (2 et 3 graines
contraires) : une indication, à confirmer sur les graines 11 à 20 si le groupe retient
l'option.

**Correctif du 20 novembre (#202, revues de #188).** La première version comptait dans la
file d'un site **tous** les nageurs qui le visaient, y compris ceux plus loin que le nageur qui
choisit : le plus proche d'une échelle surestimait son attente. Il ne compte plus que la file
devant lui (`files_devant`). Remesuré sur les mêmes graines, aux commits `1cb8457` (avant) et
`d25ad1f` (après), question et critère écrits avant le calcul
([`mesures/choix-site-file-devant-2026-11-20/`](mesures/choix-site-file-devant-2026-11-20/)) :

| Choix local | t100 (s) | Sorties par les échelles |
|---|---|---|
| Ancienne règle (toute la file) | 50,88 ± 1,60 | 6,0 % |
| File devant soi | 50,66 ± 1,56 | 6,0 % |

Écart apparié −0,22 ± 0,81 s (écart-type), 7 graines sur 10 en baisse : **pas d'effet**
selon le critère fixé (9 sur 10). La part des échelles ne bouge pas (de 4 à 8 sorties sur 100
selon la graine, au lieu de 4 à 9). La prédiction des relectures, qui attendaient un retour vers
les échelles, ne se vérifie donc pas : les nageurs ne délaissent pas les échelles parce qu'ils
comptent les autres en trop. Par rapport à l'évacuation sans choix du site, Δt100 vaut
désormais −0,62 ± 0,96 s (écart-type), 7 graines sur 10 en baisse : toujours une
indication, pas un effet.

---

## 2026-11-18 — Profondeur variable du bassin, facultative (feuille de route, D2)

**Statut.** Proposition de Hamza, à valider en relecture. Option désactivée par défaut
(`profondeur` absent ou `null`) : la référence ne change pas.

**Contexte.** Le bassin a une profondeur unique, 0,7 m, d'où la vitesse dans l'eau de
0,69 m/s (V = 0,53 M^(−0,19), M = d²/2, d'après `shirvani2020`, entrée du 25 octobre). Un
vrai bassin a un petit et un grand bain : on marche plus vite là où l'eau est basse.

**Décision proposée.** `profondeur: {gauche: m, droite: m}`, linéaire en x d'un bord du
bassin à l'autre. Dans l'eau, la vitesse souhaitée est multipliée par (d / 0,7)^(−0,38), la
loi de la référence ramenée à sa valeur de 0,7 m. Le champ de guidage de l'eau utilise la
même vitesse locale : un nageur préfère traverser là où l'eau est basse. Le crochet
`facteur_individuel` de `pas_libre_milieux` porte la même signature que dans #163.

**Domaine.** Bernardini et al. (2020), d'après `shirvani2021these`, ont mesuré en eau calme
de 0,2 à 0,7 m. Le code accepte 0,2 à 1,0 m pour représenter un petit bain ; **au-delà de
0,7 m, c'est une extrapolation**. Plus profond, on nage, et la loi ne s'applique plus.

**Mesure** (graines 1 à 10, référence mouillée, bassin de 1,0 m à gauche à 0,7 m côté
porte) : t50 = 31,37 ± 0,48 s contre 31,43 ± 0,52 s ; écart apparié Δt50 = −0,05 ± 0,28 s
(6 graines sur 10 positives), Δt100 = +0,15 ± 0,67 s (5 sur 10). **Aucun effet décelable** :
la porte limite l'évacuation, et les nageurs du côté profond, loin de la porte, sortent de
toute façon parmi les derniers. Une profondeur uniforme de 0,7 m redonne la référence au bit
près.

---

## 2026-11-17 — Navigation locale par heuristiques visuelles (#158)

**Statut.** Module livré, facultatif (`navigation: null` dans la référence). Son activation
dans la référence est proposée par Shaleena et reste à décider par le groupe dans #158.

**Contexte.** Les baigneurs marchaient en file indienne contre le bord du bassin, puis en
deux lignes parfaites vers la porte : 93 % des positions de plage le long du bassin au
plus près possible, un flux de 6 cm d'épaisseur. Deux causes : le champ eikonal donne à
tous le même plus court chemin, qui longe le bassin, et rien n'en écartait un agent
(vitesses identiques, aucune anticipation des autres).

**Décision.** Ajouter la navigation locale de Moussaïd, Helbing et Theraulaz (2011),
vérifiée sur l'original : chaque baigneur de la plage choisit, dans son champ de vision,
la direction qui le rapproche le plus de la porte compte tenu de la place libre, puis
règle sa vitesse sur la distance au premier obstacle. Chacun a sa propre vitesse souhaitée
(coefficient de variation de 0,15, celui de l'article), nageurs compris. Le champ
eikonal reste la destination, et la projection l'exclusion. Les nageurs ne naviguent pas.

**Mesure** (graines 1 à 10, commit `0cb0490`, `docs/navigation.md`) : 9 % des positions
contre le bord au lieu de 93 %, un flux de 0,77 m d'épaisseur au lieu de 6 cm, et t100
avancé de 4,1 ± 1,7 s (10 graines sur 10). Le gain vient des heuristiques : sans
dispersion des vitesses, t100 avance de 6,3 s, et la dispersion en reprend 2,2 (10/10
chacun, revue de #163). Ni le pas de temps ni les paramètres de la fig. 3 de l'article
(45°, 8 m) ne changent rien de décelable. L'écart mouillé − sec sur t100 (+0,84 s,
8 graines sur 10) n'est pas une détection au sens des critères (p = 0,11).

**Validation, sans réglage.** Sur E0, la navigation figeait d'abord la foule devant les
goulots étroits : deux voisins s'attendaient l'un l'autre. Seuls les agents plus avancés
vers la sortie comptent désormais dans la seconde heuristique, comme pour la régulation T ;
288 simulations sur 300 s'écoulent. Mais le débit reste de 16 à 38 % sous Seyfried avec
τ = 0,5 s (1 à 25 % avec τ = 0,35 s). Sur l'anneau, la vitesse baisse progressivement
avec la densité, comme chez Weidmann, mais 23 à 67 % trop vite au-dessus de 1,5 pers/m²
(10 graines, code versé dans `scenarios/anneau.py` après la fusion de #149).

**Options écartées.**
- *Un bruit sur la direction.* Il casse les lignes, mais c'est un artifice statistique,
  pas un comportement : il ne dit pas pourquoi les gens s'écartent.
- *Une marge de confort imposée au bord du bassin.* Elle décale la file sans l'élargir, et
  aucune source ne fixe sa valeur.
- *Un guidage qui tient compte de la densité (Hughes, 2002).* Il est plus lourd, et il
  répond surtout au choix du côté du bassin, pas à la marche en file. On le garde pour plus
  tard.

**Ce qu'il resterait à faire pour l'activer.** Décider si l'on accepte l'écart à Seyfried
ou si l'on règle τ sur E0, comme on a réglé T. Puis refaire E1/E2, les balayages, les
diagrammes et la campagne des chutes, et reprendre les § 2, 5 et 6 du rapport.

## 2026-11-17 — Traînée d'eau des baigneurs sur la plage, facultative

**Statut.** Proposition de Lenny, à valider par le groupe. Désactivée par défaut
(`egouttage` absent ou `null`) : la référence, E1/E2 et les balayages ne changent pas.

**Idée.** Un baigneur qui sort de l'eau ruisselle et mouille la plage derrière lui. Une
trace seule ne rend pas le carrelage glissant ; là où beaucoup de trajets se superposent,
si. La bande mouillée fixe de 3 m autour du bassin ne représente pas ce mécanisme, alors
qu'il porte l'eau exactement là où la foule converge : vers la porte.

**Modèle (`model/egouttage.py`).** Chaque baigneur de la plage dépose sur la case sous lui
`volume / duree · exp(−(t − t_sortie) / duree) · dt` litres ; l'intégrale vaut `volume`.
Une case sèche devient MOUILLE quand son film dépasse `seuil` (L/m², soit mm). La carte des
milieux étant relue à chaque pas, l'adhérence, la vitesse et les glissades du module de
chutes s'appliquent sur la traînée sans autre changement. L'eau ne sèche pas (l'évacuation
dure une minute). Le guidage reste statique : les agents ne contournent pas la traînée.

```yaml
  egouttage:
    volume: 0.4    # L emportés par un baigneur (hypothèse)
    duree: 30.0    # s, constante d'égouttage (hypothèse)
    seuil: 0.05    # L/m², film à partir duquel le carrelage est mouillé (hypothèse)
    pas: 0.1       # m, côté d'une case (au plus rayon / 2)
```

**Mesures (remesurées le 19 novembre, après le dépôt sur l'empreinte du baigneur, cases de
0,1 m ; 100 agents, référence par ailleurs inchangée).**

| Graine | Chutes | t50 sans → avec traînée | t100 sans → avec | Chutes sans → avec | Plage mouillée |
|---|---|---|---|---|---|
| 20262027 | non | 31,55 → 31,55 s | 53,66 → 53,66 s | – | 4,5 % |
| 20262028 | non | 31,14 → 31,14 s | 54,31 → 54,31 s | – | 4,0 % |
| 20262029 | non | 31,62 → 31,62 s | 49,26 → 49,26 s | – | 5,8 % |
| 20262027 | oui (`{}`) | 32,62 → 58,82 s | 69,64 → 99,60 s | 174 → 525 | 9,6 % |
| 20262028 | oui | 31,09 → 34,22 s | 57,78 → 62,58 s | 89 → 134 | 6,5 % |
| 20262029 | oui | 31,54 → 45,75 s | 55,69 → 77,43 s | 81 → 299 | 8,8 % |

Aucune sortie des murs (au plus 7·10⁻¹⁵ m).

**Lecture.** Sans chutes, la traînée mouille 4 à 6 % de la plage, sur les deux files qui
mènent à la porte, et ne change rien à l'évacuation : comme pour la bande fixe, le mouillé
n'agit que là où l'on freine ou tourne. Avec les chutes par défaut, elle multiplie les
glissades et retarde fortement l'évacuation. **Ces chiffres ne mesurent que les taux par
défaut, non calibrés (#130) : à ne citer nulle part avant la calibration.** Un baigneur seul
ne mouille aucune case de plage sèche (test), quelle que soit la grille.

**Correctif du 19 novembre (revue de #165).** Le premier dépôt mettait tout le volume d'un
pas sur la case sous le centre : le film laissé par un passage valait q / (v · pas) et
dépendait donc de la taille des cases (0,027 L/m² à 0,25 m, 0,053 à 0,125 m), si bien que la
propriété « un seul baigneur ne mouille rien » tenait au choix de la grille. Le dépôt est
maintenant réparti sur l'empreinte du baigneur (les cases dont le centre est à moins de r) :
le film vaut environ 2 q / (π r v) ≈ 0,021 L/m², à 10 % près entre 0,1 et 0,05 m. La
configuration refuse des cases de plus de r / 2, pour lesquelles l'empreinte ne contient que
une ou deux cases.

**Limites.** Les trois valeurs physiques sont des hypothèses sans source ; il faut les
balayer avant toute conclusion. Les chutes elles-mêmes ne sont pas calibrées (#130).

---

## 2026-11-16 — Chutes : référence sans chutes, campagne exploratoire à part (#130)

**Statut.** Décision proposée par Shaleena, à valider en relecture de la PR. Elle reprend la
proposition de Lenny du 14 novembre (entrée plus bas), complétée par la mesure.

**Contexte.** L'enseignant a validé l'inclusion des chutes dans le rendu (C1, 3 novembre),
pas leurs valeurs. Aucun des quatre paramètres libres du module n'a de source primaire :
`lambda_chute`, `lambda_domino`, `lambda_bousculade` (seul compte son produit avec
`duree_bousculade`, #135) et `facteur_rayon_terre`. Il n'existe pas non plus de taux de chute
observé pendant une évacuation de piscine sur lequel les caler.

**Décision.**
1. **La référence reste sans chutes** (`chutes: null` dans `experiments/piscine.yaml`).
   E1/E2, les balayages E3/E4 et les conclusions principales du rapport en restent là.
2. **Les chutes sont présentées dans une campagne exploratoire à part.** Elle balaie les
   quatre paramètres comme des hypothèses, un à la fois, avec le témoin sec habituel, qui
   garde les mêmes chutes. `lambda_domino`, `lambda_bousculade` et `facteur_rayon_terre`
   deviennent balayables comme `lambda_chute`, et chaque évacuation compte ses chutes par
   cause.
3. **Les valeurs par défaut ne changent pas** (λ_chute = 2 /s, λ_domino = 4 /s,
   λ_bousculade = 0, r_terre = 1,5 r) : ce sont des points de départ, pas des valeurs
   calibrées.
4. **Relevage systématique**, sans piétinement : c'est le plus simple, et cela suffit pour
   une question de débit.
5. **Population homogène** de nageurs, médiane de relevage 3,7 s (Becker et al. 2016,
   adultes de 20 à 50 ans). La fraction de 60 ans et plus n'est pas modélisée.

**Mesure** (16 novembre, Windows, graines 1 à 10, référence régulée, mouillé et témoin sec ;
`docs/balayages-piscine.md`, section « Chutes » ; bilans dans
`docs/mesures/chutes-exploratoire-2026-11-16/`) :

| Hypothèse (les autres par défaut) | Chutes par évacuation, mouillé | Δ t100 (s) | Graines plus lentes |
|---|---|---|---|
| λ_chute = 0,5 → 10 /s | 57 → 252 | +7,0 → +24,8 | 10/10 |
| λ_domino = 1 → 16 /s | 63 → 175 | +6,1 → +17,8 | 9 à 10/10 |
| λ_bousculade = 0 → 10 /s | 115 → 129 (témoin : 0 → 37) | +12,0 → +11,7 | 9 à 10/10 |
| r_terre = 1 → 2 r | 124, 115, 125 | +21,0, +12,0, +11,5 | 10/10 |

- **Le module donne le premier effet net du sol mouillé** : t100 recule de 6 à 25 s selon les
  hypothèses, sur 9 ou 10 graines sur 10. Sans bousculade, le témoin sec ne tombe jamais :
  5,9 m/s² n'est pas dépassé. Les glissades partent de la bande mouillée, et le domino les
  propage.
- **Le domino domine** : aux valeurs par défaut, 85 des 115 chutes, soit près de trois chutes
  par glissade.
- **Les nombres ne sont pas plausibles.** 115 chutes pour 100 baigneurs, c'est plus d'une
  chute par personne ; même à λ_chute = 0,5 /s, il y en a 57. C'est pourquoi aucun de ces
  chiffres n'est un résultat : la campagne montre un sens et une sensibilité, pas une
  amplitude.
- **r_terre n'est pas monotone.** À r_terre = r, il y a deux fois plus de glissades (68
  contre 30) et le plus grand retard. Ce n'est pas expliqué, et ce n'est pas mesuré plus
  avant.
- **La bousculade ne dépend pas du sol.** Elle apparaît aussi sur le témoin sec, par
  compression devant la porte, et Δ ne croît pas avec elle.
- **Pas de dépendance décelable au pas de temps dans une évacuation**, glissade et domino
  actifs (Δt = 0,01 et 0,005 s, mêmes graines) : 115,0 et 108,5 chutes par évacuation,
  écart apparié −6,5 ± 22,0 (IC 95 % : −22 à +9 ; p = 0,37 par permutation exacte) ;
  glissade +2 % (p = 0,88), domino −8 % (p = 0,15). Sur 10 graines, une dépendance de
  l'ordre de 20 % ne peut pas être exclue.

**Options écartées.**
- *Activer les chutes dans la référence.* Tous les résultats dépendraient alors de taux sans
  source, dont la mesure montre qu'ils fixent l'amplitude de l'effet.
- *Caler λ_chute sur un taux « plausible ».* Sans observation de référence, ce serait
  ajuster le module pour obtenir le résultat attendu (déjà écarté le 14 novembre).
- *Population hétérogène.* La seule source donne 5,7 s pour les 60 ans et plus, mais rien
  sur leur part dans une piscine ; ce serait une hypothèse de plus.

---

## 2026-11-14 — Compter le risque de bousculade par choc, et non par pas (#130)

**Contexte.** L'entrée suivante montre que la bousculade dépend de Δt dans une évacuation.
Diagnostic : à Δt = 0,01 et 0,005 s, les épisodes de compression au-dessus du seuil sont aussi
fréquents (1,33 et 1,32 /s, porte de 0,8 m, graine 1) et aussi forts (0,66 et 0,65 m/s), mais
chacun ne dure qu'**un pas**. Le risque λ · excès · Δt était donc proportionnel au pas.

**Décision proposée.** Au premier pas d'un choc, le risque est compté sur une durée physique
fixe, `duree_bousculade` (0,1 s, hypothèse) ; aux pas suivants d'un même choc, sur Δt. Un choc
d'un pas a ainsi le même risque à Δt et à Δt/2, et une compression qui dure garde un taux par
seconde. `λ_bousculade` reste à 0 par défaut : rien ne change dans la référence.

**Mesure** (porte de 0,8 m, bousculade seule, λ = 2 /s, graines 1 à 10) : 39 chutes à
Δt = 0,01 s, 47 à Δt/2 et 38 à Δt/4. Écart apparié à Δt : 0,8 ± 1,9 par évacuation à Δt/2
(IC à 95 % : −0,5 à +2,1 ; 5 en hausse, 3 en baisse), −0,1 ± 2,0 à Δt/4 (−1,5 à +1,3 ; 5 et 5).
Avant : 39 contre 21, en baisse sur 8 graines sur 10. Le taux n'est donc plus divisé par le
pas, sans tendance sur trois pas ; 10 graines ne bornent la dépendance résiduelle qu'à
quelques dizaines de pour cent (jusqu'à +55 % à Δt/2, ±35 % à Δt/4).

**Un seul paramètre.** Pour un choc d'un pas, λ_bousculade et `duree_bousculade` n'entrent que
par leur produit (0,2 ici) : c'est lui qu'il faudrait calibrer. Le point 2 de l'entrée suivante
devient donc : `λ_bousculade` reste à 0 tant que λ_bousculade · `duree_bousculade` n'a pas de
source.

*Écarté : une compression cumulée sur une fenêtre glissante.* Elle demande une durée de
fenêtre, tout aussi arbitraire, et un historique par agent, pour le même effet sur des chocs
d'un pas.

---

## 2026-11-14 — Taux de chute et pas de temps : la bousculade en dépend (#130)

**Statut.** Mesure, et proposition de Lenny pour la décision de #130, à valider par le groupe.

**Contexte.** #130 demande de calibrer le module de chutes et de décider de son activation
avant la campagne finale. L'un de ses critères : le taux de chute ne dépend pas de Δt, pour
chaque mécanisme activé. Ce n'était vérifié que pour la glissade.

**Mesure.**
- *À excès donné*, les trois mécanismes vérifient l'indépendance à Δt (`tests/test_chutes.py`,
  Δt = 0,02 et 0,01 s, 50 graines) : glissade 6,0 /s, domino 1,2 /s (urgence 0,3), bousculade
  2,0 /s (vitesse de compression fixée à 1 m/s), chacun à 10 % du taux théorique.
- *Dans une évacuation*, la bousculade n'est pas indépendante de Δt : un choc ne dure qu'un
  pas, quel que soit Δt, et son risque λ · excès · Δt est donc proportionnel au pas (diagnostic :
  #135). Porte de 0,8 m, bousculade seule active
  (λ = 20 /s), graines 1 à 10 : 39 chutes à Δt = 0,01 s, 21 à Δt = 0,005 s, moins sur
  8 graines sur 10. Sur la référence (1,2 m, λ = 2 /s), elle est presque absente (3 contre 1).

**Proposition pour #130.**
1. Garder le module **désactivé** dans les campagnes de référence et dans les conclusions du
   rapport : aucun de ses taux n'a de source, et la bousculade dépend du pas de temps.
2. Garder `λ_bousculade` à 0 tant que l'indicateur n'est pas reformulé sur une durée physique
   (compression cumulée sur un temps fixe, par exemple) au lieu d'un pas.
3. Présenter la glissade et le domino, si on les montre, comme un **balayage exploratoire** de
   `λ_chute` (déjà outillé, #104), avec un témoin sec qui garde les mêmes chutes.

*Écarté : calibrer λ_chute sur un taux « plausible » sans source.* Ce serait ajuster le module
pour obtenir un résultat attendu.

---

## 2026-11-14 — Débloquer un nageur immobile près d'un site libre (#127)

**Statut.** Proposition de Lenny, à valider en relecture.

**Contexte.** Sans régulation, à 200 baigneurs et a_max de l'eau à 1,6 m/s², la graine 4
ne finit pas son évacuation : 13 baigneurs restent dans l'eau jusqu'aux 180 s. Diagnostic
du 14 novembre : ils sont **immobiles** (déplacement nul sur les 10 dernières secondes), en
réseau serré sous l'échelle du haut. Le point d'attente de l'échelle, en (25,5 ; 16,3) m, est
libre, mais les quatre nageurs les plus proches en sont tous à 0,40 m, un diamètre, au-delà de
la portée de 0,25 m. Les deux du dessous poussent vers ce trou par symétrie et se bloquent
l'un l'autre. C'est le blocage mutuel qui avait fixé la portée (docstring du scénario), un rang
plus loin. Avec a_max de l'eau à 1,67 (depuis #128), la graine 4 passe, mais par chance.

**Décision proposée.** Une règle facultative, `deblocage` dans `piscine.yaml` : un nageur
immobile (moins de 1 mm/s) depuis 2 s, à moins de 0,65 m (un diamètre plus la portée, à bout
de bras) du point d'attente d'un site **libre**, le saisit. Elle ne sert qu'après
l'attribution ordinaire : tant qu'aucun nageur n'est bloqué, elle ne change rien, au bit près.

**Mesure** (14 novembre, macOS arm64, graines 1 à 10, mouillé et témoin sec, 160 évacuations) :

| Cas | Évacuations incomplètes | Déblocages | Sorties identiques au bit près |
|---|---|---|---|
| Sans régulation, 200 baigneurs, a_max eau 1,6 | 0 (2 avant) | 6 | — (c'est la correction) |
| Sans régulation, 200 baigneurs, a_max eau 1,67 | 0 | 0 | — |
| Référence régulée | 0 | 1 | oui |
| Porte de 0,8 m, régulée | 0 | 0 | oui |
| 200 baigneurs, régulée | 0 | 5 | non |

- **La règle trouve aussi de petits blocages dans les cas régulés.** Sur la référence (témoin
  sec, graine 8), un nageur restait immobile **7 s** à 0,269 m d'un site de rebord libre ; il le
  saisit au bout de 2 s, mais sa réintroduction sur la plage attend de toute façon que le point
  d'arrivée se libère, et les sorties ne changent pas.
- **À 200 baigneurs régulés, l'effet est minime** : t50 et t90 identiques dans 4 cas sur 5,
  t100 avancé de 0,48 s (sec, graine 4) et de 0,75 s (mouillé, graine 8), inchangé ailleurs.

**Pourquoi l'activer par défaut, alors que la référence ne se bloque plus.** Avec a_max de
l'eau à 1,67 m/s² (`piscine.yaml` depuis #128), le blocage de #127 ne se produit plus, même
sans régulation : 0 évacuation incomplète et 0 déblocage. La règle protège surtout les
**balayages** qui s'écartent de la référence : l'adhérence dans l'eau (#119 la balaie, et
toute valeur autour de 1,6 m/s² retombe sur l'arche de #127) et les populations sans
régulation. C'est ce qui justifie d'ajouter trois hypothèses sans source. L'autre option,
`deblocage: null` dans le YAML et activation seulement dans les balayages concernés, est
écartée : un modèle qui change selon la campagne serait plus dur à défendre.

**Effet sur les résultats publiés** (relance du 14 novembre, commit `7a96db1`, graines 1 à
10, `docs/mesures/deblocage-2026-11-14/`, avec un contrôle sans la règle sur la même machine).
La règle ne change aucune évacuation du balayage de largeur de porte, et 10 des 80 du balayage
de population : au plus 0,006 s sur t100, sauf deux à N = 200 (−0,49 et −0,76 s). Dans
`tab:e4-population`, seule la ligne N = 200 bouge : t100 passe de 84,78 ± 1,52 à
84,73 ± 1,61 s et Δ t50 est positif sur 7 graines au lieu de 8. Le contrôle montre aussi que
macOS et Windows ne donnent pas les mêmes résultats au bit près (16 évacuations sur 160, au
plus 0,024 s sur t100), sans effet aux arrondis des tableaux.

*Écarté : agrandir la portée.* Elle doit rester sous la moitié du pas des sites de rebord, et
tous les résultats changeraient, E1/E2 compris. *Écarté : un bruit sur la direction des
nageurs.* Au goulot E0, il ne cassait pas les arches (entrée E0).

**Limites.** Le délai (2 s), la portée (0,65 m) et le seuil d'immobilité (1 mm/s) sont des
hypothèses sans source. Le nageur débloqué est placé sur le bord comme les autres, depuis un
peu plus loin.

---

## 2026-11-13 — Arrondir les montants de la porte de la piscine (#85)

**Contexte.** Les balayages M6 du 2 novembre bouchaient la porte en arches statiques
(8 graines sur 10 à 0,8 m). Shaleena en avait identifié la cause probable : la plage était
projetée sur l'union de l'emprise réduite d'un rayon et du couloir de la porte réduit d'un
rayon. Cette union est plus stricte que l'ensemble admissible exact près des montants. Elle
y laisse un angle vif, alors que les centres admissibles s'arrêtent sur un arc de rayon r
autour du coin du mur. C'est la construction de la première géométrie du goulot E0, qui s'y
bouchait sur toutes les graines jusqu'à ce que ses coins soient arrondis.

**Décision.** La plage reprend la géométrie du goulot (`geometry/bande.py`) : centres
ramenés dans la boîte emprise + couloir, puis hors des deux pans du mur de droite
(`Piscine.montants`), des `ObstacleRectangle` dont `repousser` arrondit exactement les
coins. Le guidage marque ses nœuds libres avec la même projection et suit donc le même
ensemble.

**Mesure** (commandes de l'issue : `largeur_porte` 0,8 et 1,0 m, puis 200 baigneurs, facteur
1,5, graines 1 à 10, mouillé et témoin sec, soit 60 évacuations par ligne ; 13 novembre,
Windows, une graine par processus) :

| Géométrie | Régulation (T) | Bouchées à 0,8 m (mouillé / sec) | à 1,0 m | à 200 baigneurs |
|---|---|---|---|---|
| `dev`, coins vifs | aucune | 8 / 7 sur 10 | 2 / 0 (graines 2 et 7) | 1 / 1 (graine 4) |
| montants arrondis | aucune | 0 / 0 | 0 / 0 | 1 / 1 (graine 4) |
| `dev`, coins vifs | 0,35 s | 0 / 0 | 0 / 0 | 0 / 0 |
| montants arrondis | 0,35 s | 0 / 0 | 0 / 0 | 0 / 0 |

- Sans régulation, `dev` reproduit **à l'identique** les bouchages de l'issue, jusqu'au nombre
  de baigneurs restés (65, 56, 59… à 0,8 m ; 23 et 27 à 1,0 m). Avec les montants arrondis,
  plus aucun bouchage à la porte.
- **Le bouchage à 200 baigneurs (graine 4) n'est pas celui de la porte.** Il subsiste avec les
  montants arrondis, et les 13 (mouillé) et 14 (sec) baigneurs restés sont tous encore
  **dans l'eau**, groupés en (25,5 ; 15,8) m, juste sous l'échelle du haut, en (25,5 ; 16,5) m.
  Ils y restent jusqu'à la fin des 180 s : c'est un blocage devant un site de franchissement, et
  non à la porte. Il n'apparaît que sans régulation et il est suivi dans #127.
- **La régulation masquait le défaut.** Activée depuis le 10 novembre (#116), elle garde un
  jeu derrière le meneur : les agents n'atteignent presque jamais l'angle des montants, et
  les deux géométries donnent alors des moyennes quasi identiques (t100 à 0,8 m : 70,34 s
  sur `dev`, 70,26 s corrigé ; à 1,0 m et à 200 baigneurs, identiques à 0,01 s près). La
  correction reste nécessaire : sans elle, tout réglage qui rapproche les agents, T plus
  court ou régulation coupée, refait apparaître des arches qui ne sont pas un comportement
  de foule.

*Écarté : laisser la géométrie en l'état puisque la référence régulée ne se bouche plus.*
Le défaut resterait caché dans chaque balayage qui touche à T, et l'ensemble admissible ne
serait pas celui que la spec définit.

**Conséquences.** E1/E2 et les balayages de porte et de population sont refaits avec la porte
arrondie dans #128, empilée sur cette PR.

---

## 2026-11-10 — Consigner l'accord de l'enseignant du 3 novembre (C1, #19)

**Contexte.** L'issue #19 suivait trois questions de cadrage : l'usage de SciPy pour la densité
de Voronoï, le dimensionnement du sujet et l'inclusion des chutes. Lenny l'a close le
3 novembre pendant la séance, sans compte rendu. Les documents présentaient encore ces
réponses comme attendues : le module de chutes restait « à décider », et Voronoï « à
confirmer ».

**Ce qui est consigné.** D'après le compte rendu de Shaleena, O. Pantz a validé l'ensemble
oralement, en séance, le mardi 3 novembre 2026, sans réserve rapportée :
1. *SciPy pour Voronoï* : la densité de Voronoï de #53 est retenue. Le repli par comptage n'est
   plus nécessaire.
2. *Dimensionnement* : le sujet est tenable à trois, chutes comprises.
3. *Chutes* : le module (#78, #82, #102) fait partie du rendu.

**Ce qui ne change pas.** Le module de chutes reste désactivé par défaut (`chutes: null`).
`lambda_chute`, `lambda_domino` et `facteur_rayon_terre` restent des valeurs par défaut non
calibrées ; `lambda_bousculade` vaut 0, ce qui éteint la bousculade même quand le module est
actif. La validation porte sur l'inclusion, pas sur les valeurs : aucun chiffre obtenu avec ce
module n'est un résultat avant sa calibration. Calibrer ces taux et décider de l'activation des
chutes dans les campagnes sont suivis dans #130.

**Mise à jour.** [Fiche de cadrage](validation-sujet.md#trace-de-validation), tâches C1 et M1
et pistes de chutes du [planning](planning/README.md), [modèle de chutes](modele-chutes.md),
README, [registre des livraisons](livraisons.md), [repères de soutenance](repères-soutenance.md)
et messages du balayage de `lambda_chute`.

---

## 2026-11-10 — Activer la régulation vitesse–espacement dans la piscine (#57)

**Statut.** Validée par le groupe le 10 novembre 2026 : proposition de Lenny, approuvée
par [Shaleena](https://github.com/ViscoCrowd/ViscoCrowd-simulation/pull/116#pullrequestreview-5840087596)
et [Hamza](https://github.com/ViscoCrowd/ViscoCrowd-simulation/pull/116#pullrequestreview-5840139159)
dans #116, fusionnée le même jour. Les trois réponses ci-dessous sont acceptées.
`temps_espacement: null` permet toujours de reproduire le modèle sans régulation
et les mesures du 6 novembre.

**Contexte.** #57 posait trois questions au groupe : garder la règle de Tordeux et al. (2016),
garder T = 0,35 s, l'appliquer aussi dans l'eau. Les relectures de #58 et de #100 avaient
accepté la règle comme proposition expérimentale, sans trancher l'activation. #100 l'avait
branchée sur la piscine, avec un meneur cherché seulement du même côté du bord du bassin,
mais désactivée par défaut. Il manquait la mesure sur la piscine elle-même.

**Mesure.** Balayage E4 de T sur la configuration de référence (graines 1 à 10, les mêmes
que E1/E2, porte de 1,2 m, 100 baigneurs, facteur 1,5 ; `docs/balayages-piscine.md`) :

| T (s) | t100 mouillé (s) | Débit mouillé (pers/(m·s)) | Non sortis |
|---|---|---|---|
| sans (`temps_espacement: null`) | 41,20 ± 3,06 | 3,20 ± 0,45 | 0 |
| 0,25 | 47,44 ± 2,31 | 2,56 ± 0,17 | 0 |
| 0,35 | 51,83 ± 1,68 | 2,25 ± 0,10 | 0 |
| 0,5 | 57,77 ± 1,78 | 1,94 ± 0,07 | 0 |

**Décision.** Activer T = 0,35 s dans `experiments/piscine.yaml`, dans l'eau comme
sur la plage. Réponses aux trois questions de #57 :

1. *La règle* : oui. Sans elle, le débit à la porte vaut 3,20 pers/(m·s), 2,6 fois le
   maximum de Weidmann (1,225), pour la même raison qu'en E0 : rien ne fait ralentir un
   agent avant le contact.
2. *T = 0,35 s* : oui, c'est la valeur étalonnée sur E0 (#58), sans nouveau réglage sur la
   piscine. Choisir T sur la piscine reviendrait à ajuster le modèle sur la mesure qu'on veut
   ensuite interpréter.
3. *Dans l'eau* : oui. T décrit le comportement d'une personne qui suit quelqu'un, pas le sol
   (proposition de Hamza dans #57). Le cloisonnement de #100 empêche de suivre quelqu'un à
   travers le bord du bassin.

**Conséquence : E1/E2 refaits** (graines 1 à 10, `comparer-piscine`, 1 min 59 s sous macOS
arm64). Le rapport (§ 6.2 et 6.4) est mis à jour.

| | t50 (s) | t90 (s) | t100 (s) | Débit (pers/(m·s)) |
|---|---|---|---|---|
| E1 sec | 31,41 ± 0,54 | 45,40 ± 0,65 | 51,95 ± 1,91 | 2,24 ± 0,11 |
| E2 mouillé | 31,42 ± 0,53 | 45,41 ± 0,71 | 51,83 ± 1,68 | 2,25 ± 0,10 |
| Δ apparié | 0,01 ± 0,02 | 0,01 ± 0,09 | −0,12 ± 0,42 | 0,01 ± 0,02 |

Aucune arche à la porte sur les 60 évacuations du balayage ni sur les 20 de E1/E2, malgré
les coins vifs de #85. L'effet du sol mouillé reste de l'ordre du centième de seconde.

**Options écartées.**
- *Garder la régulation désactivée.* Aucune campagne n'était à refaire, mais toutes les
  conclusions sur la porte auraient reposé sur un débit 2,6 fois trop élevé.
- *T = 0,5 s*, qui rapproche davantage le débit du repère (1,94). Ce serait un réglage fait
  sur la piscine, sans mesure de référence pour la justifier.
- *Activer seulement sur la plage.* Rien ne justifie qu'un nageur ne ralentisse pas derrière
  un autre nageur ; ça créerait aussi deux comportements à défendre.

**Limite.** Avec la régulation, le débit (2,24) reste au-dessus de la mesure de Seyfried à
1,2 m (1,97) et de E0 régulé (1,84 sur 10 graines). Le facteur de panique en explique une
partie : E0 relancé au facteur 1,5 avec T = 0,35 s donne 2,04 ± 0,05 (b = 1,2 m, graines 1
à 10, mesure du 10 novembre, suggérée par Hamza en revue). Avec V = min(v0, jeu/T), le
facteur ne change la vitesse que si le jeu au meneur dépasse T × 1,34 ≈ 0,47 m. Le reste,
de 2,04 à 2,24, n'est pas expliqué ; pistes non mesurées : la géométrie de la porte
(1 m de profondeur, coins vifs de #85) et l'arrivée de la foule par la plage.

---

## 2026-11-07 — Clôture de l'issue #11 : repère analytique N / (J w) et état absorbant

**Contexte.** L'issue #11 (« État de sortie par agent : distinguer franchissement et évacuation définitive ») restait ouverte pour deux motifs :
1. Valider collectivement le passage à l'état absorbant (livré au moteur dans la PR #55 et validé par contrôle croisé dans la PR #81).
2. Confronter les temps d'évacuation mesurés au repère analytique d'ingénierie $T_{\text{repère}} = N / (J \cdot w)$ sur le goulot et la piscine.

**Décision.**
1. L'état absorbant est formellement acté : dès qu'un agent franchit la ligne de porte orientée, son état passe à `SORTI`, il est soustrait du solveur d'exclusion et du guidage eikonal, et ses coordonnées sont fixées au point extérieur. Le contrôle croisé automatique (`tests/test_piscine_scenario.py`) garantit l'équivalence exacte des effectifs avec l'observable rétrospective `sorties_definitives` et un écart temporel maximal inférieur au pas physique $\Delta t \le 0{,}01\text{ s}$.
2. Confrontation au repère, avec $J = J_{\max} = 1{,}225\text{ pers}\cdot\text{m}^{-1}\cdot\text{s}^{-1}$, le débit spécifique maximal de Weidmann (1993, p. 63-64), vérifié sur l'original (#12, #51, `observables/weidmann.py`). L'issue #11 citait $1{,}3$ (fourchette 1,2 à 1,4) sans source : cette valeur n'est pas reprise.
   - **Goulot E0 ($N = 60$, $w = 1{,}2\text{ m}$)** : $T_{\text{repère}} = 60 / (1{,}225 \times 1{,}2) \approx 40{,}8\text{ s}$. Sans régulation, le modèle évacue en $\approx 10{,}1\text{ s}$ ($J_s \approx 4{,}96$). Avec la régulation vitesse-espacement ($T = 0{,}35\text{ s}$), la vidange demande $\approx 27{,}3\text{ s}$ ($J_s \approx 1{,}83$), proche de Seyfried et al. (2009) ($25{,}4\text{ s}$, $J_s \approx 1{,}97$).
   - **Piscine E1 ($N = 100$, $w = 1{,}2\text{ m}$, facteur de panique 1,5)** : $T_{\text{repère}} = 100 / (1{,}225 \times 1{,}2) \approx 68{,}0\text{ s}$. Sur 10 graines, l'intervalle de décharge vaut $\Delta t_{\text{flux}} = 26{,}5 \pm 3{,}5\text{ s}$ ($J_s = 3{,}20 \pm 0{,}47$) et la première sortie a lieu à $14{,}7 \pm 0{,}5\text{ s}$. Une porte écoulant au débit du repère porterait l'évacuation à $\approx 14{,}7 + 68{,}0 = 82{,}7\text{ s}$, contre $t_{100} = 41{,}23 \pm 3{,}47\text{ s}$ simulé. Mesure du 7 novembre, mêmes graines que E1 (t100 identique au tableau du rapport).
   - Le repère, qui décrit un écoulement libre et non un goulot saturé, reste au-dessus des deux mesures. Sur E0, la régulation comble à peu près la moitié de l'écart au repère (17,2 s sur 30,7 s) et retrouve la mesure de Seyfried ; le reste tient au repère lui-même. Sur la piscine, la part due à l'absence de freinage anticipé n'est pas mesurée : c'est une hypothèse, que la régulation étalonnée sur E0, branchée par #100 mais désactivée par défaut, permettra de tester.
3. L'issue #11 peut être close à la fusion.

---

## 2026-11-06 — Figer les valeurs de référence de la piscine (C6)

**Contexte.** Les valeurs de `experiments/piscine.yaml` étaient une proposition « à valider
par le groupe » depuis le 21 octobre (#26). Le groupe a laissé Shaleena les fixer, sans
nouvel aval. On s'appuie sur ce que les campagnes ont mesuré entre-temps (#86, #84).

**Décisions.**

| Valeur | Retenue | Pourquoi |
|---|---|---|
| Facteur de panique | **1,5** (au lieu de 1) | Le sujet porte sur une foule en panique. 1,34 m/s est une marche ordinaire, alors que 2,0 m/s dépasse le seuil du *faster-is-slower* (Helbing et al. 2000). Les balayages E3/E4 utilisaient déjà 1,5 comme base. |
| τ | **0,5 s sur les trois sols** | Aucune source ne donne un τ propre au mouillé ou à l'eau. Un τ commun fait que le mouillé ne diffère du sec que par l'adhérence. La spec § 2.4 est corrigée. |
| a_max de l'eau | **1,6 m/s², provisoire** | 0,34 g × 0,5 = 1,67 m/s². Le passage à 1,67 se fera à la prochaine relance des balayages, sur une machine plus puissante. |
| Largeur mouillée | 3 m, inchangée | À 3 et 10 m, les résultats sont identiques au bit près ; mouiller jusqu'à la porte change t50 d'au plus 1,4·10⁻⁵ s (M6). |
| s mouillé = s sec | 1,34 m/s, inchangé | Choix de protocole : isoler l'adhérence. La vitesse sur le mouillé est balayée à part (#104). |
| Vitesse dans l'eau, durées, porte, N, rayon | inchangés | Eau vérifiée dans #71 ; durées non sourcées mais balayées en E4. |

- *Écarté : garder le facteur 1.* Aucune campagne n'aurait été à refaire, mais la référence
  n'aurait pas décrit une panique, et deux références auraient coexisté (1 pour E1/E2, 1,5
  pour E3/E4).
- *Écarté : un τ long sur le mouillé*, comme dans la première version de la spec. Sa valeur
  n'a aucune source, et toutes les campagnes seraient à refaire. La sensibilité à τ sera
  mesurée par un balayage (#108).

**Conséquence : E1/E2 refaits au facteur 1,5** (10 graines, `comparer-piscine`, 9 min 45 s
sous Windows). Le rapport (§ 6.2 et 6.4) est mis à jour.

| | t50 (s) | t90 (s) | t100 (s) | Débit (pers/(m·s)) |
|---|---|---|---|---|
| E1 sec | 25,88 ± 0,50 | 32,08 ± 0,67 | 41,23 ± 3,47 | 3,20 ± 0,47 |
| E2 mouillé | 25,90 ± 0,49 | 31,98 ± 0,77 | 41,20 ± 3,06 | 3,20 ± 0,45 |
| Δ apparié | **+0,02 ± 0,01** | −0,10 ± 0,22 | −0,03 ± 0,96 | −0,00 ± 0,11 |

Ces chiffres sont identiques à ceux du balayage M6 au même réglage, ce qui recoupe les deux
outils. Δ t50 est positif sur les dix graines (bilan brut de M6, de 0,005 à 0,053 s).

**Lecture.** À U = 1,34 × 1,5 = 2,01 m/s, une relance depuis l'arrêt sur le mouillé demande
4,02 m/s², plus que les 3,3 m/s² disponibles. L'accélération reste écrêtée jusqu'à
v₁ = U − a_max τ, puis la vitesse relaxe vers U. Le temps perdu sur la distance, par rapport à
une relance jamais écrêtée, vaut alors exactement v₁² / (2 a_max U). Ce n'est pas le décalage
des profils de vitesse, un peu plus grand (0,0104 s ici). Le calcul exact du modèle continu
donne :

| Situation | Temps perdu par relance, par rapport au sec |
|---|---|
| Facteur 1,5, a_max = 3,3 m/s² | 0,0098 s |
| Facteur 1 | 0 s (2,7 m/s² demandés) |
| Adhérence de 1 m/s² | 0,57 s (M6 mesure 0,38 s sur t50) |

*Revérifié le 9 novembre, après la revue de #112.* L'intégration numérique fine retrouve la
formule à 10⁻⁵ s près. Avec U arrondi à 2,0 m/s, on obtiendrait 0,0093 s et 0,562 s : les
valeurs du tableau supposent bien la vitesse souhaitée exacte.

Les 0,02 s mesurés correspondent donc à environ deux relances par baigneur. **Le mécanisme
inertiel existe et il est identifié, mais il coûte un centième de seconde** tant que
l'adhérence du mouillé reste à 3,3 m/s² et que la porte n'est pas encombrée.

Par ailleurs, la commande avait planté à l'affichage sous Windows, sur le « Δ », après le
calcul (#107).

---

## 2026-11-03 — Mesurer le biais de densité lié à la tolérance et aux contacts multiples au goulot (M2, #10)

**Contexte.** L'issue #10 soulevait le risque qu'en présence de contacts multiples simultanés résolus par Jacobi vectorisé, le jeu résiduel ne s'efface pas au raffinement et sous-estime la densité locale au goulot d'étranglement, faussant le diagramme fondamental (E0). Un premier essai exploratoire contre une paroi plane (#53) manquait de puissance statistique et ne portait pas sur la géométrie cible.

**Décision.** Conduire une campagne appariée sur la géométrie cible du banc E0 (`experiments/goulot.yaml`, Seyfried et al. 2009) sur dix graines (1 à 10), dans l'entonnoir amont comprimé ($x\in[6{,}0\,;\,7{,}8]\,\text{m}$, $y\in[1{,}5\,;\,3{,}5]\,\text{m}$, densité moyenne de référence $\bar\rho_{\text{ref}} = 3{,}931\,\text{pers/m}^2$), en comparant la tolérance nominale ($10^{-6}\,\text{m}$, $\Delta t = 0{,}01\,\text{s}$) à :
1. Une tolérance resserrée à $10^{-7}\,\text{m}$ : différence moyenne de $-2{,}31\cdot 10^{-5}\,\text{pers/m}^2$ (écart relatif $-0{,}0006\,\%$, erreur standard $8{,}76\cdot 10^{-5}\,\text{pers/m}^2$, écart maximal $6{,}9\cdot 10^{-4}\,\text{pers/m}^2$, $p_{\text{perm}} = 1{,}000$).
2. Une tolérance relâchée à $10^{-5}\,\text{m}$ : décalage moyen de $+0{,}0047\,\text{pers/m}^2$ ($+0{,}12\,\%$, écart maximal $0{,}023\,\text{pers/m}^2$, $p_{\text{perm}} = 0{,}016$).
3. Un pas de temps raffiné ($\Delta t = 0{,}005\,\text{s}$) : décalage moyen de $+0{,}021\,\text{pers/m}^2$ ($p_{\text{perm}} = 0{,}270$, écart maximal $0{,}130\,\text{pers/m}^2$ sur une graine, soit $3{,}3\,\%$).

Aucune non-convergence (`non_convergences == 0`) et aucune violation résiduelle des parois ($\le 4{,}2\cdot 10^{-16}\,\text{m}$) ne sont observées. Le protocole et les résultats sont archivés dans `docs/mesures/biais-densite-goulot-2026-11-03/` ; `tests/test_biais_densite_goulot.py` rejoue la campagne sur les mêmes dix graines (test lent).

**Conclusions, à lire séparément.**
- *Tolérance* : aucun effet décelable sous la valeur nominale. Resserrer de $10^{-6}$ à $10^{-7}\,\text{m}$ déplace la densité d'au plus $6{,}9\cdot 10^{-4}\,\text{pers/m}^2$ sur les dix graines. Relâchée à $10^{-5}\,\text{m}$, elle a un effet décelable ($p = 0{,}016$, positif sur huit graines sur dix) mais faible ($+0{,}12\,\%$) : on garde $10^{-6}\,\text{m}$.
- *Pas de temps* : pas d'effet systématique décelable ($p = 0{,}27$), mais une graine isolée peut s'écarter de $3{,}3\,\%$.

Une absence de différence détectée ne prouve pas l'absence d'effet : ces chiffres sont des écarts maximaux observés sur dix graines, pas des bornes garanties. Ils suffisent aux critères de clôture de #10.

**Pourquoi.** Définir l'incertitude et les hypothèses statistiques sans assimiler $\pm 2$ erreurs standard à une borne garantie (recours au test de permutation exact sur $2^{10}$ assignations de signes) et vérifier empiriquement le biais sur la géométrie réelle du scénario d'étalonnage.

**Options écartées.**
- *Sous-relaxer les corrections en contact multiple* : superflu et coûteux, puisqu'aucun effet de la tolérance n'est décelable dès $10^{-6}\,\text{m}$.
- *Appliquer une correction empirique de densité* : rien à corriger, l'écart moyen observé sur la tolérance ($< 10^{-4}\,\text{pers/m}^2$) étant très inférieur au millième de personne par m².

---

## 2026-11-03 — Balayer la vitesse sur sol mouillé et le taux de chute (E3, #26, #59)

**Contexte.** Les balayages E3 de la piscine variaient initialement la seule largeur mouillée et l'accélération maximale ($a_{\text{max}}$). Or la problématique de l'inertie du sol mouillé (#26, #59) implique également la réduction de vitesse de marche sur carrelage glissant ($s_{\text{mouillé}}$) et le risque de glissade en panique ($\lambda_{\text{chute}}$).

**Décision.**
1. **Ajout de `vitesse_mouille`** (`("parametres_milieux", "MOUILLE", "vitesse")`, m/s) à `PARAMETRES` de `balayage_piscine.py` pour étudier l'impact de l'auto-régulation de la vitesse sur le débit et le temps d'évacuation face à un témoin sec.
2. **Ajout de `lambda_chute`** (`("chutes", "lambda_chute")`, 1/s) pour mesurer la dégradation du débit provoquée par les pertes d'adhérence et les personnes à terre.
3. **Témoin et paramètres imbriqués** : `_remplacer` crée la section `chutes` si elle est absente ou nulle dans le YAML. Balayer `lambda_chute` active donc le module de chutes avec toutes ses autres valeurs par défaut, **non calibrées** : aucun chiffre obtenu ainsi n'est un résultat avant #19 (`modele-chutes.md`). Le témoin garde les **mêmes** chutes que le mouillé : Δ ne mesure que le sol, comme dans tout le protocole M6 (revue de #104).

**Pourquoi.** Permettre à l'équipe et à l'outil CLI `balayer-piscine` d'explorer l'ensemble des axes physiques reliant sol mouillé, adhérence et chute (campagnes E3/E4, M6).

**Options écartées.**
- *Exiger la présence préalable de `chutes` dans le YAML de base* : forcerait l'utilisateur à modifier `experiments/piscine.yaml` avant de pouvoir balayer `lambda_chute`.
- *Témoin sans chutes* (première version) : Δ aurait mélangé l'effet du sol et celui d'activer le module de chutes, y compris pour les chutes qui ont lieu sur le sec.

---

## 2026-11-03 — Intégrer la régulation vitesse–espacement de Tordeux à la piscine (#57)

**Contexte.** Sur le goulot E0, l'absence de régulation vitesse–espacement conduisait à un débit
environ deux fois supérieur aux mesures de Seyfried et al. (2009), la foule marchant à pleine
vitesse jusqu'au contact. La fonction de vitesse optimale de Tordeux et al. (2016) avec
$T = 0{,}35\text{ s}$ ajustée sur E0 ramène le débit simulé à $-7$ à $+3\,\%$ de la mesure.
Toutefois, la piscine ne disposait pas encore du paramètre `temps_espacement`, ce qui laissait
la porte alimentée à un débit surévalué sans saturation naturelle (signalé dans les issues #57, #59
et les rapports E1/E2).

**Décision.**
1. Ajouter le paramètre optionnel `temps_espacement: float | None = None` dans `ParametresPiscine`
   et dans les paramètres de balayage (`balayage_piscine.PARAMETRES`).
2. Transmettre le temps d'espacement à `pas_libre_milieux` avec comme champ d'avancement
   `guidage.temps` (potentiel eikonal jusqu'à la porte) pour maintenir un ordre strict sans cycle.
3. Restreindre la recherche de meneur au même sous-domaine (`groupe_meneur = piscine.dans_bassin`) :
   les nageurs dans l'eau ne prennent pour meneur que des nageurs dans l'eau, et les plagistes ne
   prennent que des plagistes. Le mur du bassin coupe ainsi la visibilité du meneur.

**Pourquoi.** Sans séparation par groupe, un nageur proche du bord du bassin ralentirait derrière un
agent déjà sorti sur la plage en raison de la recherche en ligne droite, alors que le bord est un mur
infranchissable hors des sites de franchissement. Séparer par sous-domaine résout exactement la limite
identifiée dans l'étalonnage E0 sans alourdir le calcul.

**Options écartées.**
- *Calculer la visibilité à travers des rayons optiques (raycasting)* : coûteux sur chaque paire
  candidate, inutile ici puisque la seule frontière opaque interne est le bord du bassin.
- *Appliquer l'espacement uniquement sur la plage et pas dans l'eau* : $T$ est un trait de comportement
  qui s'applique aux deux milieux, régulant à la fois la file vers la porte et les regroupements aux rebords.

---

## 2026-11-03 — Intégrer les chutes par bousculade (§ 2) et les observables de cascade (§ 6)

**Contexte.** Le module de chutes modélisait la glissade par perte d'adhérence, l'effet domino au sol, le relevage log-normal et le contournement local réactif, mais la chute directe par bousculade et compression de foule (Chen et al. 2024, § 2 de la spécification) et les observables de cascade (§ 6) n'étaient pas encore implémentés.

**Décision.**
1. **Chute par compression / bousculade** : mesurée directement par la vitesse de correction imposée par la projection vectorisée sur le pas, $v_{\text{comp}} = \|\Delta x_{\text{proj}}\| / \Delta t = \|v_{\text{nouveau}} - v_{\text{libre}}\|$. Si cette intensité dépasse le seuil paramétré `seuil_bousculade` (0,5 m/s par défaut), le risque de chute est modélisé par $p_{\text{bousculade}} = 1 - \exp(-\lambda_{\text{bousculade}} \cdot \text{excès} \cdot \Delta t)$ avec `cause = "bousculade"`. La valeur par défaut $\lambda_{\text{bousculade}} = 0$ préserve le comportement sans couplage parasite, et s'active dès que $\lambda_{\text{bousculade}} > 0$.
2. **Observables de cascade** : ajout des fonctions `taux_de_chute` (en chutes/s), `chutes_par_cause` (glissade, domino, bousculade), `tailles_cascades` (nombre d'agents par composante connexe spatio-temporelle de chutes) et `serie_agents_a_terre` (chronologie 1D).
3. **Validation § 7** : vérification de l'indépendance stricte du taux de chute au pas de temps ($\Delta t = 0{,}02\,\text{s}$ vs $\Delta t = 0{,}01\,\text{s}$, taux théorique de 6,0 chutes/s retrouvé à $< 5\,\%$ près), du cas limite sans chute, de la médiane de relevage à 3,7 s et de la reproductibilité par graine.

**Pourquoi.** Compléter l'addendum de modélisation `docs/modele-chutes.md` (§ 2, § 6, § 7) pour disposer de tous les mécanismes requis lors des balayages et de l'analyse des mouvements de foule en panique.

**Options écartées.**
- *Calculer explicitement des forces de contact locales* : hors de notre cadre de projection géométrique dure, alors que la correction du solveur en tient lieu directement.

---

## 2026-11-03 — Intégrer les obstacles sur la plage de la piscine (G5 piscine)

**Contexte.** La tâche G5 du planning prévoyait l'extension du traitement des obstacles fixes à la plage de la piscine, après la livraison initiale sur le couloir (`Couloir.obstacles`, #49). Sur la plage, des obstacles (piliers de gradins, mobilier, postes de surveillance) réduisent la section utile et doivent être pris en compte à la fois dans le guidage eikonal et dans la projection d'exclusion.

**Décision.**
1. **Géométrie et contrainte d'exclusion** : ajout de `obstacles: tuple[ObstacleRectangle, ...] = ()` à `Piscine`. Lors de la projection (`Piscine.projeter`), tout centre d'agent sur la plage est repoussé des obstacles via `ObstacleRectangle.repousser`, avec coins arrondis exacts. La violation de domaine (`Piscine.violation`) cumule les dépassements d'obstacles.
2. **Guidage eikonal de la plage** : dans `GuidagePiscine`, les nœuds de la grille situés à l'intérieur ou à moins d'un rayon d'un obstacle de plage sont retirés du domaine admissible (`obs.distance(points) >= rayon - 1e-9`). Le Fast Marching contourne naturellement les obstacles pour rejoindre la porte de sortie.
3. **Scénario et sérialisation** : `ParametresPiscine` accepte la déclaration d'obstacles sous la clé `geometrie.obstacles`, et `en_dictionnaire()` les exporte au format JSON/dictionnaire.

**Pourquoi.** Compléter l'engagement du jalon 3 (G5) sur la géométrie complète de la piscine et permettre l'étude de l'impact des encombrements de plage sur l'évacuation.

**Options écartées.**
- *Modéliser les obstacles par une vitesse nulle dans la carte des milieux* : le guidage eikonal les contournerait, mais la projection physique ne les empêcherait pas d'être traversés sous la poussée des voisins (constaté sur le couloir #49). L'inclusion dans `projeter` est indispensable.

---

## 2026-11-03 — Garder le refus des archives espacées après l'étude de sensibilité (#73)

**Mesure.** Sur 10 graines, garder une image sur K déplace une sortie de l'ordre de K·dt et
sous-estime les pics : à K = 100, 8 % sur le pic de densité devant la porte et sur la vitesse
maximale. Détail : [performances](performances.md#sensibilité-à-k).

**Décision.** Garder le refus des mesures physiques sur archive espacée, sans seuil de K toléré.

**Options écartées.**
- *Autoriser K = 2* : les écarts y sont faibles, mais seulement sur ce banc sans panique ni bouchage,
  et aucune mesure n'en a besoin : les archives complètes restent légères (7 Mo pour 100 agents).
- *Corriger les pics par extrapolation* : ce serait une reconstruction de plus à valider, pour un
  gain nul tant que l'archive complète reste possible.

---

## 2026-11-02 — Balayer la piscine contre un témoin sec apparié (M6, E3/E4)

**Contexte.** Au point de référence, le sol mouillé ne change rien de mesurable (#83). Les
balayages E3/E4 cherchent où il commence à compter. Détail et chiffres :
[balayages de la piscine](balayages-piscine.md).

**Décision 1 : mesurer l'effet du mouillé contre un témoin sec, graine par graine.** Pour
chaque valeur balayée et chaque graine, on simule la piscine configurée et la même piscine
toute sèche, partie des mêmes positions. L'effet est l'écart Δ = mouillé − témoin.

- *Écarté : comparer chaque valeur à la valeur de référence du YAML.* L'écart mélangerait
  l'effet du paramètre balayé et celui du mouillé. Au facteur de panique 2, on mesurerait
  surtout que la foule court plus vite, pas que le sol glisse.
- *Écarté : comparer des moyennes sur des graines indépendantes.* Le hasard du placement
  initial fait varier t100 de ±3 s, bien plus que l'effet cherché. Apparier les graines le
  retire.

**Décision 2 : conserver les évacuations inachevées, sans les moyenner.** Une graine qui
n'a pas fini est gardée (t100 infini, débit indéfini) et la case du tableau affiche
« incomplet ».

- *Écarté : arrêter le balayage* (comme `ProtocoleIncomplet` du couloir). Un bouchage est un
  résultat du balayage, et l'arrêt perdait toutes les valeurs suivantes : c'est ce qui est
  arrivé à la première série, à la porte de 0,8 m.
- *Écarté : moyenner les graines terminées.* On comparerait des populations différentes sans
  le dire (relecture de #77).

**Constat : la porte de la piscine se bouche artificiellement.** À 0,8 m, 65 baigneurs sur
100 restent figés en arche statique (graine 2, facteur 1,5). La porte est construite comme
la première géométrie de E0, avec des coins vifs aux montants, que l'entrée E0 a identifiés
comme cause des bouchages. Les balayages de porte et de population restent à refaire une
fois les montants arrondis.

**Résultat.** Dans la piscine de référence, l'effet du mouillé reste sous 0,1 s sur t50
jusqu'au facteur de panique 2,5, et se perd dans une dispersion de 1 à 2 s sur t100. Seule
une adhérence très faible (1 m/s²) retarde nettement t50 (0,38 s, positif sur 10 graines
sur 10). Mouiller la plage jusqu'à la porte ne change presque rien (au plus 1,4·10⁻⁵ s). Les
relances et les virages ont lieu près du bassin, et la porte n'est jamais encombrée.

**Pourquoi ce n'est pas encore la conclusion du rapport.** Le modèle ne prête au mouillé
que la borne d'accélération : pas de chutes (#78, #82), et la même vitesse souhaitée sur le
sec et le mouillé, par choix de protocole (#26). La foule passe le goulot environ deux fois
trop vite (E0), et la relation vitesse–espacement (#58) n'est pas branchée sur la piscine.
Une porte encombrée, avec du mouillé devant, reste à tester.

---

## 2026-10-27 — Intégration des chutes au scénario piscine et carte 2D des incidents

**Contexte.** Le module `viscocrowd.model.chutes` a défini la cinématique et les probabilités
de chute, de trébuchement en cascade et de contournement réactif. Il restait à l'intégrer
dans la boucle de simulation temporelle complète de la piscine (`viscocrowd.scenarios.piscine`)
et à visualiser la répartition spatiale des incidents par rapport aux carrelages mouillés et à la sortie.

**Décision.**
1. Ajouter le paramètre optionnel `chutes: ParametresChutes | dict | None` dans `ParametresPiscine`
   et exposer `ResultatPiscine.chutes`.
2. Interfacer le gestionnaire avec la dynamique de plage : application de la vitesse désirée modifiée
   (contournement tangentiel + arrêt au sol) et des rayons effectifs aux agents actifs. Le chemin
   passe par la direction, avant la relaxation : modifier la vitesse libre arrêtait un agent en un
   seul pas, sans borne d'adhérence (décélération médiane mesurée de 15 m/s² pour a_max de 3,3 à 5,9).
3. Pour amortir la discontinuité géométrique de la projection de contact aux parois du bassin lors
   d'une chute au sol, l'expansion du rayon d'exclusion s'étale continûment sur une courte durée
   d'affaissement ($0{,}25\text{ s}$).
4. Créer la fonction de visualisation `figure_carte_chutes(resultat, destination)` traçant les
   murs d'enceinte, le bassin, la zone de carrelage mouillé, la porte et les points d'incident
   discriminés par leur cause (glissade vs domino).
5. Module désactivé par défaut (`chutes: null`) : sans lui, les trajectoires ne changent pas. Son
   inclusion dans le rendu reste à décider (#19).

**Mesures.** 100 baigneurs, 10 graines, paramètres par défaut non calibrés.

| Facteur de panique | dt (s) | Chutes par évacuation (moyenne ± erreur standard) | Glissades, total sur 10 graines | Violation de paroi max (m) |
|---|---|---|---|---|
| 1 | 0,01 | 0 | 0 | 7,2·10⁻¹⁶ |
| 1,5 | 0,01 | 67,9 ± 21,3 | 48 | 1,8·10⁻¹⁵ |
| 1,5 | 0,005 | 46,1 ± 12,5 | 46 | 1,8·10⁻¹⁵ |
| 1,5 | 0,0025 | 49,2 ± 14,1 | 46 | 1,8·10⁻¹⁵ |

Les glissades ne dépendent pas de dt, et un test à excès constant retrouve la loi attendue aux trois
pas. Les totaux restent compatibles entre eux, mais cette mesure ne permet pas de conclure plus
finement : une graine va de 0 à 184 chutes.

**Limites.** Plus de 90 % des chutes au facteur 1,5 sont des cascades : ce résultat dépend de
`λ_domino` et du contournement, qui ne sont pas calibrés. Près d'un bord, le rayon qui grandit fait
repousser le corps par la projection, jusqu'à 0,4 m/s pendant 0,25 s. La chute par bousculade et les
observables de cascade ne sont pas implémentées. Aucun de ces chiffres n'est un résultat du rapport.

---

## 2026-10-27 — Modélisation des chutes, effet domino et contournement réactif

**Contexte.** Addendum à la spécification (`docs/modele-chutes.md`). Sur sol à faible adhérence
(carrelage mouillé), un piéton demandant plus d'accélération que le seuil de friction ne se
contente pas de glisser : il peut chuter. Un agent à terre devient un obstacle au sol qui
réduit la section utile du passage, que les suiveurs doivent contourner ou sur lequel ils risquent
de trébucher en cascade s'ils ne disposent pas de la distance d'arrêt nécessaire.

**Décision.** Implémenter le module `viscocrowd.model.chutes` avec :
1. Déclenchement de la glissade par probabilité $p_{\text{chute}} = 1 - \exp(-\lambda_{\text{chute}} \cdot \text{excès} \cdot \Delta t)$
   invariante au pas de temps $\Delta t$.
2. État au sol : vitesse désirée nulle vers la sortie et rayon d'exclusion agrandi ($1{,}5 \cdot r$).
3. Effet domino / trébuchement en cascade : probabilité d'entraînement pour les piétons arrivant à vitesse
   élevée à une distance inférieure à la distance physique d'arrêt $d_{\text{arret}} = \frac{v^2}{2 a_{\max}}$.
4. Contournement local réactif : déviation tangentielle de la direction désirée pour les agents suffisamment
   éloignés, préservant la norme de la vitesse et sans recalculer l'eikonal global.
5. Relevage stochastique selon une loi log-normale de médiane $3{,}7\text{ s}$ sourcée Becker et al. (2016).

---

## 2026-10-27 — Centralisation stricte du RNG et contrôle par invariant physique

**Contexte.** La spécification (§4) et la checklist de relecture exigent l'absence totale d'appels
directs à `numpy.random` pour garantir la reproductibilité absolue de tout tirage stochastique
via `viscocrowd.core.rng.generateur`.

**Décision.** Remplacer les 8 appels résiduels à `np.random.default_rng` identifiés dans les suites de tests
(`test_eikonal.py`, `test_espacement.py`, `test_goulot.py`, `test_obstacle.py`, `test_piscine_scenario.py`,
`test_sortie.py`) par `viscocrowd.core.rng.generateur`.
Ajouter un test d'invariant automatique dans `test_invariants.py` analysant l'arbre syntaxique (AST)
de tous les fichiers Python de `src/` et `tests/` pour refuser tout emploi de `numpy.random` hors de
`core.rng`, imports compris. Seules les annotations de type restent permises : elles ne tirent rien.
Le contrôle lit le code, pas son exécution : un alias construit dynamiquement lui échapperait.

---

## 2026-10-27 — Campagne de référence E1/E2 (10 graines) et analyse dans le rapport

**Contexte.** Suite à l'implémentation du protocole apparié E1/E2, les sections 6.2 (Effet de l'extraction
répartie) et 6.4 (Effet de l'inertie du carrelage mouillé) du rapport LaTeX (`report/sections/06-resultats.tex`)
devaient être complétées avec les résultats numériques issus d'une campagne sur dix graines.

**Décision.**
1. Exécuter la campagne appariée sur dix graines distinctes (1 à 10) pour $N=100$ agents avec la configuration
   de référence : `viscocrowd comparer-piscine experiments/piscine.yaml --graines 1 2 3 4 5 6 7 8 9 10`.
2. Consigner les estimateurs (moyenne, écart-type, extrêmes et écart apparié $\Delta = \text{E2} - \text{E1}$)
   de $t_{50}$, $t_{90}$, $t_{100}$, du temps d'attente en eau, de la traversée de plage et du débit spécifique
   $J_s = \Delta N/(\Delta t_{\text{flux}}\,b)$ (`debit_seyfried`) dans le rapport, en précisant que la
   régulation vitesse–espacement de Tordeux (#57) n'est pas encore disponible sur le scénario piscine.
3. Conclure sur l'absence d'effet inertiel macroscopique en régime nominal (`facteur_vitesse = 1.0`,
   $s = 1{,}34\text{ m/s}$) pour deux raisons complémentaires cohérentes avec #26 et #72 : d'une part, en ligne
   droite, l'accélération requise ($s/\tau = 2{,}68\text{ m/s}^2$) reste sous le seuil d'adhérence du carrelage
   mouillé ($3{,}3\text{ m/s}^2$, qui n'est dépassé en ligne droite qu'au-delà de $a_{\max}\tau = 1{,}65\text{ m/s}$,
   et n'est atteint à vitesse nominale que ponctuellement lors de virages serrés d'angle $\gtrsim 76^\circ$,
   soit $0{,}03\,\%$ des pas) ; d'autre part, la bande mouillée de $3\text{ m}$ est séparée de la porte par
   $17\text{ m}$ de plage sèche sur lesquels ces transitoires locaux s'amortissent avant le goulot.

**Pourquoi.** Le passage à dix graines suit la règle fixée à l'issue de l'étalonnage E0 (où trois graines
restaient sensibles jusqu'à $15\,\%$ au tirage initial) afin de stabiliser les moyennes et de mesurer un écart
apparié graine par graine. Documenter ce résultat négatif en marche nominale répond directement aux consignes
du projet en délimitant les conditions (facteur de panique $> 1{,}23$, contraste de vitesse ou zone mouillée
proche de la porte) nécessaires pour que le patinage affecte le temps d'évacuation dans E3/E4.

**Options écartées.**
- *Se contenter de trois graines comme dans E0* : insuffisant pour conclure sur la nullité d'un écart apparié
  face à la variabilité du placement initial dans un bassin de $25\text{ m} \times 12{,}5\text{ m}$.
- *Afficher une ligne « Adhérence seule » séparée de E2 dans le tableau du rapport* : dans
  `experiments/piscine.yaml`, `MOUILLE` et `SEC` ont la même vitesse souhaitée ($1{,}34\text{ m/s}$) et le même
  temps de relaxation ($0{,}5\text{ s}$), de sorte que `adherence` et `complet` sont la même simulation ; les
  séparer dans le tableau laisserait croire à une décomposition des mécanismes qui n'a pas eu lieu.
- *Modifier `facteur_vitesse` ou la géométrie dès E2 pour forcer un écart non nul* : dénaturerait le rôle de E2,
  qui doit évaluer la configuration nominale de référence avant les balayages paramétriques E3 et E4.

---

## 2026-10-27 — Contrôle croisé de sortie absorbante et conservation par pas (#11)

**Contexte.** L'issue #11 exigeait de vérifier la concordance physique entre le retrait dynamique
des agents à la porte (état absorbant dans le moteur) et l'observable rétrospective `sorties_definitives`.

**Décision.** Mettre en place un contrôle croisé automatisé dans la suite de tests du scénario piscine :
1. Concordance stricte des effectifs sortis et des identifiants d'agents entre l'état absorbant et l'observable rétrospective.
2. Écart maximal sur les instants de sortie borné par le pas physique dt (<= 0,01 s). Le moteur interpole avant de déplacer l'agent sorti au point `dehors` ; la relecture interpole les positions archivées, après ce déplacement. Cet écart vient de ces segments différents, pas d'un arrondi flottant ni d'une différence 1D/2D.
3. Vérification de l'invariant de conservation à chaque instant archivé : N_actifs + N_franchissement + N_sortis = N.
4. Courbe des sortis N_sortis(t) non décroissante (avec des paliers) et irréversibilité de l'état absorbant (aucun retour dans l'emprise).

---

## 2026-10-27 — Refuser les archives espacées pour les mesures d'observables (issue #73)

**Contexte.** La PR #70 a introduit `--archiver-tous K` pour la piscine, divisant par K le
volume des trajectoires en n'écrivant qu'une image tous les K pas physiques. Si les événements
(franchissements et sorties) sont enregistrés à chaque pas, les positions intermédiaires sont
perdues.

**Problème physique.** Les observables calculées rétrospectivement sur la trajectoire
(débit, vitesse de Voronoï, densité instantanée, sorties définitives) reposent sur des
interpolations fines et la détection d'interpénétration ou de traversée de seuil. Avec $K > 1$ :
- un franchissement de segment rapide peut être sauté ou faussé dans sa position/instant interpolé ;
- les vitesses recalculées par différences finies $\Delta x / \Delta t$ deviennent des vitesses
  moyennes grossières gommant les pics d'accélération/freinage ;
- la densité de Voronoï locale perd les configurations d'empilement transitoires ;
- les retours brefs d'un agent après sortie ne sont plus garantis d'être détectés.

**Décision.**
1. La classe `Trajectoire` valide `archivage.tous_les_pas` (entier strictement positif) et
   `archivage.dt_simulation_s` (réel strictement positif), et expose les propriétés `pas_archivage`,
   `dt_simulation`, `est_complete` ainsi que la méthode `exiger_complete(observable=...)`.
2. Outre la vérification de `tous_les_pas == 1`, `exiger_complete` exige la présence de
   `dt_simulation_s` et vérifie que $\max(\Delta t) \le \text{dt\_simulation\_s}$, détectant
   ainsi toute trajectoire sous-échantillonnée manuellement (`t[::5]`) ou dépourvue de métadonnées
   d'archivage.
3. Les fonctions dédiées aux archives (`franchissements_trajectoire`, `debit_specifique_trajectoire`,
   `sorties_definitives_trajectoire`, `mesures_voronoi_trajectoire`, `densite_voronoi_trajectoire`,
   `vitesse_voronoi_trajectoire`, `densite_comptage_trajectoire`, `serie_densite_comptage_trajectoire`,
   `energie_mecanique_trajectoire`) refusent strictement toute archive incomplète avec une `ValueError`
   explicite, tandis que les fonctions bas niveau sur tableaux conservent leurs signatures intactes.
4. Sur les archives à états (piscine), les mesures de densité et de Voronoï `*_trajectoire` ne
   retiennent que les baigneurs actifs (`EAU` ou `PLAGE`), écartant les agents en franchissement
   posés sur le bord et les agents sortis empilés au point `dehors`.
5. Pour l'énergie mécanique, une option explicite `autoriser_espace=True` est réservée aux analyses
   ponctuelles conscientes de la perte des pas intermédiaires.

**Options écartées.**
- *Surcharger `franchissements` et `sorties_definitives` pour accepter une `Trajectoire` en premier
  argument* : cela décalait le rôle positionnel de `x` et `a` et dupliquait les contrôles. Les
  fonctions dédiées `*_trajectoire` sont plus explicites et sans ambiguïté de signature.
- *Se fier uniquement à `tous_les_pas == 1`* : une `Trajectoire` reconstruite en mémoire avec un
  sous-échantillonnage des tableaux aurait contourné le garde-fou sans le contrôle sur `np.diff(t)`.

**Conséquence.** Les campagnes automatiques et les calculs de diagramme fondamental ne risquent
plus d'ingérer par erreur une archive allégée destinée à la seule visualisation.

---

## 2026-10-27 — Protocole apparié E1/E2 de comparaison piscine sèche vs mouillée

**Contexte.** Dans le cadre de l'issue #59 (jalon J5, tâche M5) et pour répondre à la question
centrale de modélisation du projet, il est nécessaire de comparer rigoureusement l'évacuation de la
piscine sans sol mouillé (E1, carrelage mouillé = sec) et avec sol mouillé (E2).

**Décision.** Implémenter le module `scenarios.comparaison_piscine` et la commande CLI
`viscocrowd comparer-piscine`, en réutilisant `VARIANTES`, `mouille_de_variante` et
`ProtocoleIncomplet` du banc de couloir (`scenarios.comparaison_mouille`) ainsi que l'estimateur
`debit_seyfried` de E0 (`scenarios.goulot`). Le protocole :
1. Apparie strictement les graines (distinctes exigées) et les populations de départ pour chaque variante,
   vérifie la convergence stricte de la projection et refuse par `ProtocoleIncomplet` toute simulation où
   au moins un agent n'a pas franchi le bassin ou n'est pas sorti avant la fin de l'horizon.
2. Regroupe via `regrouper_variantes` les variantes qui produisent exactement le même `ParametresMilieu`
   (par exemple lorsque `SEC` et `MOUILLE` partagent la même vitesse de consigne et le même temps de
   relaxation dans `experiments/piscine.yaml`) afin de ne lancer qu'une simulation par configuration
   physique distincte et de signaler explicitement les variantes fusionnées.
3. Mesure sur l'ensemble des $N$ agents les quantiles de sortie définitive ($t_{50}$, $t_{90}$, $t_{100}$
   en s), le temps moyen d'attente dans l'eau avant franchissement, la durée moyenne de traversée de la
   plage et le débit spécifique à la porte $J_s = \Delta N / (\Delta t_{\text{flux}} \, b)$ entre la
   première et la dernière sortie définitive, en n'archivant que le premier et le dernier pas en mémoire.

**Pourquoi.** Isoler les paramètres un à un tout en fusionnant les variantes physiquement identiques
évite à la fois les calculs redondants et l'illusion d'avoir séparé des mécanismes confondus dans la
configuration ; exiger la sortie complète de tous les agents et réutiliser `debit_seyfried` garantit que
les moyennes portent sur la même population et que le débit à la porte utilise le même estimateur qu'en E0.

**Options écartées.**
- *Moyenner les seuls agents sortis à la fin de l'horizon et compter les `non_sortis` à part* : si une
  variante laisse des agents dans le bassin ou sur la plage, ses moyennes portent sur le sous-ensemble
  des agents les plus rapides et ne sont plus comparables aux autres variantes. Lever `ProtocoleIncomplet`
  aligne la piscine sur le banc de couloir (#50).
- *Estimer le débit à la porte par $(\Delta N - 1) / (\Delta t_{\text{flux}} \, b)$* : introduit un biais
  systématique d'un facteur $(N - 1)/N$ par rapport à l'estimateur $\Delta N / (\Delta t_{\text{flux}} \, b)$
  retenu dans E0 (`debit_seyfried`), ce qui empêche de confronter directement les débits du chapitre 6.
- *Simuler systématiquement les six variantes sans déduplication* : triple le temps de calcul lorsque
  seule l'adhérence diffère entre `SEC` et `MOUILLE` et présente dans le tableau des lignes identiques
  par construction.

---

## 2026-10-25 — Vérifier les milieux dans la piscine complète (G3)

**But.** Fermer la dernière vérification de G3 (#26). Il faut s'assurer que, pendant une
évacuation réelle, chaque sol impose ses propres paramètres, avec la carte et les valeurs de
`experiments/piscine.yaml`.

**Méthode** (`tests/test_milieux_piscine.py`). Le test enregistre le pas libre à chaque appel,
pendant l'évacuation complète de 20 agents, aux facteurs de panique 1 et 1,5. Il le compare à
un calcul indépendant : la carte est recalculée à la main à partir du rectangle du bassin, et
l'accélération bornée est réécrite en trois lignes.

On a vérifié que ces tests savent échouer, en introduisant trois erreurs dans le scénario :
- facteur de panique oublié ;
- mouillé et sec permutés ;
- sol lu en fin de pas.

Chacune fait échouer au moins un test.

**Mesures.**

| Grandeur | Facteur 1 | Facteur 1,5 |
|---|---|---|
| Écart au calcul indépendant | 0,0 m/s | 2,8·10⁻¹⁷ m/s |
| Pas où l'adhérence sature : eau | 0 % | 8,9 % |
| … mouillé | **0,03 %** (5 sur 19 597) | 1,9 % |
| … sec | 0 % | 0 % |

Freinage d'un agent seul sur les plages, à partir de 1,34 m/s : **0,6566 m sur le mouillé
comme sur le sec**. À partir de 2,5 m/s, la distance est de 1,339 m contre 1,225 m, soit 9 %
de plus.

**Constat.** Avec les valeurs proposées pour C6, **le mouillé ne se distingue presque pas du
sec au facteur de panique 1** :
- les deux sols ont le même `s` et le même `τ` ;
- l'adhérence ne compte qu'au-delà de `a_max · τ = 1,65 m/s`, que l'on n'atteint qu'en
  démarrant ou dans un virage serré.

Pour la même raison, lire le sol au début ou à la fin du pas ne change rien à la frontière
mouillé/sec : sur 20 passages, aucun pas ne diffère. Le test de cette convention donne donc au
mouillé un `τ` de 1 s (valeur illustrative, le « τ long » de la spec § 2.4). Les 5 passages de
5 agents deviennent alors tous discriminants.

**Conséquence.** G3 est vérifié dans la géométrie C6. Le facteur de panique de référence et
la distance entre le mouillé et la porte restent à trancher dans #26 **avant E1/E2**. Sans
cela, le scénario ne peut pas faire apparaître l'hypothèse inertielle.

---

## 2026-10-25 — Vérifier la source de la vitesse dans l'eau (C6)

**Constat.** La proposition C6 (#26) fixe `s_eau = 0,69 m/s` par `V = 0,53 M^(−0,19)`,
attribuée à Bernardini et al. (2017) et Postacchini et al. (2018), citées par Shirvani et al.
(2020). Comme pour Weidmann (#12, PR #51), on a vérifié la formule avant de la reprendre
dans le rapport.

**Ce qui a été lu.** La formule est vérifiée sur deux textes concordants :
- Shirvani, Kesserwani et Richmond (2020), version acceptée, éq. (1) ;
- la thèse de Shirvani (2021), éq. (4.1).

Tous deux écrivent `M = v²d/g + d²/2`, en m². C'est la force spécifique par unité de
largeur, divisée par ρg, comme chez Ishigaki. En eau calme, `M = d²/2` : à 0,7 m,
`M = 0,245 m²`, d'où `V = 0,692 m/s`. **La valeur proposée est donc correcte.**

**Ce qui n'a pas été lu.** Postacchini et al. (2018) sont des actes de congrès. Bernardini et
al. (2017b, 2020) sont inaccessibles : l'éditeur et le dépôt de l'université refusent le
téléchargement. Le rapport cite donc la formule **d'après `shirvani2020`**, et les
coefficients de Bernardini et al. (2020) **d'après `shirvani2021these`**, jamais comme une
lecture directe.

**Piège relevé.** Shirvani et Kesserwani (2021, *NHESS*, éq. 2) écrivent `h²/g` au lieu de
`d²/2`. C'est une coquille probable, puisque les deux textes précédents concordent. Avec
`h²/g`, la vitesse changerait, d'où l'avertissement dans `references.bib`.

**Interprétation.** `0,53 M^(−0,19)` décrit des sujets à qui l'on demande de marcher **le plus
vite possible** dans un canal de laboratoire. Bernardini et al. (2020) ont mesuré en **eau
calme, de 0,2 à 0,7 m**, avec plus de 200 volontaires, ce qui correspond mieux à une piscine.
Leurs coefficients `V = a M^b` donnent à 0,7 m :

| Âge (ans) | Marche (m/s) | Course (m/s) |
|---|---|---|
| 21–28 | 0,43 | 0,63 |
| 29–36 | 0,46 | 0,73 |
| 37–44 | 0,52 | 0,82 |

Les 0,69 m/s retenus correspondent à la **course** des jeunes adultes, ce qui est défendable
pour une foule en panique. La marche ordinaire est vers 0,45 m/s.

**Conséquences.**
- La valeur de référence `s_eau = 0,69 m/s` est conservée.
- Proposition à valider avec #26 : balayer `s_eau` entre 0,45 et 0,75 m/s environ, soit de la
  marche à la course.
- **0,7 m est la borne haute** des profondeurs mesurées. Une profondeur supérieure, et en
  particulier la nage, exigerait une autre source : elle reste hors périmètre.

---

## 2026-10-21 — Proposer une relation vitesse–espacement étalonnée sur E0

**Décision (proposée dans #57, à valider par l'équipe).** E0 montre un débit 1,9 à 2,5 fois
trop élevé, faute de relation vitesse–espacement (entrée suivante). On reprend la fonction
de vitesse optimale du modèle de Tordeux, Chraibi et Seyfried (2016) : derrière un meneur,
la vitesse souhaitée devient V(s) = min(v0, max(0, s/T)), où s est le jeu entre les deux
disques et T un temps d'espacement. La direction de guidage n'est pas modifiée, et la
projection reste seule à imposer l'exclusion. `model/espacement.py` porte la règle ;
`pas_libre_milieux(..., temps_espacement=T, avancement=φ)` l'active, et None (par défaut)
laisse le modèle inchangé, bit pour bit. Seul le banc E0 l'utilise pour l'instant
(`temps_espacement: 0.35`, clé facultative).

**Meneur.** Le meneur de i est le plus proche des agents j qui vérifient trois conditions :

- j est devant i : e_i·(x_j − x_i) > 0 ;
- j est à moins de r_i + r_j de l'axe de la direction de i, soit un couloir de
  **demi-largeur** r_i + r_j, comme chez Tordeux et al. (ℓ = diamètre) ;
- j est plus avancé : son temps de parcours restant φ, donné par le champ eikonal, est
  plus court.

La troisième condition est la nôtre. φ ordonne strictement les agents : la relation
« suivre » ne peut former **aucun cycle**, de quelque longueur que ce soit, et l'agent le plus
avancé d'un groupe n'a jamais de meneur. Seuls les meneurs à moins de T·v0 changent la
vitesse ; on ne cherche donc que parmi les paires proches (`paires_candidates`), à coût
linéaire, avec le même résultat que la recherche exhaustive (vérifié par un test).

**Pistes écartées.**

- *La règle telle quelle.* Deux agents qui convergent vers l'entrée du goulot se voient
  chacun « devant » et s'arrêtent tous les deux, pour toujours : le goulot se bouchait sur
  toutes les largeurs, pour T = 0,5 et 1 s.
- *Exclure les paires mutuelles* (première version de #58). Cela supprimait ce blocage,
  mais la revue de Shaleena a montré qu'un cycle de trois agents ou plus (A suit B, B suit
  C, C suit A) restait possible. L'ordre par φ les exclut tous ; un test construit un
  tel cycle.
- *Exiger e_i·e_j > 0* (piste de la revue). Cela ne casse que les cycles d'agents de
  directions opposées ; l'ordre par φ est plus général.

**Étalonnage sur N = 60 (ajustement).** J_s en pers/(m·s), estimateur de la publication
(premier au dernier passage, revue de Lenny sur #56), graines 1 à 3, foule symétrique, moins
d'une minute par campagne ; 15 écoulements sur 15 pour chaque T :

| T (s) | 0,8 | 0,9 | 1,0 | 1,1 | 1,2 | écart moyen |
| --- | --- | --- | --- | --- | --- | --- |
| sans règle | 2,99 | 3,94 | 4,13 | 4,37 | 4,96 | 119 % |
| 0,3 | 1,78 | 2,00 | 2,10 | 2,05 | 1,89 | 7,8 % |
| **0,35** | **1,66** | **1,85** | **1,95** | **1,92** | **1,83** | **2,8 %** |
| 0,4 | 1,57 | 1,81 | 1,87 | 1,86 | 1,76 | 4,2 % |
| 0,45 | 1,49 | 1,67 | 1,84 | 1,75 | 1,65 | 9,3 % |
| 0,5 | 1,42 | 1,63 | 1,76 | 1,72 | 1,59 | 12 % |
| Seyfried, N = 60 | 1,61 | 1,86 | 1,90 | 1,93 | 1,97 | |

L'écart moyen est la moyenne des écarts relatifs absolus aux cinq largeurs ; T est choisi sur
une grille de pas 0,05 s. **T = 0,35 s** donne un écart de −7 à +3 % selon la largeur. C'est
une **qualité d'ajustement** sur les données qui ont servi à choisir T, pas une validation.
Au-delà de b = 1,1 m, le débit simulé cesse de croître alors que la mesure croît encore un
peu.

Une première version de cet étalonnage comparait le débit des 80 % centraux des passages à
la référence. C'est un autre estimateur, et la revue de Lenny l'a relevé : à T = 0,35 s,
graine 1, b = 1 m, 1,88 contre 1,95 avec l'estimateur de la publication. Cette version
annonçait −5 à +1 % ; elle est remplacée, mais le choix T = 0,35 s ne change pas.

**Validation sur N = 40 et N = 20 (données non utilisées).** Même T = 0,35 s, même protocole,
graines 1 à 3 ; 15 écoulements sur 15 dans chaque cas :

| b (m) | 0,8 | 0,9 | 1,0 | 1,1 | 1,2 | écart moyen |
| --- | --- | --- | --- | --- | --- | --- |
| N = 40, modèle | 1,70 | 1,81 | 1,98 | 2,14 | 1,96 | 6,6 % |
| N = 40, Seyfried | 1,77 | 1,91 | 2,08 | 1,93 | 1,81 | |
| N = 20, modèle | 1,75 | 2,07 | 2,07 | 2,15 | 1,95 | 9,7 % |
| N = 20, Seyfried | 1,86 | 2,06 | 2,19 | 1,78 | 2,31 | |

Les écarts vont de −5 à +11 % pour N = 40 et de −16 à +21 % pour N = 20. Les mesures de
Seyfried sont des expériences uniques par couple (b, N), non monotones en b pour N = 20
(1,78 à 1,1 m, 2,31 à 1,2 m). Le modèle retrouve en revanche le niveau moyen sur les cinq
largeurs : 2,00 contre 2,04 pour N = 20, 1,92 contre 1,90 pour N = 40, 1,84 contre 1,85 pour
N = 60. Il retrouve aussi la tendance du débit à croître quand N diminue. C'est une
validation partielle : un seul protocole, sol sec, trois graines.

*Mise à jour du 14 novembre : dix graines.* Relancé sur les graines 1 à 10, au commit
`808ae35` : `dev` à `3d6d43a`, plus la seule option `--agents` de `etalonner-goulot`
(`docs/mesures/e0-dix-graines-2026-11-14/`). Les graines 1 à 3 redonnent
exactement les chiffres ci-dessus. Sur dix graines, l'écart moyen vaut **5,7 % pour N = 40** et
**7,3 % pour N = 20** (2,8 % pour N = 60). Selon le triplet de graines consécutives retenu, il
va de 5,1 à 7,1 % et de 5,7 à 9,7 % : les trois premières graines tombaient sur le triplet le
plus défavorable pour N = 20. Le niveau moyen sur les cinq largeurs est retrouvé à 2,2 % près
(1,99 contre 2,04 pour N = 20, 1,93 contre 1,90 pour N = 40, 1,85 contre 1,85 pour N = 60).
Aucun bouchage sur les 150 simulations régulées. La ligne « sans règle » du tableau
d'étalonnage ci-dessus (2,99 à 4,96) ne se reproduit plus, ni avec le code actuel, ni au commit
qui l'a introduite (`48ccb4c`, #56), et pas davantage avec le débit des 80 % centraux : à
b = 0,9 m, graines 1 à 3, on obtient 3,49 au lieu de 3,94. Sur dix graines, elle vaut 3,04,
3,72, 4,15, 4,35 et 4,81, soit 1,9 à 2,4 fois Seyfried (écart moyen de 115 %), avec une arche
à b = 0,8 m sur la graine 10. Le rapport (`tab:e0`) reprend ces valeurs.

**Sensibilité au pas de temps** (T = 0,35 s, N = 60). Avec Δt = 0,005 s : 1,65, 1,86, 1,92, 1,96
et 1,87, contre 1,66, 1,85, 1,95, 1,92 et 1,83 avec Δt = 0,01 s. L'écart le plus fort, 0,04 à
b = 1,1 et 1,2 m, reste de l'ordre de l'écart-type entre graines (0,03 à 0,08). Une étude à
Δt/4, avec plus de graines, reste à faire (M9).

**Critère du test lent (revue du 22 octobre).** Le seuil de 15 % est une convention de
non-régression du projet ; il reste inchangé après correction de l'estimateur. La première
justification invoquait les écarts entre N = 20, 40 et 60 dans la référence. Ces effectifs
correspondent à des conditions différentes, pas à des répétitions à N = 60 : leur étendue
ne fournit donc pas une incertitude expérimentale ni un seuil de validation physique.
Réussir ce test reste distinct de l'ajustement et des essais sur les autres effectifs
présentés ci-dessus.

**Limites.**

- T n'est pas un temps de réaction : notre modèle est du second ordre (relaxation
  τ = 0,5 s), ce qui ajoute un retard que le modèle du premier ordre de Tordeux n'a pas. Les
  deux T ne se comparent donc pas directement.
- L'ajustement porte sur un seul protocole (N = 60, sec) et trois graines, la validation
  sur deux autres effectifs du même protocole ; la seule foule initiale déplaçait déjà les
  moyennes sans règle de 15 %.
- Le meneur est cherché en ligne droite, sans tenir compte des murs (revue de #58). Près
  des angles du goulot, un agent peut ralentir derrière un agent déjà engagé de l'autre côté
  de l'angle. L'étalonnage de T inclut cet effet. Il faudra le traiter avant de généraliser
  la règle à la piscine, au moins en restreignant les meneurs à la même population (eau ou
  plage), puisque le bord du bassin est un mur.
- Ce réglage corrige un écart de débit sur le goulot sec. Il ne dit rien, à lui seul, des
  temps d'évacuation de la piscine ni de la robustesse des effets relatifs : l'un et l'autre
  restent à mesurer sur le scénario cible (revue de Lenny sur #56).

**À décider par l'équipe.** Si la proposition est acceptée, la même règle et le même T
s'appliquent à tous les milieux, eau comprise, puisque T est un trait de comportement et
non une propriété du sol. Il faudra alors l'ajouter aux paramètres du couloir et de la
piscine. Si elle est refusée, `temps_espacement: null` (ou l'absence de la clé) rend au
banc le modèle sans réglage.

---

## 2026-10-21 — Mesurer le débit d'un goulot sec sur le protocole de Seyfried (E0)

**Décision.** Avant toute campagne piscine, on compare le modèle à une mesure connue :
le débit spécifique J_s = ΔN/(Δt·b) d'un goulot, sur le protocole de
Seyfried et al. (2009, tableau 2, vérifié sur le texte de l'article). Le banc
(`scenarios/goulot.py`, `experiments/goulot.yaml`) reprend la géométrie et l'état initial :
goulot de 2,8 m, largeur b de 0,8 à 1,2 m, 60 personnes sur un réseau hexagonal à
3,3 pers/m² dont le centre est à 3 m de l'entrée, comptage à 0,4 m dans le goulot. La
dynamique est celle du modèle, sans réglage : disques de 0,2 m, vitesse souhaitée de
1,34 m/s (Weidmann), τ = 0,5 s.

**Estimateur (revue de Lenny).** Le débit est calculé **comme dans la publication** (§ 3.1 et
légende du tableau 2) : J_s = ΔN/(Δt·b), où Δt sépare le premier et le dernier passage à
0,4 m, et ΔN est le nombre de personnes (colonnes « ΔN = 20, 40, 60 »). L'intervalle ne
contient que ΔN − 1 écarts : compter ΔN − 1 donnerait 1,7 % de moins pour N = 60, mais on
suit la publication puisqu'on s'y compare. La première version mesurait les 80 % centraux
des passages, un autre estimateur : à graine 1, b = 0,8 m, 3,44 contre 3,57 pers/(m·s)
(revue). Il reste affiché comme diagnostic.
Commande : `viscocrowd etalonner-goulot experiments/goulot.yaml`.

Chaque simulation est classée dans un régime, et seul un **écoulement** donne un débit.
Une foule qui ne passe pas en 60 s est **bouchée** ; une foule entièrement passée avec
moins de trois passages est **insuffisante** ; une trajectoire où la projection a manqué sa
tolérance est **non convergée**, donc inexploitable. Moyenner ces débits avec les autres
mélangerait des régimes différents.

**Corrections de la revue de Shaleena (#56).**

- *Non-convergence.* La projection était stricte : un seul pas non convergé levait une
  exception et faisait perdre toute la campagne. Elle est désormais permissive, et la
  simulation est classée « non convergée ».
- *Masque du guidage.* Il est construit au plus petit rayon tiré. Avec le rayon nominal, un
  petit agent plaqué contre un mur pouvait recevoir une direction nulle, et la foule aurait
  été comptée bouchée sans arche.
- *Foule initiale symétrique.* Un tri stable sur x seul prenait toujours les rangées basses :
  pour N = 60, quatre rangées de 8 et quatre de 7, de part et d'autre de l'axe. Le réseau a
  maintenant un nombre impair de rangées centrées sur l'axe, et les nœuds sont pris par
  paires symétriques, à un agent près quand N l'impose. Les mesures ci-dessous sont celles
  de cette foule.
- *Références.* La référence de Seyfried n'est affichée que pour le N qu'il a mesuré (20, 40
  ou 60), puisque son débit dépend de N.
- *Doublons.* Les largeurs ou graines en double sont refusées, et les graines par défaut
  (celle du YAML et les deux suivantes) sont toujours distinctes.
- *Coût.* Le champ de guidage est calculé une fois par largeur, au lieu d'une fois par
  simulation.
- *Duplication.* La salle E0 et le couloir partagent `geometry/bande.py` : contrôles
  d'entrée (dont l'instant t, que la salle ne vérifiait pas), projection et violation.

**Corrections de la revue de Lenny (#56).**

- *Estimateur.* Le débit comparé est celui de la publication (voir « Estimateur »
  ci-dessus) ; toutes les mesures ci-dessous sont refaites avec lui.
- *Bruit initial.* Le bruit est tiré sur x et y : un centre bouge d'au plus √2·bruit, et deux
  voisins obliques se rapprochent d'au plus 2√2·bruit. L'ancienne borne a − 2·bruit ne
  valait que pour des voisins alignés sur un axe. Avec la graine 5 et un bruit de 0,09 m,
  elle laissait 3,3 cm de recouvrement initial, que la projection aurait réparé en silence
  en modifiant le protocole. La borne est désormais a − 2√2·bruit ≥ 2 r_max. Un test vérifie
  ce cas, ainsi que l'absence de recouvrement sur 30 graines juste sous la borne.
- *Portée.* Les conclusions sont limitées à ce que le banc mesure (paragraphe « Portée »). Une première géométrie, union de la salle et du goulot
réduits d'un rayon, donnait un coin vif à chaque angle d'entrée. La foule s'y bouchait
toujours (3 graines sur 3) à b = 0,8 et 1,0 m, en arches statiques. Un bruit sur la direction
(processus d'Ornstein-Uhlenbeck, σ jusqu'à 0,3 rad) ne les cassait pas. Le mur percé est
désormais fait de deux blocs repoussés exactement, coins arrondis compris, comme le pilier
de G2 : **plus aucun bouchage**, sur aucune largeur. Le bouchage venait donc d'un artefact de
la géométrie et non de la foule ; ce n'était pas un résultat.

**Mesure** (graines 1 à 3, foule symétrique, 223 s ; 15 écoulements sur 15, aucune
non-convergence) :

| b (m) | 0,8 | 0,9 | 1,0 | 1,1 | 1,2 |
| --- | --- | --- | --- | --- | --- |
| J_s simulé, estimateur de Seyfried | 2,99 ± 0,10 | 3,94 ± 0,27 | 4,13 ± 0,52 | 4,37 ± 0,19 | 4,96 ± 0,19 |
| diagnostic : 80 % centraux | 2,82 ± 0,11 | 3,84 ± 0,27 | 4,01 ± 0,58 | 4,29 ± 0,21 | 4,93 ± 0,21 |
| Seyfried, N = 60 | 1,61 | 1,86 | 1,90 | 1,93 | 1,97 |

Le débit croît avec b comme dans l'expérience, mais il vaut **1,9 à 2,5 fois** la mesure.
L'estimateur central sous-estimait le débit de Seyfried de 0,03 à 0,17 pers/(m·s) selon b :
l'écart n'est pas constant, d'où l'importance d'employer le même estimateur. Avec la première
foule, asymétrique, l'estimateur central donnait 3,33 à 4,51 : changer seulement la
disposition initiale déplace ces moyennes de trois graines de 15 % au plus. Trois graines
ne suffisent donc pas à une conclusion fine ; les campagnes en demanderont au moins 10
(spec § 4).

**Analyse.** Le modèle n'a pas de relation vitesse–espacement : un agent marche à sa vitesse
souhaitée jusqu'au contact, que seule la projection arrête. Rien ne le fait ralentir
derrière celui qui le précède. Au contact et à 1,34 m/s, deux disques successifs ne sont
séparés que de 0,4/1,34 ≈ 0,3 s. Le débit mesuré par Seyfried implique des écarts environ
deux fois plus grands. Agrandir le rayon a une portée limitée : à 3,3 pers/m², le réseau
initial interdit r > 0,27 m. Baisser la vitesse souhaitée fausserait la marche libre
(1,34 m/s, Weidmann).

**Portée de la conclusion (revue de Lenny).** E0 révèle un écart de débit sur ce banc, et
seulement sur ce banc. Il n'établit ni un biais des temps d'évacuation de la piscine, que
peuvent dominer la marche dans l'eau, la durée et la capacité des franchissements ou une
porte alimentée par intermittence, ni la robustesse des effets relatifs entre
configurations (sec / mouillé, L, a_max), qu'un changement de dynamique peut aussi
modifier. L'un et l'autre restent à mesurer sur le scénario cible. Le choix d'un réglage
relève du groupe ; il est proposé dans #57, avec des mesures. Ce banc ne règle rien, il
mesure.

---

## 2026-10-21 — Simuler l'évacuation complète de la piscine (jalon 4)

**Décision d'implémentation.** `scenarios/piscine.py` enchaîne quatre états par agent :
EAU → FRANCHISSEMENT → PLAGE → SORTI. Les agents dans l'eau et sur la plage sont actifs : guidage
de leur côté, pas libre des milieux, projection. Un agent à moins de `portee` du point
d'attente d'un site **libre** l'occupe et reste immobilisé sur le bord pendant la durée du
site ; il est réintroduit au point d'arrivée **dès qu'il est libre**, et le site reste
occupé jusque-là (capacité 1, spec § 2.7). La porte est un **état absorbant**, proposé dans
l'issue #11 : l'agent qui passe sa ligne est retiré, et son instant de sortie est interpolé.
Franchissements et sorties sont archivés comme événements dans les métadonnées, et l'état de
chaque agent à chaque instant dans un tableau `etats` de l'archive, avec sa légende.

**Corrections de la revue de Shaleena (#55).**

- *Cohérence vérifiée à chaque pas.* La première version testait que les quatre effectifs
  somment à N, ce qui est toujours vrai : `etat` a N éléments. Désormais, chaque site occupé
  doit l'être par un agent en franchissement, et chaque agent en franchissement doit occuper
  exactement un site. Un agent EAU doit avoir son centre dans le bassin, un agent PLAGE hors
  du bassin. Chaque incohérence construite à la main est détectée par un test.
- *Déplacement mesuré.* Le contrôle de Δt ne portait que sur la vitesse souhaitée, alors que
  la projection peut déplacer un agent plus vite. Comme dans le couloir, le déplacement
  réellement mesuré doit rester sous r/5 par pas ; c'est ce qui garantit qu'aucun centre ne
  franchit le bord du bassin.
- *Attribution des sites.* Le premier agent par indice prenait le site, même si un autre en
  était plus proche. Les couples (agent, site) à portée sont maintenant servis du plus proche
  au plus loin : l'ordre de sortie dépend des positions, pas de la numérotation.
- *Coins du bassin.* Les points d'attente des premiers sites de deux côtés voisins sont à
  0,15 m : un agent peut y être à portée de deux sites, mais l'attribution ne lui en donne
  qu'un. Ce qui doit tenir partout est désormais contrôlé : deux agents immobilisés sur le
  bord, hors projection, ne se recouvrent pas (sites à 0,437 m au plus près, contre un
  diamètre de 0,4 m).
- `temps_evacuation` délègue à `Sorties`, qui refuse une fraction hors de ]0, 1] ; des
  `durees`, `parametres_milieux` ou `geometrie` donnés en liste lèvent `ValueError`.

**Ce qui n'a pas marché d'abord.** Avec une portée de 0,1 m, 6 agents sur 100 ne sortaient
jamais : deux agents serrés de part et d'autre d'une échelle se touchaient exactement au point
d'attente et s'y bloquaient mutuellement, à 0,200 m chacun, sans pouvoir l'atteindre. La
portée vaut désormais 0,25 m, la demi-largeur d'une échelle. Elle doit rester sous la moitié
de l'espacement du rebord : le long d'un côté, un agent n'est alors à portée que d'un site.

**Mesures** (`experiments/piscine.yaml`, 100 agents, 5 graines ; refaites après les corrections de revue, inchangées à l'arrondi près, sans déclenchement du contrôle de déplacement). t₅₀ = 34,1 ± 0,8 s,
t₉₀ = 42,3 ± 0,5 s, t₁₀₀ = 46,8 ± 1,0 s ; 14 agents en moyenne sortent par les échelles ;
attente maximale sur un site occupé de 1,8 à 5,4 s ; recouvrement ≤ 10⁻⁶ m, parois à
7·10⁻¹⁶ m, aucune non-convergence ; 5 à 9 s de calcul. Les tests vérifient sur 20 agents que
les états ne reviennent jamais en arrière, qu'il y a exactement un franchissement par agent,
d'une durée au moins égale à celle du site, sans chevauchement sur un même site, et qu'un
agent sorti ne revient pas.

**À étalonner (E0).** Le débit à la porte entre t₁₀ et t₉₀ vaut 3,55 ± 0,25 pers/m/s, au-dessus
du débit de goulot de la littérature (1,2 à 1,9). Rien ne prouve encore que la porte soit
saturée : c'est l'objet de l'étalonnage E0, sur un goulot sec alimenté en continu.

---

## 2026-10-21 — Définir la géométrie commune de la piscine et son guidage jusqu'à la porte (C6)

**Décision (proposée dans #26, à valider par l'équipe).** `geometry/piscine.py` reprend les
dimensions de la maquette `DimensionsPlan` : bassin de 25 × 12,5 m, emprise de 48 × 20,5 m,
porte de 1,2 m au milieu du mur de droite. Le bord du bassin est un mur pour les deux
populations ; on ne le passe que par un **site de franchissement** : deux échelles sur les
grands côtés, à 90 % de leur longueur, et 118 sites de rebord, un tous les 0,6 m, hors coins
et échelles. Le côté d'un agent se lit sur son centre ; la plage est l'union de l'emprise
réduite d'un rayon et du couloir de la porte (projection exacte sur une union de convexes),
puis le bassin est repoussé comme un obstacle. `CartePiscine` (dans `model/`) donne EAU dans
le bassin, MOUILLE à moins de L = 3 m de son bord, SEC au-delà. Toutes les valeurs passent
par la configuration : rien n'est figé dans le code.

**Contrôles de géométrie.** Pour chaque rayon, les plages doivent mesurer au moins
un diamètre, le bassin et la porte davantage. Le guidage refuse un site dont le
point d'attente dans l'eau ou d'arrivée sur la plage est inadmissible, avant tout
rabattement sur la grille. Les champs refusent aussi les tableaux dont la forme
diffère de celle de la grille. Ces contrôles couvrent les contre-exemples de revue.

**Guidage.** Deux champs de Fast Marching. Sur la plage, `φ_plage` est le temps jusqu'à la
porte. Dans l'eau, chaque site est une source de temps initial `T_site + φ_plage(arrivée)` :
`φ_eau` est le temps total jusqu'à la porte, et chaque point choisit le site qui le
minimise. Le Fast Marching accepte pour cela des temps initiaux aux sources.

**Mesures** (`tests/test_piscine_geometrie.py`). Les champs se calculent en 0,20 s (pas de
0,1 m). Le bassin étant convexe, le temps exact depuis un point de l'eau est le minimum, sur
les sites, de la nage en ligne droite plus le temps restant : `φ_eau` le retrouve à 0,182 s
près au plus (0,108 s au pas de 0,05 m), en le surestimant, sur 200 points. Sur une grille de
départs, la part qui choisit une échelle vaut 0 % si T_échelle ≥ T_rebord = 4 s, 14,7 % pour
2 s et 36 % pour 0 s : le partage **émerge** des durées et de la géométrie (spec § 2.6).

**Limites.** Le champ est statique : il ignore l'attente devant un site occupé. Aux montants
de la porte, l'union de rectangles est un peu plus stricte que l'ensemble exact. Les vitesses
de C6 (eau 0,69 m/s, mouillé et sec 1,34 m/s) et les durées (4 s et 2 s) sont la proposition
de #26, à confirmer.

---

## 2026-10-21 — Imposer l'obstacle dans la projection et l'intégrer au banc de couloir (G2/G5)

**Décision.** Un obstacle rectangulaire devient une contrainte du domaine, comme une paroi :
`ObstacleRectangle.repousser` ramène tout centre qui le chevauche au bord du rectangle
gonflé d'un rayon, aux coins arrondis. L'extérieur d'un rectangle n'est pas convexe, mais
cette projection est explicite et exacte. `Couloir` projette les parois puis les obstacles ;
ce second pas reste exact pour les parois tant qu'un diamètre d'agent sépare chaque obstacle
des parois et des autres obstacles, ce que le scénario vérifie avant le calcul.

Le guidage seul ne suffisait pas : mesuré sur le banc, des agents **touchent** le pilier
(distance au pilier égale au rayon à 10⁻¹⁶ m près), poussés par leurs voisins. Sans la
contrainte, rien n'aurait empêché l'un d'eux d'y entrer.

**Configuration.** Le scénario `couloir` déclare désormais `guidage` (`aval` ou `eikonal`),
`pas_guidage` et `obstacles` dans son YAML, sans valeur implicite. Des obstacles exigent le
guidage eikonal. Au-delà de la section de sortie, où le champ est nul, les agents reprennent
la direction (1, 0) pour continuer en aval comme dans le banc G1.

**Compatibilité de relecture.** Les anciennes archives v1 sans les trois champs
de guidage restent affichables comme banc analytique sans obstacle. Cette adaptation
est limitée à la lecture, ne modifie pas les métadonnées et ne masque pas un champ
manquant dans une archive moderne. Les nouveaux YAML restent explicites.
Les méthodes publiques de projection et de violation d'obstacle refusent aussi
les rayons non finis ou non positifs, même si la population est vide.

**Mesures** (`experiments/couloir_obstacle.yaml`, pilier de 1 × 1 m au milieu de la bande
mouillée, Δt = 0,01 s, 16 s). 24 agents sortis sur 24, 12 de chaque côté ; recouvrement
maximal 9,9998·10⁻⁷ m pour une tolérance de 10⁻⁶ m ; violation des parois et du pilier
5,6·10⁻¹⁷ m ; aucune non-convergence (87 balayages au plus) ; premier et dernier passage
à 7,177 et 9,380 s, contre 7,225 et 9,228 s sans pilier. Sans obstacle, le guidage eikonal
redonne la trajectoire du guidage analytique **bit à bit**. Calcul : 1,1 s.

**Portée.** Valeurs illustratives, comme le banc sans obstacle. Le partage 12/12 vient de la
symétrie du pilier et de la population ; il ne mesure encore aucun arbitrage entre milieux.

---

## 2026-10-21 — Calculer le guidage par Fast Marching et contourner un obstacle (G2)

**Décision d'implémentation.** `model/eikonal.py` résout `|∇φ| = 1/F` par Fast Marching
du premier ordre sur une grille régulière, écrit par le groupe (spec § 2.6). La vitesse `F`
est la vitesse souhaitée du milieu sous chaque nœud ; un obstacle est un ensemble de nœuds
où `F = 0`, retirés jusqu'à une marge égale au rayon des agents pour que le champ guide les
centres sans que les disques touchent l'obstacle. La direction est `−∇φ/|∇φ|`, prise par les
mêmes différences amont que le schéma puis interpolée bilinéairement aux positions.

**Options écartées.** Un gradient centré mélange les deux côtés d'une crête, et donne un
vecteur nul derrière un obstacle symétrique : l'agent pousse alors contre la face. Le
gradient amont choisit toujours le voisin d'indice inférieur en cas d'égalité, ce qui brise
la symétrie de façon déterministe. Un schéma d'ordre 2 n'a pas été retenu : l'ordre 1 est
exact sur le cas couloir et suffit aux détours mesurés ; il reste une amélioration possible.

**Mesures** (`tests/test_eikonal.py`). Couloir sec/mouillé/sec : `φ` égale l'intégrale de
`1/F` à 10⁻¹³ près et la direction reproduit exactement `direction_aval` de G1. Source
ponctuelle : erreur maximale 0,103 ; 0,062 ; 0,037 s pour h = 0,1 ; 0,05 ; 0,025 m, direction
à 3,6° au pire au pas le plus fin. Ombre d'un obstacle de 1 × 1,5 m : erreur maximale 0,131 ;
0,090 ; 0,050 s sur environ 11 s de parcours. Le schéma surestime `φ` (écart minimal mesuré
−3·10⁻¹⁴ s). Un agent de rayon 0,2 m guidé à 1,5 m/s contourne l'obstacle sans le toucher
(marge minimale 1,9 cm), y compris depuis l'axe de symétrie, et arrive 0,34 s après le temps
du contour à vitesse constante, soit environ `τ` = 0,3 s de mise en vitesse. Un groupe de
12 agents en contact contourne aussi l'obstacle, avec 6,7 cm de marge et aucune
non-convergence. Coût : 0,16 s pour les 99 086 nœuds de l'emprise de la piscine à h = 0,1 m.

**Limites.** Dans `model/eikonal.py`, l'obstacle n'est qu'une zone que le guidage évite ;
le banc de couloir l'ajoute aussi à la projection (entrée suivante). Le champ est statique ;
il ne tient compte ni de la densité ni de la capacité des franchissements (P3). Un agent hors
de la grille reçoit la direction du bord le plus proche ; un agent au cœur de la sortie reçoit
une direction nulle. La géométrie piscine (C6) reste à raccorder.

**Correction après revue de la PR #43, le 21 octobre (Lenny).** Le départage amont aux
nœuds ne suffisait pas : l'interpolation pouvait moyenner deux directions opposées et
immobiliser un agent accessible. Sur une grille de pas 1 m, avec des sorties en x = 0 et
x = 4 m, le point (2,5 ; 0,5) recevait une direction nulle. Un agent au repos en
(4,5 ; 0,125) devant l'obstacle [5,6] × [-0,5,0,5], avec h = 0,25 m et une marge de
0,25 m, restait également immobile pendant les 10 s du test.

Lorsque deux gradients non nuls qui contribuent à l'interpolation forment un angle
obtus (produit scalaire normalisé < −10⁻¹²), le guidage choisit maintenant le gradient
du nœud contributeur de plus petit temps de parcours. Les égalités sont départagées
dans l'ordre fixe des quatre nœuds. Les poids nuls sont exclus : un nœud de sortie ne
récupère donc pas artificiellement la direction de ses voisins. Ailleurs, l'interpolation
bilinéaire est conservée. Ce choix local évite l'annulation de branches opposées ; ce
n'est pas une garantie d'optimalité du chemin continu ni une contrainte dure d'obstacle.

Les régressions couvrent deux sorties selon chacun des axes, les perturbations de
position de ±10⁻¹⁰ m autour du point d'annulation et le détour d'un agent initialement
au repos entre les nœuds. Le test du groupe mesure aussi toutes les distances entre
paires, indépendamment des diagnostics de la projection : recouvrement maximal
9,99189 × 10⁻⁷ m, marge à l'obstacle 6,689 cm, 12/12 arrivés. L'évaluation des directions
de 500 agents coûte environ 0,21 ms par appel sur le poste de revue (médiane de trois
séries de 1 000 appels, Python 3.14.4) ; les temps dépendent de l'environnement.

---

## 2026-10-21 — Relire le couloir à partir des archives

**Réalisation (PR #37).** La vue du couloir lit les positions, rayons et instants du
NPZ sans appeler le simulateur. Lire/Pause et le curseur servent à examiner un contact
ou une transition ; les exports GIF/PNG permettent de partager la démonstration sans
environnement graphique. Le compteur reprend l'observable de passage et ne prétend
pas mesurer une évacuation définitive. Les paramètres affichés restent illustratifs.

L'échantillonnage de la lecture utilise le dernier instant archivé inférieur ou égal
au temps demandé, même pour des archives irrégulières ; le dernier instant est inclus
dans le GIF. La résolution du GIF est fixée explicitement : un test a révélé sa dépendance
aux réglages globaux des figures scientifiques. Les contrôles de lecture sont testés
sans fenêtre et les exports inspectés ; la fenêtre native reste à essayer sur les postes.

---

## 2026-10-21 — Mesurer l'évacuation définitive a posteriori, sans retirer d'agent (#11)

**Décision.** Un agent est **sorti** quand son dernier passage à travers le segment de sortie
est sortant, qu'il termine du côté extérieur et qu'il n'est plus revenu du côté intérieur
après ce passage, même hors porte ; son instant de sortie est celui de ce dernier passage
(`observables/sortie.py`). La mesure est calculée **hors ligne** sur la
trajectoire archivée, comme les autres observables. « Ne revient plus » s'entend jusqu'au
dernier instant enregistré.

**Options considérées.** L'issue #11 proposait un état absorbant (retirer l'agent de la
simulation) ou un marquage sans retrait. Les deux portent sur le **scénario**, et le choix
change le temps d'évacuation mesuré si un agent sorti peut revenir gêner la porte. Calculer
la sortie a posteriori livre une première mesure sur les archives à population fixe.
Un retrait effectif devra préserver l'historique et les identités ou adapter le format ;
il reste à décider avec la géométrie de la sortie piscine (P5). Cette brique ne clôt pas
l'issue #11 sur l'état de sortie du scénario.

**Mesures.** Un agent qui traverse, revient et retraverse compte 3 passages, un flux net de 1
et **une** sortie, au troisième passage. Sur 50 marches aléatoires autour d'une porte avec
refoulements, `n_sortis(t)` est croissant, borné par N, et non encore classés sortis + sortis = N à chaque
instant ; un agent compté sorti reste dehors à tous les instants suivants. Sur le banc de
couloir sans blocage, les 24 sorties coïncident avec les 24 passages ; dernier agent sorti à
9,228 s. Les quantiles `temps_evacuation(0,5)` et `(0,9)` donnent t₅₀ et t₉₀, moins
sensibles à un retardataire que le maximum.

Le complément du classement final ne mesure pas la population géométriquement à
l'intérieur : avant un refoulement, un agent peut être dehors sans être classé sorti.
La revue de #47 ajoute les retours hors porte et le rejet des temps/positions invalides ;
un passage antérieur à la dernière présence intérieure n'est pas une sortie définitive.

**Suivi (P5).** L'état absorbant avec retrait au moteur a été acté (#55, #81) et le repère `N / (J w)` confronté au goulot et à la piscine avec le débit maximal de Weidmann, J = 1,225 (décision du 7 novembre 2026, actée par la revue de #105, #11).

---

## 2026-10-21 — Coupler la foule guidée aux milieux et à l'exclusion

**Réalisation (suivi #34).** Le banc `experiments/couloir.yaml` initialise une grille
de disques perturbée par une graine explicite, avec une marge garantissant son admissibilité.
Le guidage vers l'aval, la carte par bandes et le pas libre des milieux alimentent ensuite
l'exclusion existante en mode strict. Aucun paramètre de scénario n'est implicite.

On exige Δt ≤ min(τ) pour une relaxation monotone sans saturation, puis un déplacement
souhaité et mesuré par pas ≤ rayon/5, comme garde-fou pratique contre les pas trop grands.
La convergence est testée séparément : la trajectoire d'un agent en milieu uniforme
approche à l'ordre 1 la solution `x(t) = x₀ + s [t − τ (1 − exp(−t/τ))]` sans saturation.

**Mesures du démonstrateur.** 24 agents, Δt = 0,01 s, 14 s simulées : 24 passages distincts
de la section x = 12 m, entre 7,225 et 9,228 s ; recouvrement maximal 9,99457·10⁻⁷ m,
aucune non-convergence et aucune violation de paroi. Des contacts ont effectivement lieu.
Les différences de vitesse et d'adhérence entre bandes sont illustratives et ne permettent
pas d'attribuer séparément un effet à l'adhérence ; ce n'est pas une campagne E0–E4.

---

## 2026-10-21 — Requalifier le « jeu des contacts mutuels » et mesurer le jeu local (#10)

**Diagnostic corrigé.** Le jeu de 1,7·10⁻³ m du triangle (entrée du 12 octobre) n'est pas
un défaut de position propre aux corrections simultanées de Jacobi. Après le choc, les trois
disques gardent une **vitesse sortante** de 3,7·10⁻⁴ m/s : la projection s'arrête dès que le
recouvrement passe sous la tolérance, une poussée infime le fait repasser au-dessus au pas
suivant, et un balayage le corrige au-delà de ce qu'il était. La relecture `v = Δx/Δt`
transforme ces quelques 10⁻⁷ m en vitesse, que rien n'amortit dans ce test sans frottement :
le jeu croît **linéairement** avec le temps (6,47·10⁻⁴ m/s sur le côté, constant entre
0,2 et 3,6 s après le choc).

| Mesure (v₀ = 1 m/s) | Valeur |
|---|---|
| Vitesse résiduelle, Δt = 10⁻³ puis 5·10⁻⁴ s | 3,7·10⁻⁴ puis 7,1·10⁻⁴ m/s, soit 0,15 à 0,37 × tolérance/Δt |
| Jeu à 2000 pas, tolérance 10⁻⁶ / 10⁻⁷ / 10⁻⁸ m | 1,0·10⁻³ / 6,5·10⁻⁵ / 4,1·10⁻⁶ m |
| Avec un désir vers le centre (τ = 0,5 s) | recouvrement résiduel 8,1·10⁻⁷ m, aucun jeu |

La « saturation en Δt » venait du protocole à **2000 pas fixes** : la vitesse parasite double
quand Δt est divisé par deux, mais la durée simulée est divisée par deux aussi.

**Jeu local, première étape de l'issue.** Foule de 60 agents (rayons 0,18 à 0,22 m)
poussée contre une paroi à 1,5 m/s puis arrêtée, paramètres du sec du couloir, tolérance
10⁻⁶ m. Les mesures initiales annonçaient 8,2·10⁻⁶ m puis 2,2·10⁻⁶ m de jeu moyen
après l'arrêt pour Δt = 0,01 puis 0,005 s. **La revue ne reproduit pas cette décroissance** :
deux exécutions donnent les valeurs suivantes, avec les mêmes dépendances figées
(macOS arm64, Python 3.14.4, NumPy 2.5.3, SciPy 1.18.1).

| Δt (s) | Paires proches | Jeu moyen (m) | Jeu maximal (m) | Indicateur 2 × jeu / diamètre |
|---|---|---|---|---|
| 0,01 | 101 | 7,576·10⁻⁶ | 9,011·10⁻⁵ | 3,776·10⁻⁵ |
| 0,005 | 101 | 4,272·10⁻⁵ | 8,458·10⁻⁴ | 2,130·10⁻⁴ |

Le ratio des jeux moyens vaut 0,177, contre un seuil de test supérieur à 3.

**Diagnostic après la revue : forte sensibilité à de petites perturbations.** Déplacer un seul agent
de 10⁻¹² m au départ écarte les trajectoires de plus de 10⁻⁶ m dès les premiers chocs
(t ≈ 1,7 s), puis de 9,1·10⁻⁵ m à la fin pour Δt = 0,005 s : une amplification de 10⁸.
Cette sensibilité rend plausible une influence des arrondis entre environnements,
mais elle n’isole pas leur rôle exact et ne démontre pas un chaos dynamique. Le nombre de paires
à moins de 1 mm reste stable (101 et 102), mais leur partage entre contacts effectifs (jeu de
l'ordre de la tolérance) et quasi-contacts (10⁻⁵ à 10⁻³ m) change, et le jeu moyen avec lui :

| Δt = 0,005 s (x86-64) | Quasi-contacts (≥ 10⁻⁵ m) | Jeu moyen (m) |
|---|---|---|
| sans perturbation | 8 | 2,2·10⁻⁶ |
| un agent déplacé de +10⁻¹² m | 11 | 1,2·10⁻⁵ |
| un agent déplacé de −10⁻¹² m | 31 | 3,85·10⁻⁵ |

La dernière ligne retrouve l'ordre de grandeur de la revue. Sur quatre graines, le nombre de
quasi-contacts varie de 3 à 68. Même restreint aux paires sous 10 × tolérance, le jeu ne suit
aucune loi en Δt, et la sélection dépend elle-même de la tolérance. **L'hypothèse d'une
décroissance en Δt² est donc réfutée, pas assouplie** : le jeu moyen n'est pas une observable
de convergence. Le test lent qui la portait est remplacé par un test qui vérifie la sensibilité
aux arrondis (écart final > 10⁻⁶ m pour une perturbation de 10⁻¹² m) et le maintien de plus de 80 paires proches, sans garantir les mêmes arêtes
du réseau de contacts. L'indicateur sans dimension est de l'ordre de 4·10⁻⁵ à Δt = 0,01 s sur x86-64.
Son interprétation comme
variation relative de densité suppose une dilatation isotrope homogène, non vérifiée ici.
Les paires sont sélectionnées à moins de 10⁻³ m du contact : les vides entre groupes
ne sont pas mesurés. Aucune densité de référence ni incertitude de Voronoï/comptage
n'est évaluée ; ce résultat ne permet pas de déclarer le biais au goulot négligeable.

**Décision : caractériser avant de modifier le moteur.** Ces bancs motivent la poursuite
de la piste 1, mais n'écartent pas définitivement les pistes 2 (sous-relaxation) et 3
(résolution locale exacte) pour d'autres configurations. Les
tests vérifient désormais le triangle tangent à 10⁻⁵ m près (au lieu de 3·10⁻³ m),
la dépendance à la tolérance, l'absence de jeu sur le triangle sous poussée et l'indicateur
de jeu local ; `TestNonInterpenetration` reste inchangé. La revue de #48 conserve #10
ouverte : il reste à mesurer le biais de densité, statistiquement sur plusieurs graines et
avec l'observable de densité elle-même (M1), sur la géométrie cible. Le rapport présente
ces résultats comme des mesures de jeu, avec cette limite.

**Conséquence pour les campagnes.** Choisir la tolérance telle que `tolérance/Δt` reste petit
devant les vitesses étudiées. Le coefficient observé sur le triangle suggère un ordre
de grandeur de 4·10⁻⁵ m/s pour 10⁻⁶ m et Δt = 0,01 s ; ce n'est pas une borne universelle.
Mesurer le biais de densité du scénario cible avant les campagnes et étudier sa
sensibilité au pas, à la tolérance et à la population.

---

## 2026-10-21 — Valider le guidage sur un couloir prolongé en aval

**Décision d'implémentation (G1, suivi #34).** Le premier banc guidé est un couloir
rectiligne sans obstacle : paroi amont en x = 0, parois latérales en y = ±largeur/2,
section de sortie en x = longueur. Les parois latérales et le mouvement se prolongent
en aval. Les agents ne sont pas retirés à la sortie : on peut mesurer un passage avec
l'observable existante sans préjuger de l'état absorbant du futur scénario (#11).

La direction est (1, 0). C'est la direction analytique du champ de temps de parcours
quand la vitesse positive ne dépend que de x. Ce cas ne remplace pas le calcul eikonal
avec obstacles de G2. La carte par bandes attribue une frontière à la zone de droite ;
le milieu sous le centre est lu au début du pas, conformément à #30. La géométrie
fournit aussi le segment de mesure et sera reprise par la relecture graphique.

**Portée.** Cette brique prépare le test couplé guidage/milieux/exclusion. Elle ne fixe
ni la géométrie commune de la piscine ni les paramètres physiques de C6 ; les valeurs
du banc devront être explicites dans son YAML, avec des tests de convergence séparés.

---

## 2026-10-21 — Séparer les effets du sol mouillé, un paramètre à la fois

**Contrat précisé en revue (#50).** Le banc exige SEC / MOUILLE / SEC, sans obstacle.
Chaque agent doit franchir l'entrée et la sortie de bande puis la section finale,
et le seuil de freinage doit être observé dans la bande. Sinon la comparaison est
refusée avant publication d'un tableau ou d'une figure : ne pas moyenner une
sous-population censurée. Le seuil utilise la consigne effective, facteur de vitesse
inclus ; la distance est échantillonnée à un déplacement par pas près.

**Décision de protocole.** Le démonstrateur du couloir change à la fois `s`, `τ` et `a_max`
dans la bande mouillée : ses mesures ne permettent d'attribuer un effet à aucun d'eux.
`viscocrowd comparer-mouille` part d'une référence où le mouillé est identique au sec, puis
reprend un seul paramètre du mouillé à la fois, et deux combinaisons. Même population, mêmes
cinq graines pour toutes les variantes ; les retards sont appariés graine par graine.

**Mesures** (24 agents, Δt = 0,01 s, graines 20262027 et 1 à 4, écart-type ≈ 0,003 s) :

| Variante | t₅₀ (s) | Traversée (s) | Freinage (m) | Contacts (paires·s) |
|---|---|---|---|---|
| Référence (mouillé = sec) | 7,082 | 2,672 | 0,01 | 0 |
| Relaxation seule | 7,083 | 2,677 | 0,01 | 0 |
| Adhérence seule | 7,082 | 2,672 | 0,01 | 0 |
| Vitesse seule | 8,368 | 3,860 | 0,53 | 65 |
| Vitesse + adhérence | 8,324 | 3,816 | 0,73 | 63 |
| Complet (démonstrateur) | 8,223 | 3,716 | 1,86 | 55 |

**Ce qu'on en tire.** À vitesse souhaitée constante, `τ` et `a_max` n'ont aucun effet : ils
n'agissent qu'à travers un transitoire (changement de vitesse, virage, collision). La vitesse
seule retarde et comprime la file. L'inertie (adhérence faible, relaxation lente) allonge le
freinage et **réduit** la compression dans ce couloir droit. C'est l'inverse de l'hypothèse
inertielle, mais il n'y a ici ni virage ni goulot ; ce résultat oriente les campagnes vers les
situations qui demandent de tourner ou de s'arrêter. Figure 7 inscrite au manifeste et
reprise dans la section résultats du rapport.

---

## 2026-10-21 — Livrer la chaîne YAML et trajectoires persistées (C7)

**Réalisation.** La décision de séparation calcul/observables du 6 octobre est désormais
implémentée pour les bancs `bille_boite` et `tassement` (PR #32, issue #31).
L'archive NPZ v1 conserve les tableaux SI et des métadonnées JSON, avec tous les paramètres
effectifs, la graine et les versions Python/NumPy/ViscoCrowd. Le choix de tableaux numériques
et de JSON permet une relecture sans pickle. Un résultat non convergé n'est pas publié ;
les fichiers existants ne sont pas écrasés.

**Validation.** Deux exécutions du tassement (36 agents, Δt = 0,002 s, durée 2,5 s, graine 1)
produisent exactement les mêmes tableaux : 1 251 instants, recouvrement maximal
9,9998254·10⁻⁷ m, aucune non-convergence et aucune violation des parois. Les tests vérifient
aussi le rejeu à partir des paramètres archivés, la relecture et l'énergie calculée hors ligne.

**Limites.** Même environnement requis pour l'égalité exacte ; population fixe et historique
en mémoire. Le format ne constitue ni une reprise de calcul ni un état d'évacuation. Le futur
scénario piscine et les campagnes devront utiliser cette chaîne. Les bancs de production des
figures existantes restent inchangés ; aucune nouvelle figure du rapport n'est ajoutée.

---

## 2026-10-21 — Mesurer la densité par cellules de Voronoï (M1) et le biais de la tolérance (#10)

**Décision (proposée dans #19, confirmée par l'enseignant le 3 novembre : entrée du 10 novembre).** La densité suit Steffen & Seyfried (2010) :
`ρ_V = (1/|M|) Σᵢ |Cᵢ ∩ M| / |Cᵢ|`, et la vitesse `v_V = (1/|M|) Σᵢ |vᵢ| |Cᵢ ∩ M|`.
Les cellules sont bornées par la salle en ajoutant le reflet de chaque agent par rapport aux
quatre murs, ce qui est exact pour un rectangle. `scipy.spatial.Voronoi` calcule les cellules ;
le découpage par la zone de mesure, les aires et les moyennes sont écrits par le groupe.
Si Voronoï est refusé, `densite_comptage(x, zone)` (N dans M sur |M|) prend le relais ; il ne
demande pas de salle, sa signature diffère donc de `densite_voronoi(x, salle, zone)`.
`mesures_voronoi` rend densité et vitesse d'un même calcul de cellules, pour le diagramme
fondamental ; une boîte englobante évite de découper les cellules entièrement dans M ou
entièrement dehors.

**Limite de portée (revue de #53).** La salle doit être un rectangle aligné sur les axes,
avec tous les agents strictement dedans. Les reflets valent pour tout polygone convexe, mais
la salle du goulot n'est pas convexe et le couloir est ouvert en aval. Écarter les agents
sortis du rectangle y créerait un faux mur : les cellules voisines de la coupe seraient trop
grandes, et la densité sous-estimée. Avant M8, il faudra une zone de mesure loin de toute
coupe, ou un découpage des cellules par le vrai domaine.

**Validation** (`tests/test_densite.py`). Réseau carré de pas 0,5 m : 4 pers/m² exactement ;
réseau hexagonal de pas 0,4 m : `2/(√3 a²)` à 10⁻⁹ près ; salle entière : N/|salle|
exactement ; les cellules pavent la salle. Sur 300 nuages uniformes, Voronoï et comptage
retrouvent la densité moyenne, Voronoï 1,34 fois moins dispersé ; un agent qui entre dans la
zone fait sauter le comptage de 1/|M| et la densité de Voronoï de moins de 5 % de ce saut.

**Biais de densité dû à la tolérance (#10), essai exploratoire.** La sensibilité des
arrangements (#48) motive une comparaison appariée sur huit graines, sans démontrer un
chaos. Pour 60 agents poussés contre une paroi puis arrêtés, la première exécution
rapporte une différence moyenne de +0,0146 pers/m² et une erreur standard estimée de
0,034 entre les tolérances 10⁻⁶ et 10⁻⁹ m. Sur macOS arm64, la revue mesure +0,035154
et 0,059588 pers/m² : |moyenne| + 2 SE = 0,15433, au-dessus du critère 0,13 du test lent.
La conclusion initiale de borne à 1,3 % est retirée. Deux erreurs standard sur huit
graines ne donnent pas un intervalle garanti ; ne pas détecter de différence ne prouve
pas l'absence d'effet.

**Critère retenu.** La borne de 2 % n'était pas justifiée : avec huit graines, la
demi-largeur d'un intervalle à 95 % vaut déjà 1,2 à 2,2 % de la densité, selon
l'exécution. Le test lent vérifie désormais seulement qu'un **test de permutation exact**
sur les huit différences appariées (les 2⁸ = 256 choix de signes, sans hypothèse de
normalité) ne détecte pas de différence au seuil de 5 % : p = 0,633 sur x86-64 et 0,539
pour les mesures de la revue sur macOS. Le test est exact sous l'hypothèse nulle
d'**échangeabilité** des deux résultats d'une même graine, les graines étant indépendantes :
chaque différence est alors symétrique autour de zéro. C'est plus que la seule égalité des
moyennes (c'est l'hypothèse de `scipy.stats.permutation_test`, `permutation_type="samples"`).
C'est l'absence de détection à cet effectif, pas une borne, et ce diagnostic reste distinct
du futur critère de biais acceptable sur E0. Borner l'effet demandera plus de graines, sur la géométrie cible (goulot, E0) ;
l'issue #10 reste ouverte.

La revue corrige séparément les centres confondus ou fusionnés par Qhull : compter deux
fois une même cellule faussait aussi la vitesse uniforme. Ces entrées et les partitions
dégénérées sont refusées, toutes par `ValueError`, y compris une cellule non bornée. Une
direction de mesure n'est unitaire qu'à 10⁻⁹ près, la tolérance du guidage, désormais
partagée par `core.verifications`. Les 23 tests rapides de densité passent.

---

## 2026-10-21 — Assembler guidage et milieux au début du pas

**Décision d'implémentation (PR #30, suivi #26).** Le guidage fournit une direction
unitaire ou exactement nulle ; la carte fournit le milieu sous chaque agent. L'assemblage
forme `U = facteur_vitesse × vitesse_du_milieu × direction` puis applique l'accélération
bornée avant la projection. Une direction non nulle de norme différente de 1 (à 10⁻⁹ près)
est rejetée : accepter un gradient trop court modifierait silencieusement la vitesse voulue.

Le milieu est évalué en `xⁿ`, au début du pas explicite. Un changement de sol s'applique
donc au pas suivant. Découper le pas exactement à chaque frontière demanderait un contrat
géométrique supplémentaire ; ce n'est pas retenu dans cet assemblage. Le test de freinage
sec → mouillé mesure l'erreur en raffinant Δt, car le contraste d'adhérence l'amplifie.
Pour les valeurs illustratives du test, le point d'arrêt analytique est 0,540 m et l'erreur
reste sous `(8 m/s) × Δt` pour Δt = 2·10⁻³, 10⁻³ et 5·10⁻⁴ s.

**Portée.** Les valeurs de test ne sont pas une calibration. La géométrie, le vrai guidage
et les valeurs physiques restent suivis en C6/G1/G2 ; G3 n'est pas terminé. La classe
`model.milieu.ParametresMilieu` exige des valeurs complètes et valides ; la classe d'affichage
`ui.parametres.ParametresMilieu` accepte encore des champs non renseignés pour la maquette.
Leur raccordement reste à faire avec C6, sans rendre facultatifs les paramètres du moteur.
Cette entrée décrit le code intégré et ne présume pas une validation collective du modèle.

---

## 2026-10-19 — Donner une échelle commune au plan et éloigner la sortie

**Décision.** Remplacer les proportions libres du croquis par un dessin où une unité vaut
un mètre. `DimensionsPlan` rassemble les dimensions provisoires : bassin 25 × 12,5 m,
plages donnant une emprise de 48 × 20,5 m, échelle de 0,50 × 1 m, sortie de 1,20 m et rayon
humain de référence de 0,20 m. Une barre de 5 m et un disque de diamètre 0,40 m, placé
hors de l'emprise dans la légende, partagent les coordonnées du plan. Le panneau reprend
le rayon de référence, le nombre d'échelles et la largeur de sortie effectivement dessinés.

**Pourquoi.** Les symboles d'échelle et de sortie étaient trop grands par rapport aux
personnes envisagées. Une unité commune rend leurs proportions comparables, y compris
après un zoom ou un redimensionnement de la fenêtre.
Le bassin de 25 × 12,5 m reprend un format réel de piscine municipale, présent notamment
à La Plaine et Mourlon selon la [Ville de Paris](https://mairie15.paris.fr/pages/equipements-sportifs-13195).
Les plages conservent 3 m à gauche, 4 m en haut et en bas ; la distance du bord droit du
bassin au mur de sortie passe de 7 à 20 m. Elle réserve de la place au futur parcours
mouillé puis sec, y compris pour des personnes franchissant le rebord au lieu de l'échelle.
Cette longueur reste réglable avec `plage_sortie` et l'emprise totale en découle.
Une cote sur le plan rend cette distance lisible. Elle ne préjuge pas du temps d'évacuation.

Le panneau de paramètres est replié par défaut et accessible avec un bouton dans l'en-tête.
La vue récupère ainsi sa largeur sans réduire le bassin ni déformer les distances.
Un clic est retenu plutôt que le survol pour pouvoir laisser les valeurs affichées.
La bascule conserve les limites de zoom ; `afficher_parametres=True` ouvre directement
le panneau, notamment pour les exports. Aucun paramètre physique n'est modifié par ce bouton.

**Portée.** Ce sont des dimensions de travail pour l'interface, pas une calibration validée
par le groupe. La géométrie physique commune (C6) reste à définir et à raccorder au moteur.
Le plan reste sans population ni mouvement ; le cadre extérieur reste continu derrière
le symbole de sortie, conformément au croquis. La séparation entre sol mouillé et sol sec
et leurs effets sur les trajectoires ne sont pas encore implémentés dans cet aperçu.

---

## 2026-10-13 — Consigner le cadrage et la validation collective du jalon 2

**Cadrage.** Le statut du sujet, la trace disponible et les réponses encore manquantes sont
centralisés dans la [fiche de cadrage](validation-sujet.md#trace-de-validation).
Le complément de trace et les réponses de l'enseignant sont suivis dans
l'[issue #19](https://github.com/ViscoCrowd/ViscoCrowd-simulation/issues/19), cible au 19 octobre ;
elles conditionnent la mesure de densité et l'extension aux chutes, pas le jalon 3.

**Décisions collectives.** Les trois membres ont accepté Jacobi vectorisé et l'extrapolation
de Nesterov retardée, déclenchée après 80 balayages. Jacobi est retenu pour les meilleures
performances d'exécution observées avec NumPy, malgré davantage de balayages que Gauss-Seidel ;
cette justification concerne l'implémentation mesurée. Le rang 80 conserve le compromis mesuré
entre performance et respect du comportement de choc mou. Les performances pourront être
réexaminées pendant les campagnes de simulation si nécessaire.

**Portée scientifique.** L'algorithme recherche une configuration admissible à la tolérance
près, sans garantie générale d'optimalité euclidienne. Cela n'exclut pas un résultat exact dans
certains cas, notamment pour une paire isolée. Les limites de contacts multiples suivies dans
l'[issue #10](https://github.com/ViscoCrowd/ViscoCrowd-simulation/issues/10) restent à traiter.

**Conséquence.** Le socle du jalon 0 est livré, sa trace de validation reste à compléter.
Les jalons 1 et 2 sont validés avec les limites documentées ; les jalons 3 à 6 restent à
développer ou à finaliser. Les corrections [#16](https://github.com/ViscoCrowd/ViscoCrowd-simulation/issues/16)
et [#17](https://github.com/ViscoCrowd/ViscoCrowd-simulation/issues/17) sont requises avant le
jalon 3. Cette confirmation actualise le statut « à faire valider » de l'entrée du 12 octobre.
L'[issue #13](https://github.com/ViscoCrowd/ViscoCrowd-simulation/issues/13) reste ouverte jusqu'à
la fusion des mises à jour documentaires et la vérification des critères restants, dont la
capacité de chacun à réexpliquer les choix et les mesures.

---

## 2026-10-12 — Projection d'exclusion : Jacobi, pondération symétrique, extrapolation retardée

**Décision.** La projection sur « pas de recouvrement » (`geometry/projection.py`) traite toutes
les paires **en même temps** (Jacobi vectorisé), chaque correction vaut **exactement** le
recouvrement, les corrections d'une paire sont pondérées par `1/max(c_i, c_j)` où `c_k` est le
nombre de contacts de l'agent `k`, et l'extrapolation de Nesterov ne s'allume **qu'au-delà de
80 balayages**, avec une rampe repartant de zéro.

**Écart avec la spec.** La spec § 2.5 annonçait du Gauss-Seidel projeté. On a préféré Jacobi, qui
se vectorise en NumPy (Gauss-Seidel impose une boucle Python paire par paire). Mesuré : Jacobi
demande **plus de balayages** (35 à 125 contre 13 à 19 de 12 à 600 agents) mais reste **environ
deux fois plus rapide** en temps réel (1,46 ms contre 2,66 ms à 12 agents ; 7,87 ms contre
16,08 ms à 600). Un portage de Gauss-Seidel en code compilé inverserait la conclusion.

**Ce qui est garanti, et ce qui ne l'est pas.** Point important pour le rapport : le résultat
n'est **pas** la projection euclidienne de `x_libre` sur K, c'est-à-dire l'argmin de
`|x − x_libre|`. Rien dans l'algorithme ne minimise le déplacement, et aucun balayage ne peut
rapprocher deux disques qu'un précédent a trop écartés, puisque les corrections ne font
qu'écarter. Comparaison avec Gauss-Seidel, pris comme oracle de test :

| Configuration | ‖ΔX‖ Jacobi | ‖ΔX‖ Gauss-Seidel | Écart des solutions |
|---|---|---|---|
| 3 disques alignés | 1,4141·10⁻² | 1,4141·10⁻² | 4,5·10⁻⁷ m |
| Triangle serré | **0,9999·10⁻²** | 1,1770·10⁻² | 2,0·10⁻³ m |
| Amas de 12 | 7,5924·10⁻² | **7,5044·10⁻²** | 6,1·10⁻³ m |
| Amas de 100 | 1,2109·10⁻¹ | **1,1924·10⁻¹** | 1,4·10⁻² m |

Aucune des deux ne domine : sur le triangle serré, c'est Jacobi qui déplace le moins. Donc aucune
n'est le minimiseur. Le rapport doit écrire **« configuration admissible obtenue par projections
successives »**, et non « projection de Gauss-Seidel » ni « projection euclidienne sur K ».
Un test (`TestComparaisonGaussSeidel`) échouera si une méthode se met à dominer l'autre partout,
ce qui serait l'indice qu'elle approche le minimiseur.

**Ce qui n'a pas marché, et ce qu'on en a tiré.**

- *Jacobi simple* : un tas posé sur le sol reçoit à chaque pas une poussée de gravité de
  g·Δt² ≈ 4·10⁻⁶ m, et l'information « le sol retient tout » ne remonte que d'un contact par
  balayage. Pour ramener un tas de 64 disques sous 10⁻⁶ m, il fallait **642 à plus de 3000
  balayages** ; **716 projections sur 1500 échouaient** sur le tas de 36 disques. L'accélération
  n'est donc pas un confort, elle conditionne l'usage de la méthode.
- *Sur-relaxation* (corriger de 1,3 × le recouvrement) : plus rapide, **mais refusée**. Elle
  sépare les disques au-delà du contact, donc la vitesse relue v = Δx/Δt contient un rebond
  artificiel : le choc cesse d'être mou. Deux disques qui se rencontrent finissaient à 0,56 m au
  lieu de 0,20 m.
- *Moyenne des corrections par agent* (première version) : **abandonnée**, elle ne conserve pas
  le centre de gravité. Diviser les corrections reçues par un agent par son nombre de contacts
  n'est pas symétrique en (i, j) : dès que deux voisins n'ont pas le même nombre de contacts, les
  deux réactions d'une paire cessent d'être opposées et **la foule entière dérive** — 2,2·10⁻³ m
  mesurés sur un amas de 12 disques, 1,6·10⁻⁴ m sur 100, sans aucune force extérieure. La
  pondération par paire `1/max(c_i, c_j)` amortit autant mais reste symétrique : dérive ramenée à
  10⁻¹⁷ m, pour environ 30 % de balayages en plus.
- *Extrapolation de Nesterov allumée dès le premier balayage* : **corrigée**. Elle écarte elle
  aussi les disques au-delà du contact, et ce jeu est définitif. Un choc de trois disques alignés
  laissait **1,27·10⁻² m de jeu et 1,06·10⁻² m/s de vitesse résiduelle**, soit 1 % de la vitesse
  d'arrivée restituée. Le test du choc à **deux** disques ne pouvait pas le voir : une paire
  isolée est corrigée exactement en un balayage, l'artefact n'apparaît qu'à partir de trois corps.
  C'était le cas de figure signalé en relecture de la PR #6.
- *Garder la meilleure configuration admissible rencontrée* (celle qui minimise `|x − x_libre|`,
  en continuant quelques balayages après l'admissibilité) : **sans effet**, testé et écarté. Le
  premier itéré admissible est déjà celui qui a dépassé, et comme les corrections ne font
  qu'écarter, aucun itéré ultérieur n'est plus proche. Confirme que le dépassement est structurel
  et non un accident de convergence.
- *Retarder l'extrapolation sans faire repartir sa rampe* : **aggravait les chaînes longues**. Au
  déclenchement, β sautait directement à 80/83 = 0,96, donc le premier balayage extrapolé
  dépassait largement le contact : 7,7·10⁻⁴ de restitution sur une chaîne de 12 disques, contre
  2,4·10⁻⁵ sans aucun retard. Faire repartir la rampe de zéro (`k = rang − 80`) rend le gain
  monotone.

**Correctif retenu et son réglage.** Énergie cinétique résiduelle après un choc, rapportée à
l'énergie d'arrivée, pire cas sur des chaînes convergentes de 3 à 32 disques à quantité de
mouvement nulle, plus un triangle à trois contacts mutuels :

| Rang de déclenchement | Pire restitution | Balayages (tas de 64) | Temps |
|---|---|---|---|
| 0 (immédiat) | 1,0·10⁻³ | 91 | 5,3 s |
| 20 | 4,3·10⁻⁵ | 113 | — |
| 40 | 2,9·10⁻⁵ | 134 | 8,3 s |
| **80 (retenu)** | **9,0·10⁻⁷** | 168 | 11,7 s |

Au-delà de 80 le gain plafonne tandis que le budget d'itérations se consomme. Le budget par
défaut passe de 200 à 300 balayages pour garder de la marge sur les 186 que demande le tas.

**Mesures retenues** (36 disques de 0,07 m dans une boîte de 2 m, Δt = 2·10⁻³ s, graine 1) :
recouvrement résiduel ≤ 10⁻⁶ m (tolérance), parois à 0,0 m, 182 balayages au maximum,
0 projection non convergée sur 1500, énergie cinétique finale du tas 7,0·10⁻⁶ J, paires en
contact tangentes à 5,0·10⁻⁶ m près.

**Limites connues.**

- Près de l'empilement maximal (≳ 75 % de la surface), la projection n'atteint plus la tolérance
  dans le budget. Elle le **signale** : `non_convergences` et `recouvrement_max` sont publiés, le
  mode `strict=True` lève `ProjectionNonConvergee` dès le premier échec, et
  `verifier_convergence()` permet de contrôler après coup une simulation qu'on n'a pas voulu
  interrompre. Une trajectoire non convergée ne doit alimenter aucune figure du rapport.
- Les **chaînes longues** de contacts, seules extrapolées, gardent une restitution de l'ordre de
  10⁻⁶ de l'énergie d'arrivée.
- Trois contacts **mutuels** corrigés dans le même balayage laissent un défaut de **position**,
  indépendant de l'extrapolation : le triangle finit tangent à 1,7·10⁻³ m près, sans mouvement
  résiduel. Ce défaut sature et ne décroît **pas** avec Δt, contrairement au jeu du tas
  (5,0·10⁻⁶ m à Δt = 2·10⁻³ s contre 2,5·10⁻⁵ m à Δt = 4·10⁻³ s, soit une décroissance en Δt²).
  *Diagnostic corrigé le 21 octobre (#10) : c'est une vitesse résiduelle liée à la tolérance,
  pas un défaut de position ; voir l'entrée correspondante.*
- Le critère Δt de la spec (|v|·Δt ≪ r) reste à la charge du scénario : à Δt = 4·10⁻² s les
  disques traversent leurs voisins et la projection ne peut plus rien.
- L'invariant d'énergie du tassement est **peu sensible** : la dissipation d'ensemble (14 J) masque
  une création locale. C'est pourquoi `TestChocMultiple` mesure la restitution sur des chocs
  **isolés**, rapportée à l'énergie d'arrivée.

**À faire valider par le groupe.** L'écart de méthode avec la spec § 2.5 (traité par la PR #7), et
le choix du rang 80, qui échange 2,2 × le temps de projection contre 1 100 × moins de restitution.

---

## 2026-10-12 — Ajouter un aperçu graphique limité à l'interface

**Décision.** Créer une vue schématique de la piscine dans `ui/`, accessible par
`viscocrowd interface` ou `make interface`. Suivant le croquis fourni, elle représente
un bassin noir à contour blanc, une échelle à barreaux et une sortie à droite,
avec un repère d'orientation et un cadre extérieur continu. Le fond noir permettra
de distinguer les futurs agents blancs. Les sols ne sont pas encore différenciés.
Les coordonnées sont des choix de présentation, sans valeur de calibration physique.

Un panneau affiche les paramètres facultatifs de population, de géométrie, de milieu,
de franchissement et de calcul. Ils sont vides par défaut et transmis à la vue par
`ParametresAffichage`. Le chronomètre reçoit un temps simulé en secondes ; il reste
à zéro sans donnée du moteur. Il ne mesure pas le temps d'ouverture de la fenêtre.

**Pourquoi.** Visualiser rapidement la disposition avant de développer le scénario
de foule. Matplotlib est déjà une dépendance du projet et permet cet aperçu sans
introduire de bibliothèque supplémentaire. Le moteur et les scénarios restent indépendants
de l'affichage ; la commande ne lance aucune simulation.

**Périmètre.** Cette maquette étend le périmètre documentaire initial. Le pilotage
interactif du moteur, les déplacements d'agents et les mesures d'évacuation restent
hors de cette première interface. L'affichage graphique est chargé uniquement à la
demande pour conserver l'exécution des tests et des validations sans écran.

---

## 2026-10-06 — Le critère d'entraînement du sujet a un domaine de validité

**Contexte.** Le sujet d'introduction donne comme critère de validation n° 2 : « après quelques
secondes, tous les chocs ayant dissipé l'énergie disponible, la bille doit se stabiliser dans un
coin de la boîte et tourner solidairement avec elle ». Notre test écrit à partir de cet énoncé
échouait, avec un écart à la vitesse d'entraînement de 1,86 m·s⁻¹ au lieu des 0,05 attendus.

**Investigation.** Plutôt que de desserrer le seuil du test, nous avons mesuré l'écart en
fonction de la vitesse angulaire :

| ω (rad·s⁻¹) | ω²R/g | écart moyen (m·s⁻¹) | distance finale au centre (m) |
|---:|---:|---:|---:|
| 0 | 0,00 | 0,000 | 0,996 |
| 1 | 0,10 | 1,854 | 1,283 |
| 3 | 0,92 | 0,032 | 1,321 |
| 5 | 2,55 | 0,002 | 1,344 |
| 10 | 10,19 | 0,007 | 1,344 |
| 20 | 40,77 | 0,027 | 1,344 |

**Décision.** Le critère n'est pas faux : il vaut dans le régime où la force centrifuge domine la
gravité, soit ω²R ≳ g. Or les paramètres suggérés par le sujet (ω = 1 rad·s⁻¹, R = 1 m) donnent
ω²R/g = 0,10 — la gravité y domine d'un facteur dix, et la bille glisse le long des parois en
dégringolant de coin en coin au fil de la rotation, sans jamais se caler.

La transition est nette autour de ω²R/g ≈ 1. Dans le régime centrifuge, la distance finale au
centre vaut 1,3435 m, soit exactement √2 × (R − r) : la bille est bien au coin, au millimètre
près.

**Conséquence.** Deux tests distincts, un par régime, plutôt qu'un seuil affaibli. Le test en
régime gravitaire vérifie que la bille n'est *pas* entraînée, ce qui fixe une conclusion
physique au lieu d'une tolérance arbitraire.

**À retenir pour le rapport.** Bon exemple d'analyse critique d'un résultat de simulation : un
critère de validation a toujours un domaine de validité, et le délimiter fait partie de la
validation.

---

## 2026-10-06 — Projection sur convexe plutôt que forces sociales

**Options considérées.**

1. *Projection sur l'ensemble admissible* (Maury & Venel), dans le prolongement du cours.
2. *Modèle de forces sociales* (Helbing) : répulsion exponentielle et relaxation vers la vitesse
   désirée.
3. *Hybride* : forces pour le comportement, projection corrective en fin de pas.

**Décision : option 1.**

**Pourquoi.** Le modèle de forces sociales ne garantit pas la non-interpénétration : en panique,
les forces saturent et les agents se chevauchent. Il faudrait alors mesurer et justifier ce
recouvrement, alors que les consignes demandent précisément d'établir son absence. La projection
l'exclut **par construction**, ce qui transforme un critère d'évaluation en propriété acquise.

L'option 3 a été écartée par YAGNI : deux mécanismes concurrents rendent impossible d'attribuer
un effet observé à l'un plutôt qu'à l'autre, ce qui est exactement ce qu'une soutenance met à
l'épreuve.

---

## 2026-10-06 — Les trajectoires sont persistées, les observables calculés hors ligne

**Décision.** La boucle de simulation écrit les trajectoires sur disque ; les observables sont
calculés dans un second temps, à partir de ces fichiers.

**Pourquoi.** Un diagramme fondamental demande un balayage de paramètres sur plusieurs graines.
Si les observables étaient calculés au vol, ajouter une mesure ou corriger une définition de
densité imposerait de relancer toutes les simulations. Séparer les deux rend aussi
`observables/` testable sur des données synthétiques, sans faire tourner le moteur.

**Coût accepté.** De l'espace disque, et une étape de plus dans la chaîne de production des
figures.
