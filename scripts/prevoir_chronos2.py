"""Prévisions zero shot de Chronos-2 (modèle de fondation) avec le même protocole que nos modèles.

« Zero shot » = le modèle n'est pas entraîné sur nos données : il prévoit directement
à partir de l'historique qu'on lui donne.

À lancer dans l'environnement `parcours-fm` (Chronos est installé à part, voir requirements.txt) :
    python scripts/prevoir_chronos2.py

Réglages fixés AVANT de regarder les résultats (aucun réglage sur 2025-2026) :
  - contexte = tout l'historique connu à l'origine t (arrivées jusqu'à t) ;
  - prévision ponctuelle = médiane (quantile 0,5) ;
  - 2 hôtels prévus séparément (pas d'apprentissage croisé entre séries) ;
  - version « série seule » : aucune variable ;
  - version « calendrier » : les 9 indicateurs de calendrier.csv.

Sorties :
  - results/chronos2_serie.csv
  - results/chronos2_calendrier.csv
  - results/chronos2_temps.json
"""

# json : écrire les temps de calcul dans un fichier texte.
import json

# time : mesurer les durées de calcul.
import time

# Path : manipuler les chemins de fichiers.
from pathlib import Path

# pandas : manipuler les tableaux de données et les dates.
import pandas as pd

# torch : moteur de calcul utilisé par Chronos-2 (on s'en sert ici pour régler le nombre de coeurs).
import torch

# Chronos2Pipeline : l'outil qui charge le modèle Chronos-2 et fait les prévisions.
from chronos import Chronos2Pipeline

# ----------------------------------------------------------------------------
# Paramètres
# ----------------------------------------------------------------------------
# Dossier du projet : on part de l'emplacement de ce fichier (dans scripts/) et on remonte d'un
# niveau.
ROOT = Path(__file__).resolve().parent.parent

# Nombre de coeurs du processeur utilisés pour le calcul.
NB_COEURS = 4

# Nom du modèle sur Hugging Face : ses poids sont téléchargés une fois, puis gardés en cache.
MODELE = "amazon/chronos-2"

# Protocole (le même que dans 00_exploration.ipynb)
# Horizon de prévision : 14 jours (le même que pour nos modèles).
HORIZON = 14

# Pas entre deux dates de départ : une prévision tous les 7 jours.
PAS = 7

# Période d'évaluation finale : juillet 2025 à juin 2026.
DEBUT, FIN = "2025-07-01", "2026-06-30"

# Les deux versions évaluées : « serie » (série seule) et « calendrier » (avec les indicateurs
# d'événements).
VERSIONS = ["serie", "calendrier"]


# ----------------------------------------------------------------------------
# Données
# ----------------------------------------------------------------------------
# Charge les fichiers de données et prépare les tableaux utilisés par le reste du script.
def charger_donnees():
    """Renvoie l'historique complet des arrivées (2021 à 2026) et le calendrier."""

    # Arrivées quotidiennes de juillet 2021 à juin 2025 (entraînement), la date servant d'index.
    arrivees = pd.read_csv(ROOT / "data" / "arrivees_2021_2025.csv", parse_dates=["date"], index_col="date")

    # Arrivées de juillet 2025 à juin 2026 (jeu d'évaluation remis par le formateur).
    test = pd.read_csv(ROOT / "data" / "arrivees_2025_2026.csv", parse_dates=["date"], index_col="date")

    # Calendrier des événements connus à l'avance (fériés, vacances, salons, congrès).
    calendrier = pd.read_csv(ROOT / "data" / "calendrier.csv", parse_dates=["date"], index_col="date")

    # Historique complet de 2021 à 2026 : à chaque origine t, on n'en garde que les jours jusqu'à t.
    donnees = pd.concat([arrivees, test])

    # Chronos attend une colonne nommée « timestamp » pour la date : on sort la date de l'index et on
    # la renomme.
    calendrier = calendrier.reset_index().rename(columns={"date": "timestamp"})

    # Renvoie l'historique complet et le calendrier.
    return donnees, calendrier


# Dates de départ des prévisions, avec la même règle que le protocole : une tous les 7 jours, le
# dernier jour prévu ne dépasse pas la fin de la période.
def calculer_origines():
    """Dates d'origine des prévisions, avec la même règle que le protocole.

    Le 1er jour prévu est DEBUT ; le dernier jour prévu ne dépasse pas FIN.
    """

    # Première origine : la veille du 1er jour à prévoir, pour que la 1re prévision commence
    # exactement le 1er juillet 2025.
    premiere = pd.Timestamp(DEBUT) - pd.Timedelta(days=1)

    # Dernière origine : 14 jours avant la fin, pour que les 14 jours prévus restent dans la période.
    derniere = pd.Timestamp(FIN) - pd.Timedelta(days=HORIZON)

    # Toutes les dates entre les deux, une tous les 7 jours (51 origines).
    return pd.date_range(premiere, derniere, freq=f"{PAS}D")


# Prépare ce que le modèle a le droit de connaître à la date t : l'historique jusqu'à t, au format «
# long » (une ligne par hôtel et par jour).
def contexte(donnees, t):
    """Historique jusqu'à t, au format long : une ligne par hôtel et par jour."""

    # Garde uniquement les jours jusqu'à t incluse : aucune information du futur (sinon les résultats
    # seraient truqués).
    hist = donnees.loc[:t]

    # Pour chaque hôtel, un petit tableau avec : id = nom de l'hôtel, timestamp = date, target =
    # arrivées (la valeur à prévoir).
    par_hotel = [
        pd.DataFrame({"id": hotel, "timestamp": hist.index, "target": hist[hotel].values})
        for hotel in hist.columns
    ]

    # Colle les tableaux des deux hôtels en un seul.
    return pd.concat(par_hotel, ignore_index=True)


