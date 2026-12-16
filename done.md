# Ce qui a été fait, raconté simplement

## L'histoire en une phrase

Karim veut savoir combien de clients arrivent chaque jour dans chaque hôtel, 14 jours à l'avance. Un consultant lui dit qu'il n'est plus utile d'entraîner un modèle, car les modèles de fondation (Chronos, TimesFM) font mieux sans entraînement. Notre travail : mesurer proprement, pour répondre avec des chiffres.

Deux hôtels : **Centre** (Lisbonne, ville) et **Océan** (Algarve, resort). Données : arrivées par jour de juillet 2021 à juin 2025 (1461 jours), plus un calendrier d'événements connus à l'avance. L'année juillet 2025 - juin 2026 est gardée pour la fin.

---

## Partie 1 : choisir et préparer (en binôme)

### 1. Regarder les données (`00_exploration.ipynb`)
- **Tendance :** forte hausse à la réouverture (2021-22), puis stable.
- **Saison :** creux en hiver, pic en avril, et une semaine type différente selon l'hôtel.
- **Bruit :** très fort. Un jour s'écarte de 37 % de son niveau habituel.
- **Calendrier :** le Centre réagit aux salons (×2) et congrès (×1,6), l'Océan aux vacances anglaises et espagnoles.
- **Piège :** salons et congrès sont rares, seulement 4 de chaque dans l'historique d'entraînement.

### 2. La veille (`VEILLE_ARCHITECTURES.md`)
- J'ai recensé 9 familles de modèles, avec sources et dates, des méthodes statistiques aux réseaux de neurones.
- **Nouveauté qui compte pour nous :** Chronos-2 (octobre 2025) accepte maintenant les variables connues à l'avance, comme notre calendrier. L'argument du consultant est donc sérieux.
- **Choix :** chacun prend une architecture différente. Frédéric : N-HiTS. Nelson : LightGBM. Wassim : TiDE. TFT est écarté (trop lourd pour 1461 jours).

### 3. Le protocole (`PROTOCOLE.md`, codé dans le notebook)
Le principe : tester comme en vrai, sans jamais montrer le futur au modèle.
- **Découpage :** 3 essais, chacun entraîné sur le passé et testé sur les 12 mois suivants.
- **Prévisions :** une toutes les 7 jours, 14 jours chacune (51 par essai).
- **Métriques :** MAE (clients par jour), WAPE (en %), MASE (comparaison à la semaine précédente), biais.
- Le protocole a été fixé avant tout entraînement.

### 4. Les références naïves
- Quatre prévisions simples sans apprentissage. La meilleure : **moyenne des 4 dernières semaines**, avec une erreur de 26 clients par jour au Centre et 15 à l'Océan (environ 40 % des arrivées).
- C'est le niveau à battre.

---

## Partie 2 : entraîner et comparer (individuel, Frédéric)

### 5. Première version (`01_modele.ipynb`)
- Architecture **N-HiTS**, écrite de zéro en PyTorch : des petits réseaux en série qui regardent l'historique à plusieurs échelles.
- Un modèle par hôtel, les 56 derniers jours en entrée, 14 jours en sortie.
- Dès le départ, il bat la référence naïve.

### 6. Entraîner et régler
- **Réglage :** 13 combinaisons testées par validation croisée dans le temps. Le réglage compte peu : le meilleur fait presque comme celui par défaut.
- **Surapprentissage :** contrôlé par un arrêt précoce, du dropout et une pénalité sur les poids. L'erreur sur données vues reste plus petite que sur données nouvelles (rapport de 1,1 à 1,7), surtout sur le 1er essai, qui n'a qu'une année d'entraînement.
- **Graines :** chaque entraînement a un peu de hasard. J'ai refait 5 entraînements pour mesurer cette variabilité. C'est le seuil sous lequel un écart n'est pas fiable.

### 7. Ajouter le calendrier
- Même modèle et mêmes réglages, avec les 9 indicateurs du calendrier en plus. Seul le calendrier change.
- **Océan :** gain réel, environ 6 %.
- **Centre :** pas de gain en moyenne.
- **Jours de salon/congrès (Centre) :** l'erreur baisse de 71 à 54 clients par jour, mais sur seulement 16 prévisions-jours. C'est indicatif.

### 8. Évaluation finale (`02_comparaison.ipynb`), faite une seule fois
- Les modèles ont été figés (entraînés sur 2021-2025, enregistrés dans `models/`), puis testés sur juillet 2025 - juin 2026.

| MAE (clients par jour) | Centre | Océan |
|---|---|---|
| Meilleure référence naïve | 27,84 | 18,69 |
| N-HiTS A : série seule | 24,07 (−13,5 %) | 15,71 (−15,9 %) |
| N-HiTS B : avec calendrier | 24,19 (−13,1 %) | 14,73 (−21,2 %) |

Le pourcentage compare l'erreur du modèle à celle de la meilleure référence naïve : (27,84 − 24,07) / 27,84 = 13,5 %.

- **Les deux versions battent toutes les références naïves**, y compris la meilleure (celle du tableau) : 13 à 14 % d'erreur en moins au Centre, 16 à 21 % à l'Océan.
- Les résultats sont cohérents avec la validation, donc pas de surajustement au réglage.
- Les deux versions sous-estiment un peu (1 à 2 clients par jour), ce qui peut créer des files d'attente.

---

