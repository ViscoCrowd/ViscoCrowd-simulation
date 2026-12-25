<div align="center">

# ViscoCrowd

**Évacuation de piscine en panique : extraction aquatique répartie, carrelage mouillé, goulot unique.**

Simulation particulaire — module R5.12 *Modélisation mathématique*
BUT 3 Informatique (alternance) · 2026-2027

[![CI](https://github.com/ViscoCrowd/ViscoCrowd-simulation/actions/workflows/ci.yml/badge.svg)](https://github.com/ViscoCrowd/ViscoCrowd-simulation/actions/workflows/ci.yml)
[![Rapport](https://github.com/ViscoCrowd/ViscoCrowd-simulation/actions/workflows/report.yml/badge.svg)](https://github.com/ViscoCrowd/ViscoCrowd-simulation/actions/workflows/report.yml)
[![Python 3.12](https://img.shields.io/badge/python-3.12-3776ab.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

</div>

---

## La question

> Comment la succession d'une **extraction aquatique répartie** (franchissement des rebords et
> échelles) et d'un **goulot d'étranglement unique en milieu sec**, couplée à l'**inertie d'une
> zone de carrelage mouillé**, altère-t-elle le **diagramme fondamental débit/densité** d'une
> foule en panique ?

Une piscine couverte s'évacue en urgence. La foule traverse trois milieux aux propriétés
mécaniques incompatibles, et c'est leur enchaînement qui nous intéresse :

| | Milieu | Ce qui s'y joue |
|---|---|---|
| 🌊 | **Bassin** | Forte traînée visqueuse. Sortie répartie entre le rebord (partout, mais lent) et les échelles (rares, mais rapides). Chaque point de franchissement est à capacité unitaire. |
| 💧 | **Carrelage mouillé** | Faible adhérence : l'accélération disponible est bornée. L'agent ne peut ni s'arrêter ni tourner vite — c'est le terme d'**inertie**. |
| 🚪 | **Zone sèche et goulot** | Adhérence nominale, puis rétrécissement vers une porte unique. C'est là qu'on mesure. |

**L'enjeu.** Deux mécanismes antagonistes sont plausibles, et les départager est tout le travail :
la traversée *désynchronise* les arrivées au goulot et fait **monter** le débit (effet tampon),
ou bien la faible adhérence empêche les agents de réguler leur approche, densifie les contacts
et le fait **chuter** (effet inertiel, apparenté au *faster-is-slower*).

---

## Approche

Modèle **particulaire** à **exclusion dure**, dans le prolongement direct du cours :

```
    pas libre  →  projection sur l'ensemble admissible  →  v = Δx / Δt
                                                            ╰── le choc est ici
```

La vitesse n'est jamais transportée d'un pas à l'autre : elle est **recalculée à partir du
déplacement effectivement réalisé**. Si la projection a annulé le déplacement normal, elle
annule du même coup la composante normale de la vitesse. C'est la traduction discrète de la loi
de choc mou — et c'est ce qui garantit, par construction, qu'aucun agent ne traverse une paroi,
**quel que soit le pas de temps**.

Le schéma d'intégration, les contraintes et les conditions aux limites sont écrits par le
groupe. Aucun moteur physique, moteur de jeu ou code de simulation de foule prêt à l'emploi.

📐 **[Spécification de conception complète](docs/superpowers/specs/2026-10-06-viscocrowd-design.md)**

---

## Démarrage

### Avec Docker — reproductibilité garantie

```bash
docker compose run --rm viscocrowd make valider
```

### En local

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -e ".[dev]"

viscocrowd valider-moteur --figures
```

Sous Windows (PowerShell), un script d'aide `.\run.ps1` fournit les raccourcis équivalents au `Makefile` (`.\run.ps1 test`, `.\run.ps1 lint`, `.\run.ps1 valider`, `.\run.ps1 report`, etc.). Les arguments qui suivent `test` sont transmis à pytest (`.\run.ps1 test -v -k milieu`). Si Windows bloque le script (politique d'exécution `Restricted`, fréquente sur les postes gérés) : `powershell -ExecutionPolicy Bypass -File .\run.ps1 test`.

### Exécuter une configuration et relire une trajectoire

Les bancs `bille_boite`, `tassement` et `couloir` disposent de configurations YAML en unités SI :

```bash
viscocrowd simuler experiments/bille_boite.yaml --sortie data/bille.npz
viscocrowd simuler experiments/tassement.yaml --sortie data/tassement.npz
# Même commande dans l'image, avec l'archive conservée dans ./data :
docker compose run --rm viscocrowd viscocrowd simuler experiments/tassement.yaml --sortie data/tassement.npz
```

Chaque configuration déclare `version: 1`, `scenario`, `graine` et `parametres`.
La graine est un entier positif ou nul pour le tassement et le couloir, et `null` pour la bille
déterministe. Les paramètres omis reprennent les valeurs des bancs bille/tassement ; le couloir
exige tous ses paramètres explicitement. **Toutes les valeurs effectives sont enregistrées
dans l'archive**. Les clés inconnues ou dupliquées,
les valeurs non finies et les paramètres physiques invalides sont refusés. Une sortie
existante n'est jamais écrasée : choisir un autre nom pour une nouvelle expérience.

L'archive NPZ v1 contient `t` (P,), `x` et `v` (P, N, 2), `rayons` (N,), ainsi que
des métadonnées JSON : configuration effective, unités, versions Python/NumPy/ViscoCrowd,
diagnostics de validation et **provenance du code** (`code`) : commit Git complet, et
`modifications_locales` vrai si `src/`, `experiments/`, `pyproject.toml` ou
`requirements.lock.txt` différaient de ce commit au moment du calcul. Dans l'image, sans
dépôt, le commit vient de `VISCOCROWD_COMMIT`, à fixer à la construction
(`VISCOCROWD_COMMIT=$(git rev-parse HEAD) docker compose build`) ; sinon il est noté
inconnu (`null`), jamais deviné. Une simulation non convergée n'est pas sauvegardée.
La provenance est relevée avant la lecture de la configuration et vérifiée à la fin :
si le commit ou l'indicateur de modifications change pendant le calcul, l'archivage
est refusé. Cet indicateur n'est pas une empreinte des fichiers : deux états déjà
modifiés ne sont pas distingués, et un changement temporaire annulé peut échapper au
contrôle. Un résultat marqué modifié ne suffit donc pas à reconstruire le code utilisé.
La lecture vérifie version, formes, valeurs finies et temps strictement croissants,
avec `allow_pickle=False` : aucun objet Python n'est chargé.

```python
from viscocrowd.io.trajectoires import lire_trajectoire
from viscocrowd.observables.energie import energie_mecanique

donnees = lire_trajectoire("data/bille.npz")
p = donnees.metadonnees["configuration"]["parametres"]
energie = energie_mecanique(donnees.x, donnees.v, masse=p["masse"], gravite=p["gravite"])
```

Les tests vérifient l'égalité exacte des tableaux à graine fixée et après relecture,
dans un même environnement. Cette garantie ne porte pas sur les octets du fichier ZIP
ni sur l'égalité entre versions de dépendances. Le format conserve une population fixe
et, par défaut, tous les pas en mémoire. La piscine permet un
[archivage moins fréquent et un banc temps/mémoire](docs/performances.md)
avec `--archiver-tous 10`, sans changer le pas physique ni les événements de sortie.
Ce format ne permet pas de reprendre une simulation au milieu de sa trajectoire.
Le dernier instant peut dépasser la durée demandée de moins d'un pas, conformément
à l'intégrateur existant. La commande `valider-moteur --figures` conserve ses bancs de
validation actuels ; l'exploitation automatique des archives par les futures campagnes
reste à raccorder. Ces configurations ne produisent pas de nouvelles figures du rapport.

**Dépendances** — Python ≥ 3.12, NumPy, SciPy, Matplotlib, PyYAML.
Une projection non convergée conserve un [diagnostic rejouable](docs/diagnostic-projection.md)
à côté de la sortie demandée, pour examiner le résidu sans relancer toute la simulation.

Versions exactes figées dans [`requirements.lock.txt`](requirements.lock.txt).

Pour exécuter plusieurs configurations et reprendre les calculs manquants après une
interruption, utiliser `viscocrowd campagne ... --sortie data/campagne`, puis la même
commande avec `--reprendre`. Le [guide des campagnes](docs/campagnes.md) décrit le plan,
les graines, le contrôle de provenance et le suivi explicite des échecs.

La suite complète compte **1 366 tests** au 24 décembre 2026 (`1 354` tests rapides et
invariants + `12` scénarios `slow`). **Temps d'exécution mesuré le 19 décembre 2026**, sur
1 358 tests : sur le runner Linux parallélisé de
la CI (`pytest -n auto --dist loadfile`), l'ensemble des tests rapides et des invariants physiques
passe en moins de 3 minutes (environ 7 min 54 s en exécution séquentielle sur un seul processus
sous Windows 11, Python 3.12.10), et les 12 scénarios `slow` passent en ~2 min sur 8 processus.
La CI rapide exclut le marqueur `slow` ; les conclusions portées par ces tests demandent donc une
exécution explicite (`make test-lents` ou workflow `tests-lents.yml`). La validation du moteur
affiche son propre temps (~15 s) ; les durées varient selon la machine et les dépendances.

### Premier banc de foule guidée

```bash
viscocrowd simuler experiments/couloir.yaml --sortie data/couloir.npz
viscocrowd rejouer data/couloir.npz
# Exports sans fenetre, egalement utilisables dans Docker :
viscocrowd rejouer data/couloir.npz --gif figures/couloir.gif --image figures/couloir.png --instant 4.5
```

Ce banc G1/G5 fait avancer **24 agents** dans un couloir de **12 × 3 m**, avec une
bande mouillée entre x = 4 et 8 m. Le guidage, la carte des milieux et l'exclusion
sont couplés au moteur ; la projection interrompt le calcul si elle ne converge pas.
Tous les paramètres sont explicites dans le YAML, y compris le placement et sa graine.
Les vitesses et adhérences sont **illustratives** : ce banc ne calibre pas la piscine.

La sortie est une section de mesure, de toute la largeur du couloir. Les agents
continuent en aval entre les parois latérales ; ils restent dans l'archive. Un passage
ne constitue donc pas encore une évacuation définitive (#11). Ce cas sans obstacle
valide le guidage rectiligne G1 et un premier couplage G5.

#### Variante avec obstacle

```bash
viscocrowd simuler experiments/couloir_obstacle.yaml --sortie data/couloir_obstacle.npz
viscocrowd rejouer data/couloir_obstacle.npz --gif figures/couloir_obstacle.gif
```

Même population et mêmes milieux, avec un **pilier de 1 × 1 m** au milieu de la bande
mouillée. Le guidage `eikonal` (G2, Fast Marching) contourne le pilier avec une marge
d'un rayon, et la projection l'impose comme une paroi : un agent poussé par ses voisins
ne peut pas y entrer. Mesures : 24 agents sortis, 12 de chaque côté du pilier ;
recouvrement maximal 9,9998·10⁻⁷ m ; violation des parois et du pilier 5,6·10⁻¹⁷ m ;
dernier passage à 9,380 s contre 9,228 s sans pilier. Sans obstacle, `guidage: eikonal`
redonne bit à bit la trajectoire de `guidage: aval`. Les scénarios complets de goulot étroit
(`experiments/goulot.yaml`) et d'évacuation de piscine avec franchissements aquatiques
(`experiments/piscine.yaml`) sont détaillés ci-dessous.

Le pas doit être inférieur aux temps de relaxation et le déplacement par pas rester
au plus égal à un cinquième du rayon. Le scénario contrôle ce dernier critère aussi
sur les vitesses obtenues après projection. Raffiner Δt reste nécessaire pour mesurer
l'erreur : ce contrôle seul ne prouve pas la convergence du modèle.

La relecture ouvre une fenêtre avec **Lire/Pause**, un curseur de temps et un compteur
de passages vers l'aval. Les disques gardent leur rayon en mètres ; l'horloge utilise
les instants archivés. `--vitesse 2` accélère la lecture et le GIF d'un facteur deux
(`make rejouer VITESSE=5` ou `make lancer VITESSE=5` ; sous Windows, `.\run.ps1 rejouer --vitesse 5`).
Le PNG prend le dernier instant archivé inférieur ou égal à `--instant` ; le GIF rejoue
toute la trajectoire, dernier instant compris. Aucun calcul physique n'est relancé.
Les exports refusent d'écraser un fichier existant. Cette première vue prend en charge
les bancs `couloir` et `piscine` ; la maquette reste disponible séparément via `make maquette`.

Pour relire une évacuation réelle, avec les états et les occupations des sites, `make lancer`
simule la piscine puis ouvre directement la relecture de l'archive produite
(`make lancer CONFIG=experiments/couloir.yaml` pour le couloir ; `.\run.ps1 lancer` sous Windows).
Pour essayer une variante de la piscine sans éditer le YAML, `FIXER` surcharge les paramètres
de `balayer-piscine` : `make lancer FIXER="n_agents=150 largeur_porte=0.8"`, ou
`viscocrowd simuler experiments/piscine.yaml --fixer n_agents=150 --sortie data/essai.npz`
(`.\run.ps1 simu --fixer n_agents=150` sous Windows). L'archive garde la configuration
effective et la liste des surcharges ; une variante n'est pas une configuration de référence.
Plus simple encore, `make menu` (`.\run.ps1 menu` sous Windows) pose cinq questions
(baigneurs, échelles, porte, panique, sol mouillé), avec la référence en défaut, puis simule
et ouvre la relecture ; `viscocrowd menu --prereglage olympique` part d'un bassin de 50 × 25 m.
Chaque lancement est rangé dans `data/menu/` avec sa configuration effective.
Il faut un affichage : dans Docker, utiliser plutôt les exports ci-dessous. Commandes détaillées :

```bash
viscocrowd simuler experiments/piscine.yaml --sortie data/piscine.npz
viscocrowd rejouer data/piscine.npz
viscocrowd rejouer data/piscine.npz --image figures/piscine.png --instant 10
viscocrowd rejouer data/piscine.npz --gif figures/piscine.gif --vitesse 20
```

Pour voir toute l'évacuation en une image, `viscocrowd pose-longue data/piscine.npz --image
figures/pose.png` superpose les trajectoires de tous les agents, colorées par leur vitesse,
comme une photo à longue exposition : couloirs empruntés, files, zones lentes.

`viscocrowd diagramme-anime data/piscine.npz` rejoue la même archive avec, à droite, le
diagramme fondamental devant la porte (mesure de Voronoï de M8, #124) qui se trace en
direct : point courant, traînée des 2 dernières secondes, relation de Weidmann en repère.
Mêmes exports que `rejouer` (`--image`, `--gif`, `--instant`), lecture ×4 par défaut.

Pour comparer deux évacuations à l'écran, `viscocrowd duel experiments/piscine.yaml --gif
figures/duel.gif` simule la piscine et son témoin tout sec (même graine, mêmes positions de
départ) et les rejoue l'une au-dessus de l'autre, horloges synchronisées (`--vitesse 4` par
défaut). `--contre autre.yaml` remplace le témoin, `--garder dossier/` conserve les archives.

`viscocrowd pression experiments/demo/pression-porte-saturee.yaml --image figures/forces.png
--instant 35` simule la piscine en mesurant ce que la projection retire à chaque agent, puis
retrouve l'intensité de chaque contact (moindres carrés positifs) : les chaînes de force et les
arches devant la porte apparaissent en rouge, avec un zoom sur la porte. La console donne le
nombre de contacts, le maximum et le résidu relatif de l'ajustement (proche de 0 : les
intensités expliquent les corrections). Cette configuration de démonstration (porte de 0,8 m,
150 baigneurs, panique 2, sans régulation) comprime la foule ; sur la référence régulée,
presque aucun contact n'apparaît (98ᵉ centile à 1,4 m/s²). Intensités non étalonnées ; voir
`viz/pression.py` pour la méthode et ses limites.

Avec `egouttage` dans les paramètres (désactivé par défaut, voir le journal du 17 novembre et du
18 décembre), les baigneurs mouillent la plage en s'égouttant : `viscocrowd trainee config.yaml
--image figures/trainee.png --instant 45` montre le film d'eau et, en contour blanc, le carrelage
devenu glissant là où les trajets se superposent.

Pour séparer spatialement et quantitativement ce que coûte l'adhérence réduite entre **relance**
(rouge), **freinage** (bleu) et **virage** (ambre), `viscocrowd ecretage data/piscine.npz --image
figures/ecretage.png --style rapport` trace la carte des accélérations écrêtées (`|a_voulue| >
a_max`, en `pers·s` et `pers·m/s`). Une option de bruit dynamique corrélé d'Ornstein–Uhlenbeck
(`bruit_marche`, mise à jour exacte de Gillespie invariante en `dt`, flux PRNG dédié) permet en
outre d'étudier les interruptions de la porte hors régulation
([mesure du 22 décembre](docs/mesures/bruit-arches-2026-12-22/)). La fiche de chaque comparaison, à
une référence ou entre deux sols, est dans [`docs/comparaisons.md`](docs/comparaisons.md).

Les couleurs distinguent eau, franchissement et plage ; les agents sortis sont masqués.
Les sites occupés deviennent orange, même si le franchissement est encore en cours à la
fin de l'archive. Le compteur indique les évacués à l'instant archivé affiché, sans
interpoler des états entre deux images. Le fond représente la carte des milieux réelle.
Les positions, les dimensions et les états viennent de l'archive ; aucune simulation
n'est relancée. Le réglage physique reste à valider : cette vue ne remplace pas E0.
Voir [le contrat de relecture piscine](docs/relecture-piscine.md).

Pour séparer les effets du sol mouillé, `viscocrowd comparer-mouille experiments/couloir.yaml`
reprend **un seul paramètre du mouillé à la fois** (vitesse, relaxation, adhérence), sur la même
population et cinq graines, et `--figure report/figures` produit la figure 7 du rapport.
À vitesse souhaitée constante, relaxation et adhérence seules n'ont aucun effet ; seule la
vitesse retarde et comprime la file, et l'inertie allonge le freinage tout en réduisant la
compression dans ce couloir droit (environ 17 s de calcul).
Le protocole exige une bande mouillée entre deux bandes sèches, sans obstacle,
et une durée suffisante pour que tous les agents traversent les trois sections.
Le seuil de freinage tient compte du facteur de vitesse. Une mesure incomplète
est refusée avant le tableau ou la figure ; aucun agent ni aucune graine n'est
écarté silencieusement de la moyenne. La distance est échantillonnée au pas de temps.

Sur la piscine complète, `viscocrowd balayer-piscine` trace les courbes de réponse E3/E4 :
largeur et adhérence du mouillé, niveau de panique, largeur de la porte ou population, un
paramètre à la fois. À chaque valeur et pour chaque graine, l'évacuation est comparée à la
même piscine toute sèche, partie des mêmes positions. Voir les
[balayages de la piscine](docs/balayages-piscine.md).

Sur la plage, les baigneurs suivent tous le même plus court chemin et marchent en file
indienne contre le bord du bassin. `navigation: {}` dans le YAML de la piscine (ou du
goulot E0 et de l'anneau de M8, avec `temps_espacement: null`) active la navigation locale
de Moussaïd et al. (2011) : chacun choisit une direction libre dans son champ de vision
et règle sa vitesse sur l'obstacle le plus proche. Elle est désactivée dans la référence ;
mesures, validation et limites dans la [note sur la navigation](docs/navigation.md).

Pour comparer le modèle à une mesure connue (E0), `viscocrowd etalonner-goulot
experiments/goulot.yaml` rejoue le protocole de goulot de Seyfried et al. (2009) pour
b = 0,8 à 1,2 m sur trois graines, et affiche le débit spécifique simulé à côté du débit
mesuré pour le même nombre de personnes. Chaque simulation est classée : écoulement,
bouchage, débit insuffisant ou projection non convergée. Seuls les écoulements entrent dans
la moyenne. `--largeurs` et `--graines` restreignent ou étendent la campagne ; les doublons
sont refusés. La configuration active la relation vitesse–espacement proposée
(`temps_espacement: 0.35`, environ 1 min de calcul) ; `temps_espacement: null` rend le
modèle sans réglage (environ 4 min).

Le [guide du banc](docs/couloir.md) donne les mesures de référence et la commande pour
les recalculer depuis l'archive. La méthode et la convergence sont rédigées dans les
sections [implémentation](report/sections/04-implementation.tex) et
[validation](report/sections/05-validation.tex) du rapport.

### Aperçu de la piscine

```bash
make maquette
# Ou, avec l'environnement virtuel activé :
viscocrowd interface
```

Une fenêtre affiche un schéma en noir et blanc, inspiré du croquis de référence :
un bassin noir à contour blanc, une échelle à barreaux et une sortie unique à droite.
Le cadre extérieur reste continu derrière la sortie. Un petit repère indique les
directions x et y. Les différents sols ne sont pas encore détaillés.
La barre d'outils permet de zoomer, de déplacer la vue et d'enregistrer une image.
Cette maquette ne simule rien : pour voir une évacuation, utiliser `make lancer`.
La cible s'appelait `make interface` jusqu'au 17 novembre 2026.

**Une unité du plan représente un mètre**, avec la même échelle horizontale et verticale.
Les dimensions de travail sont regroupées dans `DimensionsPlan` : bassin de **25 × 12,5 m**
dans une emprise de **48 × 20,5 m**, échelle de **0,50 m** de large et **1 m** de long,
sortie de **1,20 m**. Une barre de **5 m** et un disque de référence de **0,40 m de diamètre**,
dessinés à la même échelle que le bassin, permettent de juger les proportions.
Le disque est placé dans la légende : aucune population n'est ajoutée.
La distance du bord droit du bassin au mur de sortie est de **20 m**, indiquée sur le plan
et réglable avec `DimensionsPlan(plage_sortie=...)`. Ces dimensions correspondent à la géométrie C6
figée dans `experiments/piscine.yaml` (bande mouillée de **3 m** autour du bassin, suivie de 17 m
de plage sèche jusqu'à la porte) ; cette maquette statique ne lance elle-même aucune simulation et
ne présente aucun résultat physique.
Le format du bassin reprend notamment celui des piscines municipales La Plaine et Mourlon,
décrit par la [Ville de Paris](https://mairie15.paris.fr/pages/equipements-sportifs-13195).

Le bouton **Afficher paramètres** déplie le panneau à droite ; **Masquer paramètres** rend
sa largeur au plan. Le panneau est masqué à l'ouverture pour privilégier la vue d'ensemble.
Le zoom et les valeurs sont conservés lors de la bascule, avec une échelle toujours uniforme.
Le panneau réserve les valeurs de population, de géométrie, des trois milieux,
des franchissements et du calcul. Le rayon de référence, le nombre d'échelles et la largeur
de sortie reprennent le dessin ; les autres champs non renseignés affichent `—`. Le chronomètre
en haut à droite affiche le **temps simulé**, au format minutes:secondes.centièmes ; il
reste à zéro par défaut et ne compte pas le temps d'ouverture de la fenêtre.

Les valeurs pourront être fournies directement en arguments. Exemple d'affichage uniquement
(ces nombres ne constituent pas une calibration du modèle) :

```python
from viscocrowd.model.milieu import ParametresMilieu
from viscocrowd.ui.parametres import DimensionsPlan, ParametresAffichage
from viscocrowd.ui.piscine import ouvrir_interface

ouvrir_interface(
    dimensions=DimensionsPlan(plage_sortie=20.0, largeur_sortie=1.2),
    afficher_parametres=True,
    parametres=ParametresAffichage(
        nombre_agents=100,
        dt=0.01,
        graine=20262027,
        eau=ParametresMilieu(vitesse=0.5, relaxation=0.5, acceleration_max=1.6),
    ),
    temps_simule=12.5,
)
```

Un milieu s'affiche complet ou pas du tout : la classe `ParametresMilieu` est celle du
modèle, avec ses contrôles. Pour afficher les valeurs d'un scénario sans les recopier,
`ParametresAffichage.depuis_piscine(p)` les reprend d'un `ParametresPiscine`.

`creer_figure()` accepte les mêmes arguments pour construire la vue sans lancer sa boucle
graphique. `DimensionsPlan` commande les dimensions du dessin et ses annotations : changer
la largeur de sortie ajuste aussi son symbole et le panneau. Les valeurs de rayon, nombre
d'échelles et largeur de sortie éventuellement fournies dans `ParametresAffichage` sont
remplacées par celles du dessin. Les autres valeurs restent des annotations.

L'affichage utilise Matplotlib, déjà présent dans le projet, et reste isolé dans
`src/viscocrowd/ui/`. Il nécessite un environnement graphique local : macOS utilise
le backend natif ; les autres postes doivent disposer d'un backend interactif
Matplotlib, par exemple TkAgg avec Tk installé. Le conteneur Docker configuré avec
`MPLBACKEND=Agg` reste destiné aux calculs et aux exports hors écran.

---

## État d'avancement

| Jalon | Contenu | État |
|---|---|---|
| 0 | Socle du dépôt, méthodologie, cahier des charges | ✅ Validé : socle livré ; questions de cadrage (SciPy/Voronoï, dimensionnement, inclusion exploratoire des chutes) validées par l'enseignant le 3 novembre ([trace](docs/validation-sujet.md#trace-de-validation), #19) |
| 1 | Moteur : schéma semi-implicite + projection sur le domaine | ✅ Publié ([`jalon-1`](https://github.com/ViscoCrowd/ViscoCrowd-simulation/releases/tag/jalon-1)) |
| 2 | Exclusion entre agents (projection itérative de Jacobi + Nesterov retardé) | ✅ Publié ([`jalon-2`](https://github.com/ViscoCrowd/ViscoCrowd-simulation/releases/tag/jalon-2)) : limites multi-contacts bornées au goulot (#101) |
| 3 | Champ de guidage eikonal + milieux (eau / mouillé / sec) | ✅ Publié ([`jalon-3`](https://github.com/ViscoCrowd/ViscoCrowd-simulation/releases/tag/jalon-3), 9 novembre) : Fast Marching, obstacles (#43/#49/#103), trois milieux sourcés et paramètres C6 figés (#109) |
| 4 | Scénario piscine complet, franchissements à capacité unitaire | ✅ Publié ([`jalon-4`](https://github.com/ViscoCrowd/ViscoCrowd-simulation/releases/tag/jalon-4), [`jalon-4.2`](https://github.com/ViscoCrowd/ViscoCrowd-simulation/releases/tag/jalon-4.2)) : 4 états et sortie absorbante (#55, #105), montants arrondis (#125), déblocage (#131), contrôle P6 sur 11 configurations (#210), référence finale avec frottement de marche `0,20` (#214) |
| 5 | Campagnes, diagramme fondamental, validation et sensibilité | ✅ Complet sur les branches de publication (#232–#238, fiche [`docs/releases/jalon-5.md`](docs/releases/jalon-5.md)) : étalonnage E0 (`T = 0,35 s`, écart `2,8 %` sur `N = 60`, `5,7 %` et `7,3 %` hors ajustement), campagne finale M7 et confirmation sur les graines 11 à 20 (#232), diagrammes M8 sur goulot, porte saturée, anneau et plage libre + carte d'écrêtage (#234–#235), sensibilité M9 à `Δt/2`, `Δt/4` et `N` (#233), correctif physique des chutes sur `U_eff` (#236) |
| 6 | Rapport LaTeX, figures finales, dépôt Moodle et soutenance | 📄 Rapport complet compilé en CI (`fig01` à `fig11` aux normes § 6, critères analytiques, annexes A1–A3, #233/#235/#237) ; relecture collective R5 avant dépôt Moodle (5 janvier 2027) et transparents R7 (18–19 janvier 2027) |

### Synthèse des résultats physiques (référence finale M7)

1. **Régime de référence (`b = 1,2 m`, bande mouillée de `3 m`, `frottement_marche = 0,20`)** — Tant que la porte dépasse la largeur critique $b_c = Q_{\text{ext}} / J_{s,\text{sat}} \approx 0{,}9\text{--}1{,}0\text{ m}$, l'extraction aquatique limite le flux (`2,74 pers/s`) et maintient la plage ouverte sous `0,25 pers/m²`, à `97` ou `98 %` de $U$. Le carrelage mouillé retarde l'évacuation d'une demi-seconde ($\Delta t_{50} = +0{,}47 \pm 0{,}36\text{ s}$, `9/10` graines puis `10/10` en confirmation sur `11..20`), conforme à la perte théorique d'une relance écrêtée au sortir de l'eau (`0,33 s`).
2. **Porte saturée (`b = 0,8 m`) atteinte par le sol mouillé** — L'effet inertiel l'emporte franchement : la porte perd **14 % de son débit** et $t_{100}$ recule de **+9,54 ± 0,71 s** (`10/10` sur `1..10`, confirmé à `+8,89 ± 0,86 s`, `10/10` sur `11..20`, invariant à `Δt/2`). Même sur une plage initialement sèche, le seul ruissellement des baigneurs (`egouttage`) ne mouille que **5,7 %** du sol mais reproduit intégralement ce retard (**+9,42 ± 0,64 s**, `10/10`).
3. **Mécanisme dominant et absence d'effet tampon** — Le diagnostic `viscocrowd ecretage` dans la boîte `1,8 × 2,0 m` devant la porte saturée établit que **86,9 %** de la saturation d'adhérence vient des **relances** dans le va-et-vient de la file (`47,6 pers·s`) contre **13,0 %** pour le **freinage** (`7,1 pers·s`, montant à `27,0 %` à `1 m/s²` conformément au critère $\Pi_{\text{frein}} = U / (2 T a_{\max}) > 1$). Aucun effet tampon haussant le débit n'est mis en évidence.

Le statut du sujet, les hypothèses écartées et les preuves associées sont centralisés dans le
[journal des décisions](docs/journal-decisions.md), le [mémo de soutenance](docs/repères-soutenance.md),
les [balayages de la piscine](docs/balayages-piscine.md) et le
[planning détaillé 2026–2027](docs/planning/README.md).

---

## Validation du moteur

> *Une simulation qui tourne n'est pas une simulation juste.*

Chaque critère produit un **nombre**, pas une impression visuelle. Reproductible par
`viscocrowd valider-moteur`.

| Critère | Mesure | Attendu |
|---|---|---|
| Respect de la contrainte | **2,2 × 10⁻¹⁶ m** | précision machine |
| … à Δt = 10⁻¹ s (dix fois trop grand) | **2,2 × 10⁻¹⁶ m** | indépendant de Δt |
| Remontée d'énergie (boîte fixe) | **0,0 J** | ≤ 0, strictement |
| Dissipation totale par les chocs | 14,2 J | substantielle |
| Écart à l'entraînement, ω = 5 rad/s | 1,7 × 10⁻² m/s | → 0 |
| Recouvrement résiduel entre agents (36 disques, Δt = 2·10⁻³ s) | **≤ 10⁻⁶ m** (1,4 × 10⁻⁵ du rayon de 0,07 m) | ≤ tolérance annoncée |
| … violation des parois, mêmes agents | **0,0 m** | précision machine |
| … projections non convergées | **0 sur 1500** | 0 |
| … balayages de projection par pas, au maximum | 182 (budget 300) | < budget |
| … énergie cinétique finale du tas | **7,0 × 10⁻⁶ J** | → 0 (tas au repos) |
| Restitution après un choc à contacts multiples | **9,0 × 10⁻⁷** de l'énergie d'arrivée | 0 (choc mou) |

### Un résultat non trivial

Le sujet d'introduction annonce qu'après dissipation, « la bille doit se stabiliser dans un coin
de la boîte et tourner solidairement avec elle ». **Nos mesures montrent que ce n'est vrai que
dans le régime centrifuge**, soit ω²R ≳ g :

| ω (rad/s) | ω²R/g | écart à l'entraînement |
|---:|---:|---:|
| 1,0 | 0,10 | 1,9 m/s ❌ |
| 3,0 | 0,92 | 3,6 × 10⁻² m/s ✅ |
| 5,0 | 2,55 | 1,7 × 10⁻² m/s ✅ |
| 10,0 | 10,19 | 6,7 × 10⁻² m/s ✅ |

Or **ω = 1 rad/s, la valeur suggérée par le sujet, n'est pas dans ce régime** : la gravité y
domine d'un facteur dix, et la bille glisse le long des parois en dégringolant de coin en coin.
Le critère de validation n'est pas faux — il a un domaine de validité, que les paramètres
suggérés ne respectent pas. Les deux régimes sont désormais testés séparément en intégration
continue.

---

## Organisation

```
src/viscocrowd/
├── core/          état, schéma semi-implicite, graines aléatoires
├── io/            configurations YAML, lecture et écriture des trajectoires NPZ
├── geometry/      domaines, parois, projection d'exclusion, grille de voisins
├── model/         guidage, carte des milieux, RCOF ; options : chutes, navigation, égouttage, fluctuations
├── observables/   énergie, densité Voronoï, débit, bouchage, écrêtage (indépendant du simulateur)
├── scenarios/     assemblages testables
├── viz/           figures
├── ui/            aperçu piscine et relecture hors ligne couloir/piscine
└── cli.py

tests/             unitaires · invariants physiques (tournent à chaque PR)
docs/              cahier des charges, spécification, journal des décisions
experiments/       configs YAML + manifeste figure ↔ config ↔ graine
report/            rapport LaTeX, compilé par la CI
```

**Pourquoi `observables/` ne dépend de rien** — les trajectoires sont persistées, et les
observables calculés hors ligne. Retracer une figure ou tester un nouvel observable ne demande
donc pas de relancer les simulations, ce qui est déterminant sur un balayage de paramètres.

---

## Reproductibilité

Exigences du module, et où elles sont tenues :

| Exigence | Où |
|---|---|
| Dépendances, commande, temps d'exécution | ce fichier, section **Démarrage** |
| Paramètres de chaque figure du rapport | [`experiments/manifeste.yaml`](experiments/manifeste.yaml) |
| Graine fixée pour les tirages aléatoires | `src/viscocrowd/core/rng.py` — tout l'aléa y passe |
| Relance à l'identique | `docker compose run --rm viscocrowd make figures` |

---

## Contribuer

Méthodologie, convention de branches et processus de revue : **[CONTRIBUTING.md](CONTRIBUTING.md)**.
Les jalons publiés, leurs tags/releases et l'audit du cycle `dev` → `main` sont suivis dans
le **[registre des livraisons](docs/livraisons.md)**.

```bash
make install     # environnement de développement
make test        # suite de tests
make simu        # lance une simulation de la piscine, archivée dans data/
make rejouer     # relit la dernière archive à l'écran
make lancer      # enchaîne les deux : simule la piscine puis ouvre sa relecture
make comparer    # compare la piscine sèche et mouillée sur dix graines (E1/E2)
make campagne-finale  # rejoue toute la campagne finale, avec reprise (data/finale)
make demo        # régénère les animations et cartes de démonstration (data/demo/)
make test-invariants  # seulement les invariants physiques
make test-lents  # seulement les scénarios lents
make lint        # ruff
make valider     # critères de validation du moteur, chiffrés
make figures     # régénère toutes les figures
make report      # compile le rapport LaTeX
```

---

## Équipe

| | GitHub |
|---|---|
| Karrouchi Hamza | [@CodeByHaamza](https://github.com/CodeByHaamza) |
| Lesueur Shaleena | [@shalee-pnt](https://github.com/shalee-pnt) |
| Mongrandi Lenny | [@lennymgrd](https://github.com/lennymgrd) |

Encadrement : O. Pantz — module R5.12, BUT 3 Informatique.

## Licence

[MIT](LICENSE)