# Liste les 14 jours à prévoir (t+1 à t+14), pour chaque hôtel. Sert à fournir au modèle le calendrier
# futur.
def jours_a_prevoir(colonnes, t):
    """Les 14 jours à prévoir (t+1 à t+14), pour chaque hôtel."""

    # Les 14 dates qui suivent l'origine t.
    jours = pd.date_range(t + pd.Timedelta(days=1), periods=HORIZON)

    # Un tableau par hôtel : le nom de l'hôtel et les 14 dates.
    par_hotel = [pd.DataFrame({"id": hotel, "timestamp": jours}) for hotel in colonnes]

    # Colle les tableaux des deux hôtels en un seul.
    return pd.concat(par_hotel, ignore_index=True)


# ----------------------------------------------------------------------------
# Prévision
# ----------------------------------------------------------------------------
# Fait une prévision à 14 jours depuis l'origine t, avec la version demandée (« serie » ou «
# calendrier »).
# Renvoie un tableau : origine, date prévue, hôtel, valeur prévue (yhat = médiane de la prévision).
def prevoir(pipeline, donnees, calendrier, t, version):
    """Prévision à 14 jours depuis l'origine t. Renvoie : origine, date, hotel, yhat (médiane)."""

    # Ce que le modèle connaît à la date t.
    ctx = contexte(donnees, t)

    # Options communes aux deux versions, transmises à Chronos-2 :
    options = dict(
        # nombre de jours à prévoir ;
        prediction_length=HORIZON,

        # on ne demande que la médiane (quantile 0,5) comme prévision ponctuelle ;
        quantile_levels=[0.5],

        # noms des colonnes : identifiant de la série (l'hôtel), date, et valeur à prévoir.
        id_column="id",
        timestamp_column="timestamp",
        target="target",
    )

    # Version avec calendrier :
    if version == "calendrier":
        # ajoute au contexte les indicateurs de calendrier des jours passés (le modèle voit comment
        # les événements ont influencé les arrivées) ;
        ctx = ctx.merge(calendrier, on="timestamp")

        # prépare les 14 jours à prévoir avec leurs indicateurs de calendrier (connus à l'avance) ;
        futur = jours_a_prevoir(donnees.columns, t).merge(calendrier, on="timestamp")

        # lance la prévision en fournissant ces variables futures.
        pred = pipeline.predict_df(ctx, future_df=futur, **options)

    # Version série seule :
    else:
        # le modèle ne reçoit que les arrivées passées.
        pred = pipeline.predict_df(ctx, **options)

    # Renomme les colonnes comme dans le notebook : hôtel, date prévue, valeur prévue (« 0.5 » est le
    # nom de la colonne de la médiane).
    pred = pred.rename(columns={"id": "hotel", "timestamp": "date", "0.5": "yhat"})

    # Ajoute la date de départ de cette prévision.
    pred["origine"] = t

    # Renvoie uniquement les 4 colonnes utiles.
    return pred[["origine", "date", "hotel", "yhat"]]


# ----------------------------------------------------------------------------
# Programme principal
# ----------------------------------------------------------------------------
# Programme principal : charge les données et le modèle, puis fait les prévisions pour chaque version
# et les enregistre.
def main():
    # Règle le nombre de coeurs du processeur utilisés.
    torch.set_num_threads(NB_COEURS)

    # Charge l'historique complet et le calendrier.
    donnees, calendrier = charger_donnees()

    # Calcule les 51 dates de départ des prévisions.
    origines = calculer_origines()

    # Lance un chronomètre pour mesurer le temps de chargement du modèle.
    debut = time.time()

    # Charge Chronos-2 (poids téléchargés la 1re fois), avec un calcul sur processeur (cpu).
    pipeline = Chronos2Pipeline.from_pretrained(MODELE, device_map="cpu")

    # Dictionnaire des temps de calcul : chargement du modèle et nombre d'origines.
    temps = {"chargement_s": round(time.time() - debut, 1), "nb_origines": len(origines)}

    # Pour chaque version (série seule, puis avec calendrier) :
    for version in VERSIONS:
        # chronomètre de cette version ;
        debut = time.time()

        # une prévision par date de départ (51 au total) ;
        prevues = [prevoir(pipeline, donnees, calendrier, t, version) for t in origines]

        # enregistre toutes les prévisions dans results/ : le notebook 02_comparaison.ipynb les relira
        # ;
        pd.concat(prevues).to_csv(ROOT / "results" / f"chronos2_{version}.csv", index=False)

        # durée totale de cette version ;
        duree = time.time() - debut

        # garde la durée totale ;
        temps[f"{version}_total_s"] = round(duree, 1)

        # garde la durée moyenne d'une prévision ;
        temps[f"{version}_par_origine_s"] = round(duree / len(origines), 2)

        # affiche l'avancement.
        print(version, "terminé", temps[f"{version}_total_s"], "s", flush=True)

    # Enregistre les temps de calcul : ils servent à comparer le coût de Chronos-2 et celui de N-HiTS.
    (ROOT / "results" / "chronos2_temps.json").write_text(json.dumps(temps, indent=2))

    # Affiche le récapitulatif des temps.
    print(temps)


# Ce bloc ne s'exécute que si on lance le fichier directement (python scripts/prevoir_chronos2.py),
# pas si on l'importe.
if __name__ == "__main__":
    # Lance le programme principal.
    main()