### 9. Confronter N-HiTS et LightGBM
- Comparaison avec les résultats provisoires de Nelson (totaux par hôtel : MAE, WAPE, RMSE, biais).
- **Aucun gagnant net :** écarts de 0,17 à 0,44 client par jour, du même ordre que la variabilité entre entraînements.
- **Calendrier :** il aide LightGBM au Centre (0,63), pas N-HiTS. À l'Océan, il aide les deux autant.
- **Biais :** LightGBM sous-estime plus au Centre (−5 contre −1 à −2 clients par jour).
- **Contrôle :** nos références naïves et celles de Nelson diffèrent de 0,10 client par jour au plus.

---

## Partie 2 (suite) : le modèle de fondation

### 10. Choisir et installer Chronos-2
- **Choix :** Chronos-2 d'Amazon (octobre 2025). Licence Apache 2.0 (vérifiée sur Hugging Face), 120 millions de paramètres, tourne sur processeur, accepte le calendrier.
- **Installation :** dans un environnement séparé `parcours-fm`, comme conseillé par le projet.

### 11. Prévoir sans entraînement (zero shot)
- Le script `scripts/prevoir_chronos2.py` prévoit avec **le même protocole** (mêmes dates, 14 jours). Les réglages ont été fixés avant de voir les résultats : historique complet, prévision = médiane.
- Les prévisions sont enregistrées dans `results/`, puis évaluées dans `02_comparaison.ipynb` avec les mêmes fonctions que nos modèles.

### 12. Analyser
Résultats sur 2025-2026 (MAE en clients par jour) :

| | Centre | Océan |
|---|---|---|
| Meilleure référence naïve | 27,84 | 18,69 |
| N-HiTS A / B | 24,07 / 24,19 | 15,71 / 14,73 |
| Chronos-2 série seule / avec calendrier | 23,42 / 23,47 | 14,88 / 14,49 |

- **Chronos-2 sans entraînement fait aussi bien, voire un peu mieux que N-HiTS** (3 à 5 %). L'écart est faible et fragile.
- **Il ne détrône pas clairement N-HiTS :** avec le calendrier, l'écart n'est plus net.
- **Jours de salon/congrès (Centre) :** N-HiTS avec calendrier est le meilleur (54), Chronos-2 est le moins bon (74 à 77), même après les références naïves (61). Seulement 16 prévisions-jours, donc indicatif.
- **Biais :** Chronos-2 sous-estime nettement au Centre (environ −6 clients par jour), N-HiTS bien moins.
- **Coût :** Chronos-2 pèse 478 Mo et met 0,8 s par prévision (6,5 s avec calendrier). N-HiTS pèse quelques Ko et met 0,01 s, mais demande un entraînement et un réglage.

---

### 13. Rédiger l'analyse (`ANALYSE.md`)
- **Brouillon rédigé :** environ 1 000 mots, avec la réponse à Karim, nos mesures, les sources publiées, les limites et les conséquences pour le client.
- **Réponse :** les modèles de fondation n'ont pas détrôné N-HiTS sur nos données. Chronos-2 fait aussi bien sans entraînement, mais il est moins bon les jours de salon et de congrès.
- **Sources :** trois articles (Chronos-2, étude « break-even », Karaouli et al.), avec pour chacun ce qu'il permet de conclure et ce qu'il ne permet pas.
- **Veille corrigée** après la lecture des articles (nombre de jeux de l'étude « break-even », variables de TimesFM 2.5).

---

## Ce qui reste à faire

**Dépend de Nelson et Wassim**
- **Tâche 9 (faite avec les résultats provisoires de Nelson) :** N-HiTS contre LightGBM, aucun gagnant net. À refaire avec ses résultats définitifs, et à compléter avec TiDE (Wassim).
- **Aligner les protocoles :** vérifier que tous les modèles utilisent les mêmes dates de départ et les mêmes métriques, ceux de `PROTOCOLE.md`.
- **Mettre à jour `ANALYSE.md` :** remplacer les chiffres provisoires de LightGBM par les définitifs, et ajouter TiDE.

**De mon côté**
- **Relire les articles cités** dans `ANALYSE.md` et dans la veille. Les pages ont été lues en partie seulement, donc les chiffres sont à confirmer. La licence de Moirai 2.0 reste à vérifier.
- **Relire `ANALYSE.md`**, en particulier la recommandation finale, qui doit refléter mon avis.
- **Renseigner `VEILLE_ARCHITECTURES.md` et `PROTOCOLE.md`:** noms du binôme et date, à compléter avec les autres membres.

**Avant de rendre**
- **Rendus :** deux dépôts sur Simplonline, `M4-veille-<prénom1>-<prénom2>` et `M4-prevision-<prénom>`.

## Où trouver quoi

| Fichier | Contenu |
|---|---|
| `VEILLE_ARCHITECTURES.md` | Architectures recensées et choix |
| `PROTOCOLE.md` | Découpage, prévisions, métriques, références |
| `ANALYSE.md` | Réponse à Karim (brouillon, à compléter avec la tâche 9) |
| `notebooks/00_exploration.ipynb` | Données, protocole codé, références naïves |
| `notebooks/01_modele.ipynb` | N-HiTS, réglage, calendrier, modèles figés |
| `notebooks/02_comparaison.ipynb` | Évaluation finale (tâche 8), Chronos-2 (tâches 10 et 11), analyse (tâche 12) |
| `models/` | Poids enregistrés (20 modèles) et `reglage.json` |
| `scripts/prevoir_chronos2.py` | Prévisions zero shot de Chronos-2 (environnement `parcours-fm`) |
| `results/` | Prévisions de Chronos-2 et temps de calcul |
