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
| TimesFM 2.5 (Google) | Version 2.5 de 2025 | Apache 2.0 | Via un module de régression | TimesFM 3.0 : poids non commerciaux, donc écarté pour un client |
| Moirai 2.0 (Salesforce) | [arXiv:2511.11698, novembre 2025](https://arxiv.org/abs/2511.11698) | À vérifier sur la page Hugging Face (non confirmé) | Peu | 5e sur GIFT-Eval selon ses auteurs |

## Nouveautés qui concernent notre contexte

1. **Les modèles de fondation acceptent maintenant des variables connues à l'avance** (Chronos-2, octobre 2025). C'est exactement notre calendrier : la remarque du consultant n'est plus un argument réservé aux séries sans variable externe.
2. **Ils sont libres et légers.** Chronos-2 et TimesFM 2.5 sont sous Apache 2.0 et tournent sur processeur : coût d'entraînement nul. Attention : la licence change d'une version à l'autre (TimesFM 3.0 non commercial).
3. **Les études comparatives sont partagées** (résumés issus de nos recherches, chiffres à confirmer à la lecture des articles) :
   - [*How Foundational are Foundation Models for Time Series Forecasting?*, arXiv:2510.00742, octobre 2025](https://arxiv.org/abs/2510.00742) : les modèles affinés ne battent pas systématiquement les modèles entraînés de zéro.
   - [*When Do Foundation Models Pay Off? A Break-Even Analysis*, arXiv:2607.04919, juillet 2026](https://arxiv.org/abs/2607.04919) : sur 30 jeux de données, le zero shot bat les méthodes classiques entraînées sur 16 à 19 jeux ; les méthodes classiques gagnent sur les séries lisses et persistantes. Elle compare à partir de combien de données un modèle entraîné rattrape un modèle de fondation.
   - [*Assessing the Operational Viability of Foundation Models*, arXiv:2605.24381, mai 2026](https://arxiv.org/abs/2605.24381) : angle coût et exploitation.
   - Cas où un modèle entraîné (XGBoost) reste devant : séries d'énergie.
4. **Les classements ont des limites.** GIFT-Eval est un classement sur de nombreux jeux publics ; les auteurs de Chronos-2 signalent un recouvrement partiel entre leur corpus d'entraînement et la partie entraînement de certains jeux. Nos séries sont fictives : elles ne peuvent pas figurer dans un corpus de pré-entraînement, ce qui rend la comparaison propre. Mais un classement moyen ne dit rien de nos événements rares.
5. **Ce que cela change pour nos choix :**
   - Garder au moins un modèle qui utilise le calendrier (c'est là que le gain est attendu : salons, vacances).
   - Préférer des modèles petits : 1461 jours ne justifient pas un gros Transformer (DLinear montre qu'un modèle linéaire peut suffire).
   - Prévoir Chronos-2 comme modèle de fondation (Apache 2.0, variables futures, processeur).

## Architectures retenues

Une série = 1461 jours par hôtel : c'est peu pour un réseau de neurones (risque de surapprentissage). On vise donc des modèles petits.

Proposition, à confirmer avec le binôme (chacun prend une architecture différente).

| Membre du binôme | Architecture | Pourquoi, au regard de nos séries et de nos contraintes |
|---|---|---|
| Frédéric | N-HiTS (proposé) | Réseau MLP qui prédit les 14 jours d'un coup. Petit, rapide sur processeur. Prend le calendrier en entrée. Multi-échelle : semaine et année. Réseau, donc variable d'une graine à l'autre : à mesurer (brief). Risque : surapprentissage. |
| Nelson | LightGBM | Arbres : famille différente, donc comparaison plus riche. Utilise nativement le calendrier. Entraînement en secondes. Solide aux concours de prévision de ventes (M5). Risque : tout dépend des variables construites (retards, moyennes). |
| Wassim | TiDE (alternative) | Réseau MLP encodeur-décodeur avec variables explicatives intégrées. Plus simple que N-HiTS, très léger. Risque : moins connu, donc peu de références pour des séries comme les nôtres. |

Écarté : TFT (trop lourd pour 1461 jours).
