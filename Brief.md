### Contexte du projet

Lundi 9h, sur Discord. Karim :

> #### Ce qui est à produire
> 
> « Le directeur des opérations d'Escale Atlantique cale ses plannings 2 semaines à l'avance : réception, ménage, petit-déjeuner. Aujourd'hui, il prend les chiffres de l'an dernier et il ajuste au jugé. Résultat : des files d'attente à la réception les jours de pointe, du personnel qui attend les jours creux.

> #### Ce qui est à produire

> #### Ce qui est à produire
> 
> Il veut une prévision du nombre d'arrivées par jour, pour chaque hôtel, à 2 semaines. On a les arrivées quotidiennes depuis la réouverture de juillet 2021 jusqu'à juin 2026, et le calendrier des événements qu'on connaît à l'avance : jours fériés portugais, vacances scolaires des pays d'où viennent nos clients (Royaume-Uni, Espagne, France), salon et congrès à Lisbonne.

> #### Ce qui est à produire

> #### Ce qui est à produire
> 
> Le problème, c'est qu'un consultant lui a dit que plus personne n'entraîne de modèle de prévision : les modèles de fondation, Chronos, TimesFM et les autres, feraient mieux sans entraînement. Je n'ai pas envie de lui répondre avec une opinion.

> #### Ce qui est à produire

> #### Ce qui est à produire
> 
> Alors on fait les choses proprement. Vous vous mettez à deux pour la veille et pour fixer comment on mesure. Ensuite, chacun construit et entraîne son propre modèle, de zéro, sur 2021-2025. L'année juillet 2025 - juin 2026, vous n'y touchee pas lors de l'entrainement, je veux présenter les performances sur cette année là. »

#### Ce qui est à produire

En binôme :

#### Ce qui est à produire

2.  Une fiche de veille (`VEILLE_ARCHITECTURES.md`) : architectures recensées, , architecture retenue par chacun.
3.  Un protocole d'évaluation (`PROTOCOLE.md`) : découpage dans le temps, horizon, points de départ des prévisions, références naïves, métriques.
4.  Un notebook `00_exploration.ipynb` : exploration des séries, références naïves calculées.

En individuel :

#### Ce qui est à produire

2.  Un notebook `01_modele.ipynb` : implémentation, entraînement et réglage de votre modèle, en univarié et multivarié.
3.  Un notebook `02_comparaison.ipynb` : évaluation sur 2025-2026, puis comparaison avec un modèle de fondation en zero shot, analyses.
4.  Une analyse d'une à deux pages (`ANALYSE.md`), qui répond à la question de Karim.

#### Tâches

##### 

Partie 1 — choisir et préparer

En binôme :

#### Ce qui est à produire

2.  Démarrer : charger `arrivees_2021_2025.csv` et `calendrier.csv`. Tracer les deux séries. Repérer la tendance, la saisonnalité annuelle et hebdomadaire.
3.  Mener la veille : recenser les architectures de prévision qu'on peut entraîner soi-même, des approches statistiques aux réseaux de neurones. Chaque membre du binôme en retient une, différente de celle de l'autre, en justifiant le choix par les caractéristiques de nos séries.
4.  Fixer le protocole : comment découper 2021-2025 pour régler les modèles sans tricher ? Combien de points de départ de prévision, à quelle fréquence ? Quelles métriques, et pourquoi ?
5.  Mesurer les références naïves : au moins deux prévisions naïves (par exemple la semaine précédente, le même jour l'année précédente), évaluées avec le protocole.

##### 

Partie 2 — entraîner et comparer

En individuel :

#### Ce qui est à produire

2.  Implémenter votre architecture : une première version, entraînée sur la série seule, qui produit une prévision à 14 jours depuis n'importe quel point de départ.
3.  Entraîner et régler : régler les hyperparamètres par validation croisée dans le temps, à l'intérieur de 2021-2025.
4.  Ajouter le calendrier : intégrer les variables du calendrier et mesurer leur apport.
5.  Évaluer une seule fois : figer vos deux versions, puis les évaluer sur juillet 2025 - juin 2026 (`arrivees_2025_2026.csv`)

En binôme :

#### Ce qui est à produire

2.  Confronter : comparer vos deux architectures sur le même protocole. Laquelle gagne, où, et pourquoi ?
3.  Choisir et installer un modèle de fondation: un modèle récent, en accès libre, utilisable sur processeur, avec une licence compatible avec un usage pour un client.
4.  Prévoir en zero shot avec le même protocole que pour vos modèles.
5.  Analyser : comparer tous les modèles, références naïves comprises. Ne pas s'arrêter à la moyenne : par hôtel, par saison, par horizon (de 1 à 14 jours), jours d'événement et autres jours. Que se passe-t-il les jours de salon ou de congrès, qui ne reviennent que quelques fois dans l'historique ? Un écart entre deux modèles est-il plus grand que la variabilité d'un entraînement à l'autre ou d'un point de départ à l'autre ?
6.  Rédiger l'analyse : en 2026, les modèles de fondation ont-ils déjà détrôné les approches connues ? Appuyer la réponse sur vos mesures et sur ce que publient les classements et les études récentes, en distinguant ce qu'ils permettent de conclure et ce qu'ils ne permettent pas. Ajouter ce que cela implique pour le client : précision, coût d'entraînement et de calcul, maintenance.

### Modalités pédagogiques

-   2h en binômes pour choisir les modèles à implémenter et la manière de les évaluer
-   4h en individuel pour implémenter en évaluer chacun son type de modèle
-   5h en binôme pour :
-   confronter les performances
-   comparer avec un modèle de fondation récent
-   rédiger les conclusions pour Karim

### Modalités d'évaluation

-   \- Analyse des dépots
-   \- Questions posées par le formateur lors de la séquence d'e-learning tutoré sur ce qui a été compris

### Critères de performance

-   1\. La veille compare plusieurs architectures avec des sources datées, et chaque choix est justifié par les caractéristiques des séries et par les contraintes (processeur, temps d'entraînement, variables externes).
-   2\. Le protocole est fixé avant l'entraînement : découpage dans le temps sans fuite d'information, références naïves, métriques justifiées. L'année 2025-2026 n'est utilisée qu'une fois.
-   3\. Le modèle est entraîné depuis zéro, réglé par validation croisée dans le temps, et le surapprentissage est contrôlé.
-   4\. L'apport du calendrier est mesuré, y compris sur les jours où il doit agir.
-   5\. Le modèle de fondation est évalué avec le même protocole, et les écarts sont analysés par segment et au regard de leur variabilité.
-   6\. L'analyse répond à la question en confrontant les mesures aux sources publiées, et en précise les limites, notamment sur les événements rares.

## Livrables

1 à rendre

1.  Deux liens déposés sur Simplonline : - \`M4-veille-<prénom1>-<prénom2>\` - \`M4-prevision-<prénom>\`