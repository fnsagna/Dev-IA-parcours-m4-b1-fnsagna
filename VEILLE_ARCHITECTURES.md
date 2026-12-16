# Veille : architectures de prévision de séries temporelles

Binôme : … — Date de la veille : 2026-12-15

## Nos séries en quelques lignes

- 2 séries quotidiennes (Centre, Océan), 1461 jours chacune (juillet 2021 - juin 2025). Très peu de données.
- Tendance : montée à la réouverture (2021-22), puis plateau.
- Saisonnalité annuelle forte (creux en hiver, pic en avril) et hebdomadaire nette, différente selon l'hôtel (Centre : lun/jeu/ven ; Océan : samedi).
- Bruit élevé : une prévision naïve fait ≈ 40 % d'erreur en MAE.
- Variables externes connues à l'avance : fériés, vacances GB/ES/FR, fêtes de fin d'année, salons et congrès.
- Effets différents par hôtel : Centre réagit aux salons (×2,05) et congrès (×1,56), Océan aux vacances GB (×1,57) et ES (×1,39).
- Événements rares : 4 salons et 4 congrès dans l'entraînement.
- Contraintes : processeur seul, entraînement rapide, prévision à 14 jours (multi-horizon), variables du calendrier utilisables.

Conséquence : il faut un petit modèle capable d'utiliser des variables futures connues, qui ne surapprend pas sur 1461 jours.

## Méthode de recherche

Ce qui a été fait, tel quel.

### Architectures entraînables (tableau « Architectures recensées »)
- **Origine de la liste :** elle repose sur des références connues du domaine, pas sur une recherche systématique. Ce sont des références très citées, une par famille : statistique (ETS/SARIMA, Prophet), arbres (LightGBM), réseaux récurrents (DeepAR), MLP (N-BEATS, N-HiTS, DLinear, TiDE), Transformers (PatchTST, TFT).
- **Critères pour retenir une architecture dans la liste :**
  1. elle s'entraîne soi-même, sur processeur ;
  2. elle fait de la prévision multi-horizon (14 jours) ;
  3. elle est publiée avec un article ou un ouvrage daté ;
  4. elle a une bibliothèque disponible ;
  5. elle représente une famille différente des autres.
- **Critères pour choisir parmi elles :** les caractéristiques de nos séries (peu de données : 1461 jours ; bruit fort ; événements rares), le calendrier connu à l'avance, le processeur seul, et le coût d'entraînement.
- **Vérification :** j'ai confirmé par une recherche web l'existence des articles de TiDE et de TFT sur arXiv. Je n'ai pas revérifié les autres sources et dates une par une. La publication de TFT dans l'*International Journal of Forecasting* (2021) n'est pas confirmée.

### Modèles de fondation et nouveautés
- **Recherches web (3) :**
  1. « Chronos-2 TimesFM 2.5 Moirai 2.0 foundation models time series forecasting GIFT-Eval leaderboard 2026 » ;
  2. « Are foundation models better than trained models time series forecasting benchmark LightGBM PatchTST N-HiTS TFT comparison 2025 » ;
  3. « Chronos-2 Hugging Face amazon/chronos-2 license Apache 2.0 CPU ; TimesFM 2.5 license ; Moirai 2.0 license CC BY-NC ».
- **Critères de sélection des modèles de fondation :**
  1. open source et poids téléchargeables ;
  2. licence compatible avec un usage client (Apache 2.0 retenue, non commerciale écartée) ;
  3. utilisable sur processeur ;
  4. récent (2025-2026) et bien placé dans les classements publics (GIFT-Eval, fev-bench) ;
  5. accepte des variables connues à l'avance (notre calendrier).
- **Vérification directe :** pour Chronos-2 seulement, la licence, la taille et la date ont été lues sur la carte du modèle Hugging Face (tâche 10).
- **Limites :** les chiffres des classements et des études comparatives viennent de résumés de recherche, pas d'une lecture des articles. La licence de Moirai 2.0 n'est pas confirmée.

## Architectures recensées

