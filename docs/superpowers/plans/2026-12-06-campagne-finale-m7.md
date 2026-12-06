# Campagne finale M7 : plan de lancement (S10, à partir du 8 décembre 2026)

**Responsable :** Shaleena (M7, M9 ; #170). **Plan des calculs :** [`experiments/campagne-finale.yaml`](../../../experiments/campagne-finale.yaml).
**Référence :** `experiments/piscine.yaml` après #214 et #219. Marche régulée par T = 0,35 s, et
frottement de marche `frottement_marche: 0.20` sur les sols de plage (#201). La navigation sert
de **test de robustesse** (#158), pas de référence.

Ce plan est écrit **avant** le calcul, comme le demande `docs/criteres-acceptation.md` (§ 1 et § 3) :
les critères ci-dessous ne changent plus une fois les résultats connus.

## 1. Ce qui est calculé

Les 21 calculs de `campagne-finale.yaml`, graines 1 à 10 (`viscocrowd rejouer-campagne … --lister`).
Deux s'ajoutent le 6 décembre :

| Identifiant | Pourquoi |
|---|---|
| `e1-e2-navigation` | Test de robustesse décidé dans #158 : la comparaison principale avec la navigation à τ = 0,20 s (`experiments/variantes/navigation.yaml`) |
| `e3-frottement-marche` | Sensibilité au seul paramètre nouveau de la référence : 0 (avant #201), 0,20 (référence), 0,25 (borne haute, course pieds nus) |

Les calculs `e4-adherence-porte-saturee`, `e4-temoin-inertie`, `m9-dt-effet` et
`m8-piscine-plage-glissante` gardent `frottement_marche=0`. Leurs adhérences de 1 et 2 m/s² sont
l'adhérence disponible pour manœuvrer, comme dans #137 et #172. Depuis #201, la référence
elle-même laisse 1,34 m/s² sur le mouillé, entre ces deux valeurs.

## 2. Critères, fixés avant le calcul

| Calcul | Critère | Attendu, d'après les mesures précédentes |
|---|---|---|
| `e0-n60`, `e0-n40`, `e0-n20` | Écart moyen absolu de J_s à Seyfried ≤ 10 % sur N = 40 et N = 20 (§ 4) | 5,7 et 7,3 %, identiques au bit près à #141 (#214) |
| `e1-e2` (**comparaison principale**) | Δt50 mouillé − sec **détecté** : test de signe exact, au plus une graine contraire sur 10 non nulles (§ 3, critère 1) ; **au-dessus de l'effet du pas** sur ce même Δ, lu dans `m9-dt` (critère 2) ; **pertinent** au-delà de 0,3 s | +0,47 ± 0,36 s, 9/10, identique à Δt/2 (#214) |
| `e1-e2-navigation` | La conclusion de `e1-e2` **tient** si Δt50 a le même signe et est détecté. Δt100 n'est pas jugé : il dépend du pas avec la navigation (#213) | Δt50 de +0,50 à +0,75 s (#201, prototype) |
| Balayages `e3-*`, `e4-*` | **Exploratoires** (§ 3) : décrits avec leur décompte de graines, sans être dits détectés | — |
| `m9-dt`, `m9-dt-effet` | Les grandeurs brutes bougent de moins d'une erreur standard à Δt/2 et Δt/4 | #138, #140 |

**Confirmation sur les graines 11 à 20** (§ 3) : un effet de balayage qui doit entrer dans la
conclusion du rapport est relancé sur les graines 11 à 20 **avec les mêmes critères**. Sont
prévus d'avance : `e4-mouille-porte-saturee` (désormais à l'adhérence de référence, avec le
frottement de marche) et `e3-frottement-marche`.

## 3. Où et comment lancer

### Sur le PC de calcul (20 cœurs)

1. **Installer**, une fois, sur un clone propre :

   ```powershell
   git clone https://github.com/ViscoCrowd/ViscoCrowd-simulation.git
   cd ViscoCrowd-simulation
   git switch dev
   git pull
   python -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.lock.txt
   .venv\Scripts\python -m pip install -e .
   .venv\Scripts\python -m pytest -m "not slow" -n auto -q    # tout doit passer
   ```

2. **Noter le commit** (`git log -1 --oneline`) et vérifier que `git status` est vide. Chaque bilan
   enregistre le commit et `modifications_locales` : un bilan calculé sur du code modifié ne
   vaut rien.

3. **Lancer un calcul par cœur**, tous vers la même sortie. `rejouer-campagne` les accepte en
   parallèle avec `--seulement` (`scenarios/campagne_finale.py`) :

   ```powershell
   $env:OPENBLAS_NUM_THREADS = "1"   # un fil de calcul par processus : sinon la mémoire sature
   $env:OMP_NUM_THREADS = "1"
   $ids = .venv\Scripts\viscocrowd rejouer-campagne experiments\campagne-finale.yaml --lister |
       Where-Object { $_ -match '^\S' } | ForEach-Object { ($_ -split '\s+')[0] }
   foreach ($id in $ids) {
       Start-Process -NoNewWindow -FilePath .venv\Scripts\viscocrowd.exe `
           -ArgumentList "rejouer-campagne experiments\campagne-finale.yaml --seulement $id --sortie data\finale" `
           -RedirectStandardOutput "data\finale-$id.log" -RedirectStandardError "data\finale-$id.err"
   }
   ```

   21 processus pour 20 cœurs : le dernier attend un cœur libre, sans risque.

4. **Couper la mise en veille** pendant le calcul (Paramètres > Alimentation, ou
   `powercfg /change standby-timeout-ac 0`), et la remettre après.

5. **Confirmation** (graines 11 à 20), une fois les premiers résultats lus :

   ```powershell
   .venv\Scripts\viscocrowd rejouer-campagne experiments\campagne-finale.yaml `
       --seulement e4-mouille-porte-saturee e3-frottement-marche `
       --graines 11 12 13 14 15 16 17 18 19 20 --sortie data\finale-11-20
   ```

### Durée estimée

Mesurée sur le PC de Shaleena le 6 décembre, en un seul processus : environ 15 s par évacuation
de référence, 36 s avec la navigation. Les calculs les plus longs sont `e4-population` (jusqu'à
200 baigneurs) et `m9-dt` (Δt/4), environ 45 min chacun. **Avec un calcul par cœur, toute la
campagne tient en 45 min à 1 h** ; en série, elle prendrait environ 5 h.

## 4. Après le calcul

- Verser les bilans dans `docs/mesures/campagne-finale-2026-12-xx/`, avec les journaux `.log` et
  le commit noté.
- Mettre à jour le rapport (§ 6) et la conclusion (#180) avec les nouveaux chiffres. Le constat 1
  (« le carrelage mouillé n'altère rien de mesurable ») est le premier à changer si `e1-e2`
  confirme l'effet.
- M9 (S11) : la sensibilité à N et aux graines se lit dans `e4-population` et dans la
  confirmation 11 à 20 ; `m9-dt` donne le critère 2 de `e1-e2`.
