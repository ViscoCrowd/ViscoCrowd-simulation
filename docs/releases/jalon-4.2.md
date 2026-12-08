# Jalon 4.2 — référence avec frottement de marche et campagnes du 8 décembre

Publication du 8 décembre 2026. Le tag annoté `jalon-4.2` désigne le commit de fusion de la PR
`dev` → `main`, fusionnée **par commit de fusion** ([CONTRIBUTING § 3.4](../../CONTRIBUTING.md#34-passer-de-dev-à-main)).
**C'est une version intermédiaire, pas la clôture du jalon 5** : le périmètre livré reste celui
du [jalon 4](jalon-4.md) (P1 à P6), et les travaux des jalons 5 et 6 qu'elle contient sont
présents mais pas revendiqués comme livrés.

## Pourquoi une version maintenant

Depuis `jalon-4.1`, la référence a changé : #214 retire de l'adhérence le frottement que la
marche consomme déjà (`frottement_marche: 0.20` dans `piscine.yaml` et `goulot.yaml`), et #219
fait de même sur l'anneau. La campagne finale M7 se lance sur cette référence, selon le plan
figé dans #221. Cette version fige l'état de `dev` avant ce calcul : le code, la référence et le
plan que la campagne utilisera, et les mesures du 8 décembre.

## Ce qui change depuis `jalon-4.1`

### Modèle et référence

| PR | Contenu |
|---|---|
| #214 | `frottement_marche` : l'adhérence disponible pour manœuvrer est l'adhérence du sol moins 0,20 g. A_max passe de 3,3 à 1,34 m/s² sur le mouillé et de 5,9 à 3,94 m/s² sur le sec. Sur E0, les 150 débits sont identiques au bit près. Dans la piscine, Δt50 mouillé − sec passe de −0,01 ± 0,07 s à +0,47 ± 0,36 s (9/10, indépendant du pas) |
| #219 | Même retrait sur l'anneau de M8 : les 250 simulations sont identiques au bit près, aucun chiffre de M8 ne change |
| #224 | Option du choix du site (désactivée dans la référence) : le trajet jusqu'au site est estimé avec la vitesse de la profondeur. Effet mesuré nul : Δt100 = +0,01 ± 0,32 s |

Piscine de référence : t100 passe de 53,66 s (`jalon-4.1`) à 53,59 s sous macOS.

### Mesures

| PR | Résultat |
|---|---|
| #213 | Navigation locale (#158), les deux mesures demandées avant de l'adopter : à τ = 0,20 s, l'anneau va 2 à 3 fois trop vite au-delà de 2,5 pers/m² |
| #226 | *Faster-is-slower* sur 10 graines (#191) : aucune remontée détectée ; bouchages 2/10 sur le sec, 1/10 sur le mouillé, sans conclusion possible |
| #227 | Graines 11 à 20 (#192) : maître-nageur confirmé (−2,51 ± 2,04 s sur t100, 9/10) ; départs échelonnés et choix local non confirmés (8/10) ; à une porte de 0,8 m saturée, le choix du site ne change pas le débit de plus de 1 % |

### Rapport et planning

| PR | Contenu |
|---|---|
| #221 | Plan de la campagne finale M7, écrit avant le calcul |
| #223 | § 6 : le débit des portes étroites avance par paliers ; sous 0,9 m, la porte n'écoule qu'une file (#198) |
| #225 | § 7.2 : la population reste homogène faute de source (#194) |
| #228 | Planning et feuille de route au 8 décembre |

### Outillage

| PR | Contenu |
|---|---|
| #217 | Correctif de la relecture à l'écran, déjà publié seul dans `jalon-4.1` |
| #216, #220 | Resynchronisations de `dev` après `jalon-4` et `jalon-4.1` |

## Présent dans la version, mais pas livré

- **Jalon 5, campagnes.** Restent la campagne finale (M7, #59, plan #221), la sensibilité à N
  et aux graines sur la configuration finale (M9), le domaine de validité (M8) et E3 sur la
  référence actuelle. Les chiffres du rapport tirés de la référence d'avant #214 (E1/E2,
  balayages) sont à refaire sur cette référence : c'est l'objet de M7.
- **Options du modèle**, toujours désactivées dans la référence : navigation (statut décidé
  dans #158), profondeur, égouttage, choix du site, temps de réaction.
- **Jalon 6, livrables.** Figures finales (R2), relecture complète (R5) et transparents (R7)
  restent à faire.

## Relecture

Trois des 13 PR fusionnées depuis `jalon-4.1` ont une revue croisée enregistrée sur GitHub :
#213, #214 et #219 ; la revue de #221 a été invalidée par un commit poussé ensuite. Les autres
n'en ont pas, et la revue de la PR de publication doit les couvrir : #216 et #220
(resynchronisations), #217 (relu par Hamza dans la publication de `jalon-4.1`, #218), #221, #223, #224
(**option du modèle**, désactivée dans la référence), #225, #226, #227, #228 et ces notes.

## Validation du candidat

Mesurée le 8 décembre 2026 sur `40b48ad` (fusion de #228 dans `dev`), Python 3.14.4, macOS 27,
8 cœurs, poste de Lenny. La CI utilise Python 3.12 et les versions de `requirements.lock.txt`.

| Contrôle | Résultat |
|---|---|
| Ruff et formatage | conformes, 213 fichiers |
| Tests rapides | 1 322 passent en 1 min 26 s sur 8 processus (1 286 dans `jalon-4.1`) |
| Tests lents | 12 passent en 2 min 5 s sur 8 processus |
| Validation du moteur | code retour 0, tous les critères chiffrés sous leur seuil, 12,5 s |
| Piscine de référence, `experiments/piscine.yaml` | 100 baigneurs, t100 = 53,59 s, comme après #214 : aucune PR suivante ne change la référence |

Les contrôles CI de la PR de publication doivent être verts avant fusion : style,
tests/invariants, figures, validation dans le conteneur et compilation du rapport.

## Reproduire cette version

```bash
git switch --detach jalon-4.2
make install
make lint test valider
make test-lents
make simu                 # piscine de référence, 100 baigneurs
make rejouer
docker compose run --rm viscocrowd make valider
```

## Limites connues

Celles du [jalon 4](jalon-4.md#limites-connues), sauf les chutes : #130 est close, le module
reste désactivé dans la référence et ses taux ne sont pas calibrés faute de source. S'y
ajoutent :

- **Frottement de marche fixé à 0,20** sans mesure propre au carrelage de piscine ; la
  sensibilité à cette valeur fait partie de la campagne finale (#221).
- **Porte étroite** : sous 0,9 m, le débit avance par paliers liés aux disques de même rayon
  (#223).
- **Population homogène** (#225).

## Liste des PR fusionnées dans `dev` depuis `jalon-4.1`

#213, #214, #216, #217, #219, #220, #221, #223, #224, #225, #226, #227, #228 (13 PR), et ces
notes.
