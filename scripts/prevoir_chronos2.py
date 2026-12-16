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
import json
import time
from pathlib import Path

import pandas as pd
import torch
from chronos import Chronos2Pipeline

# ----------------------------------------------------------------------------
# Paramètres
# ----------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent    # dossier du projet (le script est dans scripts/)
NB_COEURS = 4                                    # nombre de coeurs du processeur utilisés
MODELE = "amazon/chronos-2"                      # modèle de fondation (Hugging Face)

# Protocole (le même que dans 00_exploration.ipynb)
HORIZON = 14                                     # prévoir 14 jours
PAS = 7                                          # une prévision tous les 7 jours
DEBUT, FIN = "2025-07-01", "2026-06-30"          # période d'évaluation finale

VERSIONS = ["serie", "calendrier"]               # les deux versions évaluées


# ----------------------------------------------------------------------------
# Données
# ----------------------------------------------------------------------------
def charger_donnees():
    """Renvoie l'historique complet des arrivées (2021 à 2026) et le calendrier."""
    arrivees = pd.read_csv(ROOT / "data" / "arrivees_2021_2025.csv", parse_dates=["date"], index_col="date")
    test = pd.read_csv(ROOT / "data" / "arrivees_2025_2026.csv", parse_dates=["date"], index_col="date")
    calendrier = pd.read_csv(ROOT / "data" / "calendrier.csv", parse_dates=["date"], index_col="date")

    donnees = pd.concat([arrivees, test])        # à l'origine t, on n'en garde que les jours <= t
    # Chronos attend une colonne « timestamp » pour la date
    calendrier = calendrier.reset_index().rename(columns={"date": "timestamp"})
    return donnees, calendrier


def calculer_origines():
    """Dates d'origine des prévisions, avec la même règle que le protocole.

    Le 1er jour prévu est DEBUT ; le dernier jour prévu ne dépasse pas FIN.
    """
    premiere = pd.Timestamp(DEBUT) - pd.Timedelta(days=1)
    derniere = pd.Timestamp(FIN) - pd.Timedelta(days=HORIZON)
    return pd.date_range(premiere, derniere, freq=f"{PAS}D")


def contexte(donnees, t):
    """Historique jusqu'à t, au format long : une ligne par hôtel et par jour."""
    hist = donnees.loc[:t]                       # aucune information postérieure à l'origine
    par_hotel = [
        pd.DataFrame({"id": hotel, "timestamp": hist.index, "target": hist[hotel].values})
        for hotel in hist.columns
    ]
    return pd.concat(par_hotel, ignore_index=True)


def jours_a_prevoir(colonnes, t):
    """Les 14 jours à prévoir (t+1 à t+14), pour chaque hôtel."""
    jours = pd.date_range(t + pd.Timedelta(days=1), periods=HORIZON)
    par_hotel = [pd.DataFrame({"id": hotel, "timestamp": jours}) for hotel in colonnes]
    return pd.concat(par_hotel, ignore_index=True)


# ----------------------------------------------------------------------------
# Prévision
# ----------------------------------------------------------------------------
def prevoir(pipeline, donnees, calendrier, t, version):
    """Prévision à 14 jours depuis l'origine t. Renvoie : origine, date, hotel, yhat (médiane)."""
    ctx = contexte(donnees, t)                   # ce que le modèle connaît à la date t
    options = dict(
        prediction_length=HORIZON,
        quantile_levels=[0.5],                   # on ne garde que la médiane
        id_column="id",
        timestamp_column="timestamp",
        target="target",
    )

    if version == "calendrier":
        # Variables connues à l'avance : passées (contexte) et futures (jours à prévoir)
        ctx = ctx.merge(calendrier, on="timestamp")
        futur = jours_a_prevoir(donnees.columns, t).merge(calendrier, on="timestamp")
        pred = pipeline.predict_df(ctx, future_df=futur, **options)
    else:
        # Série seule : le modèle ne reçoit que les arrivées passées
        pred = pipeline.predict_df(ctx, **options)

    # Noms de colonnes alignés sur ceux du notebook : hôtel, date prévue, valeur prévue
    pred = pred.rename(columns={"id": "hotel", "timestamp": "date", "0.5": "yhat"})
    pred["origine"] = t                          # date de départ de cette prévision
    return pred[["origine", "date", "hotel", "yhat"]]


# ----------------------------------------------------------------------------
# Programme principal
# ----------------------------------------------------------------------------
def main():
    torch.set_num_threads(NB_COEURS)
    donnees, calendrier = charger_donnees()
    origines = calculer_origines()

    # Chargement du modèle (poids téléchargés une fois, puis gardés en cache), calcul sur processeur
    debut = time.time()
    pipeline = Chronos2Pipeline.from_pretrained(MODELE, device_map="cpu")
    temps = {"chargement_s": round(time.time() - debut, 1), "nb_origines": len(origines)}

    for version in VERSIONS:
        debut = time.time()
        prevues = [prevoir(pipeline, donnees, calendrier, t, version) for t in origines]

        # Prévisions enregistrées, relues ensuite par 02_comparaison.ipynb
        pd.concat(prevues).to_csv(ROOT / "results" / f"chronos2_{version}.csv", index=False)

        duree = time.time() - debut
        temps[f"{version}_total_s"] = round(duree, 1)                       # temps total
        temps[f"{version}_par_origine_s"] = round(duree / len(origines), 2)  # temps par prévision
        print(version, "terminé", temps[f"{version}_total_s"], "s", flush=True)

    # Temps de calcul enregistrés : ils servent à l'analyse du coût du modèle de fondation
    (ROOT / "results" / "chronos2_temps.json").write_text(json.dumps(temps, indent=2))
    print(temps)


if __name__ == "__main__":
    main()
