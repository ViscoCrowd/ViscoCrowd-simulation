# Jalon 4.1 — correctif de la relecture à l'écran

Publication du 1er décembre 2026. Le tag annoté `jalon-4.1` désigne le commit de fusion de la
PR `release/jalon-4.1` → `main`. **C'est `jalon-4` plus un seul correctif** : le périmètre, les
mesures et les limites restent ceux des [notes du jalon 4](jalon-4.md).

## Ce que corrige cette version

Dans `jalon-4`, `make rejouer`, `make lancer` et la relecture de `make menu` refusaient
d'ouvrir leur fenêtre sur tous les postes : « Relecture refusée : affichage local requis ».
Seuls les exports `--gif` et `--image` fonctionnaient.

Le défaut date de #196 (20 novembre). Pour enregistrer les commandes de visualisation, la
CLI lit `viz.COMMANDES` à chaque lancement. Or `viz/__init__.py` importait aussi
`viz.figures`, qui impose le rendu hors écran (`matplotlib.use("Agg")`) dès son import.
#217 retire cet import et ajoute un test qui échoue si une commande repasse en Agg au
chargement.

| PR | Contenu |
|---|---|
| #217 | `fix(cli)` : rouvrir la fenêtre de rejouer, lancer et menu, fermée depuis #196 |

## Pourquoi une branche `release/` et pas `dev`

Depuis `jalon-4`, `dev` a reçu #213 (mesures de la navigation), #214 (frottement consommé
par la marche), la synchronisation #216 et #217. #214 change le modèle et la référence : la
piscine de référence passe de t100 = 53,66 s à 53,59 s sous macOS (53,58 s sous Linux, à
l'arrondi près des systèmes, comme dans #209). Ce n'est pas un correctif, et il relève du jalon 5. Comme le
prévoit [CONTRIBUTING § 3.4](../../CONTRIBUTING.md#34-passer-de-dev-à-main), la branche
`release/jalon-4.1` part donc de `jalon-4` (`21adcb7`) et ne reprend que #217, déjà intégrée
dans `dev` (`9c2db11`), par `git cherry-pick -x`. La resynchronisation ramène ensuite ces notes
dans `dev`.

## Validation du candidat

Mesurée le 1er décembre 2026 sur `123f7a2` (`jalon-4` + #217), Python 3.14.4, macOS 27,
8 cœurs, poste de Lenny. La CI utilise Python 3.12 et les versions de `requirements.lock.txt`.

| Contrôle | Résultat |
|---|---|
| Ruff et formatage | conformes |
| Tests rapides | 1 286 passent en 1 min 18 s sur 8 processus : les 1 285 de `jalon-4` et le test de #217 |
| Validation du moteur | code retour 0, tous les critères sous leur seuil, 13 s |
| Piscine de référence | 100 baigneurs, t100 = 53,66 s : identique à `jalon-4`, le modèle n'a pas changé |
| Rendu après chargement de la CLI | `macosx` (était `agg` dans `jalon-4`) |

Les tests lents et la CI complète de la PR de publication doivent être verts avant fusion.

## Reproduire cette version

```bash
git switch --detach jalon-4.1
make install
make lint test valider
make lancer               # piscine de référence : calcul, puis fenêtre de relecture
```
