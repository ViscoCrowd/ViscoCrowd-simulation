# Fiche par comparaison

**État au 22 décembre 2026**, pour la référence finale avec frottement de marche (`jalon-4.2`,
campagne M7). C'est la fiche demandée par #59 (§ 1) : à quoi on se compare, sur quelle
population, dans quelle géométrie, où l'on compte et avec quel estimateur. Les critères sont dans
[`criteres-acceptation.md`](criteres-acceptation.md), les valeurs des paramètres dans
[`parametres-piscine.md`](parametres-piscine.md).

## Comparaisons à une référence extérieure

| | Goulot E0 contre Seyfried | Anneau contre Weidmann | Évacuation contre N / (J b) |
|---|---|---|---|
| **Source** | Seyfried et al. (2009), tableau 2 : une expérience par couple (b, N), sans dispersion entre essais | Weidmann (1993), § 4.31.1, p. 62 : relation ajustée sur une synthèse de mesures | Débit maximal de Weidmann, J = 1,225 pers/(m·s) |
| **Population** | 20, 40 ou 60 personnes, 3,3 pers/m² au départ | 19 à 339 agents, densité imposée de 0,25 à 4,5 pers/m² | 100 baigneurs (piscine), 60 (E0) |
| **Géométrie** | Salle de 8 × 5 m, goulot de 2,8 m de long, b = 0,8 à 1,2 m, sol sec | Anneau de rayons 5 et 7 m (75,4 m²), sol sec, sans goulot | Porte de 1,2 m |
| **Ligne ou zone** | Ligne à 0,4 m après l'entrée du goulot | Tout l'anneau, de 30 à 60 s | Ligne de la porte |
| **Estimateur** | J_s = N / (Δt b), du premier au dernier passage, en pers/(m·s) : celui de la publication | Vitesse tangentielle moyenne, en m/s ; J = ρ v | Durée N / (J b), en s |
| **À ne pas confondre avec** | Le débit des 80 % centraux : un diagnostic, jamais comparé à Seyfried | Les vitesses de Voronoï devant un goulot, hors du domaine de Weidmann | Un critère : c'est un ordre de grandeur |
| **Rôle** | N = 60 a servi à **ajuster** T ; N = 40 et 20 **valident** en partie | Limite du modèle, pas une validation | Repère |
| **Résultat** | 2,8 % à N = 60 ; **5,7 %** (N = 40) et **7,3 %** (N = 20), sous le critère de 10 % | Trop rapide de 28 à 33 % entre 2,5 et 4 pers/m². En dessous, l'écart dépend du départ : à 1,5 pers/m², +66 % en voies, +36 % en désordre | Piscine : 68 s contre 37 s environ. E0 : 40,8 s contre 27,3 s pour le modèle et 25,4 s mesurés par Seyfried |
| **Commande** | `viscocrowd etalonner-goulot experiments/goulot.yaml` | `viscocrowd diagramme-anneau experiments/anneau.yaml` | — |
| **Mesures** | [M7, `e0-n*`](mesures/campagne-finale-2026-12-08/) | [16 novembre](mesures/diagramme-anneau-2026-11-16/), [départ désordonné](mesures/anneau-desordre-2026-11-20/) | [M7, `e1-e2`](mesures/campagne-finale-2026-12-08/) |

## Comparaisons internes, mouillé contre sec

Mêmes baigneurs, même géométrie et même graine des deux côtés : seul le sol change. Le témoin est
la même piscine, toute sèche. Dix graines (1 à 10) ; les confirmations prennent les graines 11 à 20.

| | Comparaison principale (E1/E2) | Porte saturée, plage mouillée | Diagramme devant la porte | Plage libre |
|---|---|---|---|---|
| **Géométrie** | Bassin de 25 × 12,5 m, bande mouillée de 3 m, porte de 1,2 m | Idem, porte de 0,8 m, plage mouillée sur 20 m | Porte de 0,8 m, mouillé à 1 m/s² sur 20 m, sans frottement de marche | Porte de 1,2 m, plage mouillée sur 20 m |
| **Ligne ou zone** | Ligne de la porte | Ligne de la porte | 1,8 × 2 m, à 0,2 m en amont de la porte | x de 34 à 42 m, y de 5 à 15,5 m |
| **Estimateur** | t50, t90, t100 (s) : instants de sortie définitive ; Δ apparié par graine | Idem, et J_s entre la première et la dernière sortie | Densité et vitesse de Voronoï (Steffen et Seyfried 2010), un instant toutes les 0,1 s | Idem |
| **Statut** | Critère fixé avant le calcul | Exploratoire, puis confirmé sur 11 à 20 | Descriptif | Descriptif |
| **Résultat** | Δt50 = +0,47 ± 0,36 s, Δt100 = +0,72 ± 0,81 s (9/10) | Δt100 = +9,54 ± 0,71 s, −14 % de débit (10/10) | File 20 à 24 % plus lente entre 1,1 et 1,7 pers/m² | 1,98 m/s sur mouillé, 1,95 m/s sur sec |
| **Mesures** | [M7, `e1-e2`](mesures/campagne-finale-2026-12-08/) | [M7, `e4-mouille-porte-saturee`](mesures/campagne-finale-2026-12-08/) | [M7, `m8-piscine-plage-glissante`](mesures/campagne-finale-2026-12-08/) | [18 décembre](mesures/diagramme-plage-libre-2026-12-18/) |

## Évacuations comptées à part

Une évacuation incomplète ou une projection non convergée est comptée ici, jamais retirée d'une
moyenne en silence. `balayer-piscine` et `comparer-piscine` s'arrêtent sur une projection non
convergée : un calcul terminé n'en contient donc aucune.

| Campagne | Évacuations | Incomplètes ou bouchées | Non convergées |
|---|---|---|---|
| M7, E0 (N = 20, 40 et 60) | 150 | 0 | 0 |
| M7, balayages de la piscine, graines 1 à 10 | 600 | 0 | 0 |
| M7, confirmation, graines 11 à 20 | 100 | 0 | 0 |
| Marcheurs prévenus et τ = 0,8 s (19 décembre) | 100 | 0 | 0 |
| Porte saturée à Δt/2 (9 décembre) | 40 | 0 | 0 |
| *Faster-is-slower* (8 décembre), avec régulation | 100 | 0 | 0 |
| *Faster-is-slower* (8 décembre), **sans** régulation | 100 | **3**, toutes à panique 1 (2 sur sec, 1 sur mouillé) | 0 |
| Bruit de marche, panique 1, **sans** régulation, bruit nul (22 décembre) | 20 | **5** (1 sur sec, 4 sur mouillé) | 0 |
| Bruit de marche, panique 1, **sans** régulation, 0,10 et 0,20 m/s (22 décembre) | 40 | 0 | 0 |

Les deux séries sans régulation et sans bruit reprennent les mêmes 20 cas à panique 1, sous macOS
puis sous Windows : les graines bloquées diffèrent, à code identique
([mesure du 22 décembre](mesures/bruit-arches-2026-12-22/)).

Une même évacuation de la référence peut figurer dans plusieurs balayages : ce sont des calculs,
pas des tirages indépendants. Décompte relu dans les bilans JSON (`non_sortis`) de chaque dossier.
