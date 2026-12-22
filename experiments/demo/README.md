# Démonstrations de la soutenance

`make demo` (`.\run.ps1 demo` sous Windows) régénère dans `data/demo/` tous les films et images
de la soutenance, depuis les configurations de ce dossier. Le jour J, rien ne dépend d'un
fichier produit à la main sur un poste. Ce ne sont **pas** des configurations de référence :
ce sont des cas choisis pour montrer un mécanisme, et l'en-tête de chaque YAML dit lequel.

| Fichier produit | Commande | Configuration | Ce qu'on dit à l'oral |
|---|---|---|---|
| `duel.gif` | `duel` | `duel-plage-glissante.yaml` | La même foule, plage glissante en haut, témoin sec en bas : la porte saturée écoule moins (#137, graine 7 : 84,3 s contre 70,7 s) |
| `variantes.gif` | `comparer-variantes` | `duel-plage-glissante.yaml`, adhérence du mouillé à 3,3, 2 et 1 m/s² | L'effet inertiel n'apparaît que sur un sol très glissant (0,2 et 0,1 g) |
| `pose-longue.png` | `simuler` puis `pose-longue` | `duel-plage-glissante.yaml` | Toutes les trajectoires d'un coup : files aux échelles, couloir vers la porte |
| `trainee.png` | `trainee` | `trainee-plage.yaml` | La référence, plus l'égouttage des baigneurs : chaque trace est trop mince pour mouiller seule, mais les trajets superposés mouillent les deux files qui mènent à la porte (4,5 % de la plage, #165) |
| `attente.png` | `simuler` puis `attente` | `duel-plage-glissante.yaml` | Où la foule s'arrête : au pied des échelles et en deux bras devant la porte, presque nulle part ailleurs (#178) |
| `ecretage.png` | `simuler` puis `ecretage --style rapport` | `duel-plage-glissante.yaml` | Où et pourquoi l'adhérence limite la foule : relances écrêtées en rouge au bord du bassin et dans le va-et-vient de la porte, freinages en bleu à l'entrée de la file (#234, #237) |
| `bouchons.png` | `simuler` deux fois, puis `bouchons` | `duel-plage-glissante.yaml`, adhérence du mouillé à 1 et 3,3 m/s² | Sur le sol glissant, chaque intervalle entre deux sorties s'allonge (médiane 0,72 contre 0,57 s), sans aucun bouchon : c'est la relance qui coûte, pas une arche (#177) |
| `pression.png` | `pression` | `pression-porte-saturee.yaml` | Sans régulation, porte de 0,8 m, panique 2 : la foule se comprime et des chaînes de force forment une arche devant la porte (#164). Sur la référence régulée, presque aucun contact |

Durée mesurée de `make demo` : 3 min 27 s le 18 novembre 2026 (deux simulations du duel, trois
variantes, une simulation pour la pose longue), plus 2 min 13 s pour la carte de pression
(150 baigneurs, mesurée seule le 19 novembre), plus 30 s pour la traînée, la carte des temps
d'arrêt et les bouchons (mesurées seules le 20 novembre).
