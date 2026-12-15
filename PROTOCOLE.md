# Protocole d'évaluation

Binôme : … — Fixé le : 2026-12-15 (avant tout entraînement)

Implémentation : `notebooks/00_exploration.ipynb` (mêmes fonctions pour tous les modèles).

## Découpage dans le temps

- Entraînement et réglage : juillet 2021 - juin 2025 (`arrivees_2021_2025.csv`).
- Validation croisée dans le temps : fenêtre extensible, 3 plis, chacun validé sur 12 mois (comme l'évaluation finale).

| Pli | Entraînement | Validation |
|---|---|---|
| 1 | 2021-07-01 → 2022-06-30 | 2022-07-01 → 2023-06-30 |
| 2 | 2021-07-01 → 2023-06-30 | 2023-07-01 → 2024-06-30 |
| 3 | 2021-07-01 → 2024-06-30 | 2024-07-01 → 2025-06-30 |

- Le jeu de validation est toujours postérieur à l'entraînement : pas de fuite d'information.
- Les 12 mois de chaque pli couvrent toutes les saisons.
- Le pli 1 s'entraîne sur la saison de réouverture (niveau environ moitié moindre) : il est plus difficile.
- Évaluation finale : juillet 2025 - juin 2026 (`arrivees_2025_2026.csv`), utilisée une seule fois, après avoir figé les modèles.

## Prévision demandée

- Horizon : 14 jours (de `t+1` à `t+14`), par hôtel (Centre, Océan).
- Points de départ : une origine tous les 7 jours dans chaque période de validation ou d'évaluation. Le dernier jour prévu ne dépasse pas la fin de la période. Soit 51 origines par pli, 153 au total, et autant pour l'évaluation finale.
- Informations disponibles à l'origine `t` :
  - arrivées observées jusqu'à `t` inclus ;
  - calendrier de `t+1` à `t+14` (connu à l'avance : fériés, vacances, salons, congrès).
- Interdit : toute arrivée après `t`, toute statistique calculée sur la période de validation ou d'évaluation.
- Graines aléatoires fixées (`SEED = 42`).

## Références naïves

Résultats : MAE moyenne sur les 3 plis de validation (51 origines chacun).

| Référence | Définition | MAE Centre | MAE Océan |
|---|---|---|---|
| Dernière valeur | Répète l'arrivée du jour `t` | 31,07 | 19,78 |
| Semaine précédente | Même jour de la semaine, dernière occurrence observée | 31,54 | 18,13 |
| Année précédente | Même jour de la semaine 364 jours avant | 31,88 | 18,93 |
| Moyenne de 4 semaines | Moyenne des 4 dernières occurrences du même jour de la semaine | **26,06** | **15,25** |

Niveau à battre : la moyenne de 4 semaines (MASE ≈ 1,00). Sur les jours de salon/congrès, la MAE du Centre est de 50 à 73 pour les 4 références, contre 25 à 31 les autres jours.

## Métriques

| Métrique | Définition | Pourquoi |
|---|---|---|
| MAE (principale) | Moyenne de `abs(prévu - réel)`, par hôtel | Lisible en nombre d'arrivées, donc en personnel. Peu sensible aux pics rares. |
| WAPE | Somme des erreurs absolues / somme des arrivées | Erreur relative, permet de comparer Centre et Océan (niveaux différents). |
| MASE | MAE / MAE de « semaine précédente » sur l'entraînement | Sans unité, 1 = niveau de la référence hebdomadaire. Compare les hôtels et les plis. |
| Biais | Moyenne de `prévu - réel` | Détecte une sous-estimation systématique (files d'attente) ou une surestimation (personnel inactif). |

Calculées par hôtel, puis détaillées par horizon (1 à 14), par type de jour (salon/congrès ou autres) et par saison.

Variabilité : écart-type de la MAE entre origines. On ne conclura à un écart entre deux modèles que s'il dépasse cet ordre de grandeur (et la variabilité d'un entraînement à l'autre, mesurée sur plusieurs graines).

Limite : prévisions ponctuelles uniquement (pas d'intervalles), car la demande porte sur un nombre d'arrivées par jour.
