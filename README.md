# Escale Atlantique — Prévoir les arrivées à 2 semaines

> Squelette de départ du brief **M4B1** (FastIA).

## Structure

```
data/arrivees_2021_2025.csv   # arrivées quotidiennes par hôtel, juillet 2021 - juin 2025
data/calendrier.csv           # événements connus à l'avance, juillet 2021 - juin 2026
notebooks/
  00_exploration.ipynb        # binôme : séries, protocole, références naïves (tâches 1, 3, 4)
  01_modele.ipynb             # individuel : implémenter, entraîner, régler, calendrier (tâches 5-7)
  02_comparaison.ipynb        # individuel : évaluation finale, modèle de fondation, analyses (tâches 8-12)
VEILLE_ARCHITECTURES.md       
PROTOCOLE.md                  
ANALYSE.md                    
```

`data/arrivees_2025_2026.csv` (juillet 2025 - juin 2026) est remis par le formateur à la tâche 8. Le déposer alors dans `data/`.

## Démarrage

```bash
python -m venv .venv
```

```bash
.venv\Scripts\Activate.ps1
```

```bash
pip install -r requirements.txt
```

Puis installer PyTorch et la bibliothèque de votre architecture (voir `requirements.txt`).

## Données

- `arrivees_*.csv` : `date`, `centre` (hôtel de Lisbonne), `ocean` (resort de l'Algarve). Nombre de clients arrivés ce jour-là, réservations annulées exclues.
- `calendrier.csv` : `date`, puis un indicateur 0/1 par type d'événement : `ferie` et `veille_ferie` (jours fériés portugais), `fetes_fin_annee` (24, 25 et 31 décembre), `vacances_gb`, `vacances_es`, `vacances_fr` (Toussaint et Noël), `vacances_fr_zones` (hiver et printemps, toutes zones confondues), `salon` et `congres` (événements professionnels à Lisbonne, de l'avant-veille au lendemain de l'ouverture). 

Séries fictives, créées pour la formation à partir des profils de deux hôtels réels.

## Règles

- Tout tourne sur votre poste : aucun service de prévision en ligne. Seuls les modèles pré-entraînés sont téléchargés.
- L'année juillet 2025 - juin 2026 ne sert qu'une fois, à la fin. Aucun réglage ne doit en dépendre.
- Fixer les graines aléatoires.