| Architecture | Famille | Source (lien, date) | Principe | Données nécessaires | Variables externes ? | Coût d'entraînement sur processeur | Bibliothèque |
|---|---|---|---|---|---|---|---|
| ETS / SARIMA | Statistique | [Hyndman & Athanasopoulos, *Forecasting: Principles and Practice* 3e éd., 2021](https://otexts.com/fpp3/) | Niveau, tendance, saison ; modèle linéaire sur les retards | Faible (quelques saisons) | ARIMAX : oui, linéaire. ETS : non | Quelques secondes | statsmodels, statsforecast |
| Prophet | Statistique (additif) | [Taylor & Letham, *The American Statistician*, 2018](https://peerj.com/preprints/3190/) | Tendance + saisons (Fourier) + effets des jours spéciaux | Faible | Oui (jours spéciaux, régresseurs) | Secondes | prophet |
| Gradient boosting (LightGBM) | Arbres | [Ke et al., NeurIPS 2017](https://papers.nips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html) ; usage en prévision : [M5, Makridakis et al., *IJF* 2022](https://doi.org/10.1016/j.ijforecast.2021.11.013) | Un modèle (ou un par horizon) sur retards, moyennes glissantes et variables de calendrier | Faible à moyenne | Oui, natif | Secondes à minutes | lightgbm |
| DeepAR | Réseau récurrent probabiliste | [Salinas et al., arXiv:1704.04110, 2017](https://arxiv.org/abs/1704.04110) | RNN autorégressif, loi de probabilité à chaque pas | Moyenne ; pensé pour beaucoup de séries | Oui | Minutes | gluonts, pytorch-forecasting |
| N-BEATS / N-HiTS | Réseau MLP | [Oreshkin et al., arXiv:1905.10437, 2019](https://arxiv.org/abs/1905.10437) ; [Challu et al., arXiv:2201.12886, 2022 (AAAI 2023)](https://arxiv.org/abs/2201.12886) | Blocs MLP qui prédisent tout l'horizon d'un coup ; N-HiTS ajoute des échelles de temps multiples | Moyenne | N-HiTS : oui (variables futures connues, via neuralforecast) | Minutes | PyTorch, neuralforecast |
| DLinear | Réseau linéaire | [Zeng et al., arXiv:2205.13504, 2022 (AAAI 2023)](https://arxiv.org/abs/2205.13504) | Tendance + reste, chacun avec une couche linéaire ; montre qu'un modèle très simple égale des Transformers | Faible | Non (univarié par construction) | Secondes | PyTorch |
| PatchTST | Transformer | [Nie et al., arXiv:2211.14730, 2022 (ICLR 2023)](https://arxiv.org/abs/2211.14730) | Découpe la série en segments (patchs) traités par un Transformer, une série à la fois | Moyenne à grande | Pas de variables futures connues dans la version d'origine | Minutes | PyTorch, neuralforecast |
| TFT (Temporal Fusion Transformer) | Transformer | [Lim et al., arXiv:1912.09363, 2019 (*IJF* 2021)](https://arxiv.org/abs/1912.09363) | LSTM + attention, sélection de variables, variables futures connues natives | Moyenne à grande | Oui, natif (connues à l'avance) | Dizaines de minutes | pytorch-forecasting |
| TiDE | Réseau MLP | [Das et al., arXiv:2304.08424, 2023](https://arxiv.org/abs/2304.08424) | Encodeur-décodeur MLP avec variables explicatives | Moyenne | Oui, natif | Minutes | darts, PyTorch |

Modèles de fondation (hors entraînement, pour la comparaison en zero shot) :

| Modèle | Source (date) | Licence des poids | Variables externes | Remarque |
|---|---|---|---|---|
| Chronos-2 (Amazon) | [arXiv:2510.15821, octobre 2025](https://arxiv.org/abs/2510.15821) | Apache 2.0 (carte Hugging Face) | Oui (variables connues à l'avance) | 1er des comparaisons GIFT-Eval trouvées : taux de victoire 79,8 % contre 70,0 % pour TimesFM-2.5 et 56,0 % pour Moirai-2.0 (chiffres des auteurs) |
| TimesFM 2.5 (Google) | Version 2.5 de 2025 | Apache 2.0 | Non natif selon le tableau 1 de l'article Chronos-2 (à vérifier) | TimesFM 3.0 : poids non commerciaux, donc écarté pour un client |
| Moirai 2.0 (Salesforce) | [arXiv:2511.11698, novembre 2025](https://arxiv.org/abs/2511.11698) | À vérifier sur la page Hugging Face (non confirmé) | Peu | 5e sur GIFT-Eval selon ses auteurs |

## Nouveautés qui concernent notre contexte

1. **Les modèles de fondation acceptent maintenant des variables connues à l'avance** (Chronos-2, octobre 2025). C'est exactement notre calendrier : la remarque du consultant n'est plus un argument réservé aux séries sans variable externe.
2. **Ils sont libres et légers.** Chronos-2 et TimesFM 2.5 sont sous Apache 2.0 et tournent sur processeur : coût d'entraînement nul. Attention : la licence change d'une version à l'autre (TimesFM 3.0 non commercial).
3. **Les études comparatives sont partagées** (d'après des résumés de résultats de recherche, chiffres à confirmer à la lecture des articles) :
   - [*How Foundational are Foundation Models for Time Series Forecasting?*, arXiv:2510.00742, octobre 2025](https://arxiv.org/abs/2510.00742) (Karaouli et al., atelier NeurIPS 2025) : en zero shot, les modèles de fondation réussissent sur des données proches de leur pré-entraînement. Sur un jeu réel (consommation d'un foyer), un petit réseau entraîné de zéro (SAMFormer, MAE 4,28) fait un peu mieux que TimesFM affiné (4,49). Portée limitée : un seul foyer, univarié, anciens modèles.
   - [*When Do Foundation Models Pay Off? A Break-Even Analysis*, arXiv:2607.04919, juillet 2026](https://arxiv.org/abs/2607.04919) (Tan Jerome et Simon, KIT) : sur 30 jeux de données, le zero shot bat les méthodes classiques entraînées sur 18 jeux (dont 16 où elles ne le rattrapent jamais). Les méthodes classiques le rattrapent avec peu de données (5 % ou moins) sur 6 jeux, et tard (20 % ou plus) sur 8. Limites : univarié, baselines classiques non optimisées (ARIMA, ETS, XGBoost), pas de réseau entraîné de zéro, Chronos-Bolt et Moirai plutôt que Chronos-2.
   - [*Assessing the Operational Viability of Foundation Models*, arXiv:2605.24381, mai 2026](https://arxiv.org/abs/2605.24381) : angle coût et exploitation.
   - Cas où un modèle entraîné (XGBoost) reste devant : séries d'énergie.
4. **Les classements ont des limites.** GIFT-Eval est un classement sur de nombreux jeux publics ; les auteurs de Chronos-2 signalent un recouvrement partiel entre leur corpus d'entraînement et la partie entraînement de certains jeux. Nos séries sont fictives : elles ne peuvent pas figurer dans un corpus de pré-entraînement, ce qui rend la comparaison propre. Mais un classement moyen ne dit rien de nos événements rares.
5. **Ce que cela change pour nos choix :**
   - Garder au moins un modèle qui utilise le calendrier (c'est là que le gain est attendu : salons, vacances).
   - Préférer des modèles petits : 1461 jours ne justifient pas un gros Transformer (DLinear montre qu'un modèle linéaire peut suffire).
   - Prévoir Chronos-2 comme modèle de fondation (Apache 2.0, variables futures, processeur).

## Architectures retenues

Une série = 1461 jours par hôtel : c'est peu pour un réseau de neurones (risque de surapprentissage). On vise donc des modèles petits.

Chacun retient une architecture différente. Pour ma part, je retiens N-HiTS.

| Membre du binôme | Architecture | Pourquoi, au regard de nos séries et de nos contraintes |
|---|---|---|
| Frédéric | N-HiTS (**retenu**) | Réseau MLP qui prédit les 14 jours d'un coup. Petit, rapide sur processeur. Prend le calendrier en entrée. Multi-échelle : semaine et année. Réseau, donc variable d'une graine à l'autre : à mesurer (brief). Risque : surapprentissage. |
| Nelson | LightGBM | Arbres : famille différente, donc comparaison plus riche. Utilise nativement le calendrier. Entraînement en secondes. Solide aux concours de prévision de ventes (M5). Risque : tout dépend des variables construites (retards, moyennes). |
| Wassim | TiDE | Réseau MLP encodeur-décodeur avec variables explicatives intégrées. Plus simple que N-HiTS, très léger. Risque : moins connu, donc peu de références pour des séries comme les nôtres. |

Écarté : TFT (trop lourd pour 1461 jours).
