# En 2026, les modèles de fondation ont-ils déjà détrôné les approches connues ?

Pour : Karim — Rédigé par : Frédéric

## En une phrase

Pas sur nos données : Chronos-2, sans aucun entraînement, fait aussi bien que le réseau que j'ai entraîné (N-HiTS), parfois un peu mieux, mais il ne le surpasse pas nettement et il est moins bon les jours de salon et de congrès. Le consultant a raison sur un point (le zero shot est compétitif), mais « plus personne n'entraîne de modèle » est exagéré.

## Ce que montrent nos mesures

Évaluation sur juillet 2025 - juin 2026, utilisée une seule fois : 51 dates de départ, prévision à 14 jours, erreur moyenne (MAE) en clients par jour. N-HiTS : moyenne de 5 entraînements.

| Modèle | Centre | Océan |
|---|---|---|
| Même jour l'an dernier (proche de la pratique actuelle) | 32,47 | 19,64 |
| Meilleure référence naïve (moyenne des 4 dernières semaines) | 27,84 | 18,69 |
| N-HiTS, série seule | 24,07 | 15,71 |
| N-HiTS, avec calendrier | 24,19 | 14,73 |
| LightGBM (Nelson, résultats provisoires), série seule | 24,51 | 15,88 |
| LightGBM, avec calendrier | 23,88 | 14,94 |
| Chronos-2 zero shot, série seule | 23,42 | 14,88 |
| Chronos-2 zero shot, avec calendrier | 23,47 | 14,49 |

- **Tous les modèles battent les références naïves**, de 20 à 28 % par rapport au « même jour l'an dernier ».
- **LightGBM contre N-HiTS :** même niveau (écarts de 0,17 à 0,44 client par jour, dans les deux sens, du même ordre que la variabilité entre entraînements). LightGBM profite mieux du calendrier au Centre (gain de 0,63 contre −0,11) mais sous-estime plus (−5 contre −1 à −2 clients par jour).
- **Chronos-2 contre N-HiTS :** 3 à 5 % d'avance sans calendrier. L'écart est faible : avec le calendrier, il n'est plus net (Centre 0,71 client par jour, intervalle de confiance de −0,01 à 1,47). Il est du même ordre que la variabilité d'un entraînement à l'autre de N-HiTS (0,1 à 0,5).
- **Calendrier :** il aide N-HiTS à l'Océan (gain de 0,98, net), pas au Centre. Il apporte peu à Chronos-2.
- **Jours de salon et de congrès (Centre) :** N-HiTS avec calendrier est le meilleur (53,8), puis la référence naïve (61,1), puis Chronos-2 (74 à 77). Le modèle de fondation ne tire pas parti du calendrier sur ces jours rares.
- **Biais :** Chronos-2 sous-estime les arrivées au Centre d'environ 6 clients par jour (8 %), N-HiTS de 1 à 2. Cela peut créer des files d'attente les jours de pointe.
- **Horizon et saison :** l'erreur croît à peine de 1 à 14 jours, et l'ordre des modèles change peu selon la saison (écarts de 1 à 2 clients par jour).

## Ce que disent les sources publiées

- **Chronos-2** ([Ansari et al., arXiv:2510.15821, octobre 2025](https://arxiv.org/abs/2510.15821)). Ses auteurs (Amazon) le placent en tête des classements publics fev-bench et GIFT-Eval parmi les modèles de fondation, avec le plus fort gain sur les tâches à variables connues à l'avance. *Ce que cela permet de conclure :* c'est le meilleur modèle de fondation libre à ce jour, ce qui justifie notre choix. *Ce que cela ne permet pas :* l'article ne le compare pas à des réseaux entraînés sur la tâche, et les classements moyennent de nombreux jeux de données, pas notre cas. Les auteurs signalent aussi un recouvrement partiel du pré-entraînement avec certains jeux de GIFT-Eval.
- **Tan Jerome et Simon** ([arXiv:2607.04919, juillet 2026](https://arxiv.org/abs/2607.04919)). Sur 30 jeux de données, le zero shot bat les méthodes classiques entraînées sur 18 jeux ; elles le rattrapent avec peu de données sur 6 jeux et tard sur 8. *Cela permet de conclure :* le zero shot est un bon point de départ quand les données sont rares. *Cela ne permet pas :* de conclure qu'il bat un modèle bien construit, car l'étude est univariée, les méthodes classiques ne sont pas optimisées, et aucun réseau entraîné de zéro n'est testé.
- **Karaouli et al.** ([arXiv:2510.00742, octobre 2025](https://arxiv.org/abs/2510.00742)). Les modèles de fondation réussissent sur des données proches de leur pré-entraînement. Sur un jeu réel (consommation d'un foyer), un petit réseau entraîné de zéro fait un peu mieux que TimesFM affiné. *Portée limitée :* un seul foyer, univarié, modèles plus anciens que Chronos-2.

**Bilan :** nos mesures vont dans le même sens que ces sources : le zero shot est compétitif, sans écraser un modèle entraîné. Aucune source ne permet de conclure sur nos jours d'événement rares, ni de généraliser au-delà de nos deux hôtels.

## Limites

- **Peu de données de test :** une année, 51 dates de départ, deux hôtels. Les dates sont espacées de 7 jours mais prévoient 14 jours : elles se chevauchent, donc les intervalles de confiance sont un peu optimistes.
- **Événements rares :** seulement 16 prévisions-jours de salon ou de congrès au Centre (environ 8 jours distincts), et 4 salons et 4 congrès dans l'entraînement. Les conclusions sur ces jours sont indicatives.
- **Séries fictives :** Chronos-2 ne peut pas les avoir vues en pré-entraînement, ce qui rend la comparaison propre, mais ne dit rien d'un cas réel.
- **Réglage limité :** 13 combinaisons testées pour N-HiTS, aucun réglage pour Chronos-2 (historique complet, médiane).
- **Non testé :** affiner Chronos-2 sur nos données, d'autres modèles de fondation, TiDE (modèle de mon binôme, pas inclus). Les résultats de LightGBM sont provisoires : seuls des totaux par hôtel sont disponibles, sans détail par jour d'événement ni variabilité.

## Conséquences pour le client

- **Précision :** équivalente entre Chronos-2 et N-HiTS, et nettement meilleure que les références naïves. Les jours de salon et de congrès, le modèle entraîné avec calendrier est le plus fiable.
- **Coût d'entraînement et de calcul :** Chronos-2 n'a aucun entraînement ; il pèse 478 Mo et met 0,8 seconde par prévision (6,5 secondes avec calendrier) sur un processeur. N-HiTS pèse quelques centaines de Ko et prévoit en 0,01 seconde, mais demande un entraînement (quelques dizaines de secondes par modèle) et un réglage (environ 35 minutes). Dans les deux cas, c'est négligeable pour une prévision hebdomadaire.
- **Maintenance :** N-HiTS demande de le réentraîner régulièrement et de surveiller sa dérive. Chronos-2 évite cela, mais dépend d'un modèle externe : une nouvelle version change les prévisions, et la licence varie d'une version à l'autre (Apache 2.0 pour Chronos-2, non commerciale pour TimesFM 3.0).
- **Risque :** un biais de sous-estimation de 6 clients par jour au Centre (Chronos-2) doit être corrigé avant utilisation en planning.
- **Recommandation :** démarrer avec Chronos-2 en zero shot, qui coûte peu, puis garder un modèle entraîné avec calendrier pour les jours d'événement.
