
# ===============================
# LES LIBRAIRIES
# ===============================
import sqlite3
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix

# ===============================
# CREATION DE LA BASE DE DONNEES
# ===============================
conn = sqlite3.connect('petro_project.db')
cursor = conn.cursor()
print(" Base de données SQLite créée")

# Tables
cursor.execute("""
CREATE TABLE IF NOT EXISTS sites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    location TEXT
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS puits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    site_id INTEGER,
    name TEXT NOT NULL,
    status TEXT,
    FOREIGN KEY(site_id) REFERENCES sites(id)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS equipes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    lead TEXT
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS interventions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    puits_id INTEGER,
    equipe_id INTEGER,
    date TEXT,
    type TEXT,
    notes TEXT,
    FOREIGN KEY(puits_id) REFERENCES puits(id),
    FOREIGN KEY(equipe_id) REFERENCES equipes(id)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS production (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    puits_id INTEGER,
    date TEXT,
    debit REAL,
    pression REAL,
    temperature REAL,
    quantite REAL,
    FOREIGN KEY(puits_id) REFERENCES puits(id)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    puits_id INTEGER,
    date TEXT,
    type TEXT,
    gravity INTEGER,
    description TEXT,
    FOREIGN KEY(puits_id) REFERENCES puits(id)
);
""")
conn.commit()
print(" Tables créées avec succès")

# ===============================
#  FONCTIONS CRUD
# ===============================

# 3.1 Ajouter un site
def ajouter_site(name, location):
    cursor.execute("INSERT INTO sites (name, location) VALUES (?, ?)", (name, location))
    conn.commit()
    print(f"✅ Site ajouté : {name}")

# 3.2 Ajouter un puits
def ajouter_puits(site_id, name, status="Actif"):
    cursor.execute("INSERT INTO puits (site_id, name, status) VALUES (?, ?, ?)",
                   (site_id, name, status))
    conn.commit()

# 3.3 Ajouter une équipe
def ajouter_equipe(name, lead):
    cursor.execute("INSERT INTO equipes (name, lead) VALUES (?, ?)", (name, lead))
    conn.commit()

# 3.4 Ajouter une intervention
def ajouter_intervention(puits_id, equipe_id, date, type_op, notes=""):
    cursor.execute("""
        INSERT INTO interventions (puits_id, equipe_id, date, type, notes)
        VALUES (?, ?, ?, ?, ?)
    """, (puits_id, equipe_id, date, type_op, notes))
    conn.commit()

# 3.5 Enregistrer production
def enregistrer_production(puits_id, date, debit, pression, temperature, quantite):
    cursor.execute("""
        INSERT INTO production (puits_id, date, debit, pression, temperature, quantite)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (puits_id, date, debit, pression, temperature, quantite))
    conn.commit()

# 3.6 Enregistrer incident
def enregistrer_incident(puits_id, date, type_incident, gravity, description):
    cursor.execute("""
        INSERT INTO incidents (puits_id, date, type, gravity, description)
        VALUES (?, ?, ?, ?, ?)
    """, (puits_id, date, type_incident, gravity, description))
    conn.commit()


# ===============================
#  CREATION DES DONNEES SYNTHETIQUES PAR MOIS
# ===============================

# 4.1 Ajouter sites
sites_list = ["Tunis","Ariana","Ben Arous","Manouba","Nabeul","Zaghouan",
              "Beja","Jendouba","Kef","Siliana","Kairouan","Kasserine",
              "Sidi Bouzid","Sousse","Monastir","Mahdia","Sfax","Gafsa",
              "Tozeur","Kebili","Gabes","Medenine"]
for site in sites_list:
    ajouter_site(site, site)

# 4.2 Ajouter puits (5 puits par site)
for site_id in range(1, len(sites_list)+1):
    for i in range(1, 6):
        ajouter_puits(site_id, f"Puits_{site_id}_{i}")

# 4.3 Ajouter équipes
equipes_list = [("Team Alpha","Ing. Ali"),("Team Beta","Ing. Sami"),("Team Gamma","Ing. Leila")]
for name, lead in equipes_list:
    ajouter_equipe(name, lead)

# 4.4 Génération production par mois
def generer_production_mensuelle():
    # Pour chaque puits
    for puits_id in range(1, len(sites_list)*5 +1):
        for mois in range(1,13):
            date = f"2025-{mois:02d}-15"
            debit = round(random.uniform(80,150),1)
            pression = round(random.uniform(60,90),1)
            temperature = round(random.uniform(45,85),1)
            quantite = round(debit * 24 * random.uniform(0.8,1.2))  # approx barils/jour
            enregistrer_production(puits_id, date, debit, pression, temperature, quantite)

# 4.5 Génération incidents aléatoires
def generer_incidents_aleatoires():
    types = ["Fuite","Panne","Anomalie"]
    for puits_id in range(1, len(sites_list)*5 +1):
        if random.random() < 0.3:  # 30% chance d'incident par puits par an
            mois = random.randint(1,12)
            date = f"2025-{mois:02d}-{random.randint(1,28)}"
            type_inc = random.choice(types)
            gravity = random.randint(1,5)
            description = f"{type_inc} détectée sur puits {puits_id}"
            enregistrer_incident(puits_id, date, type_inc, gravity, description)

# Générer les données
generer_production_mensuelle()
generer_incidents_aleatoires()
print(" Dataset synthétique généré")

# ===============================
#  ANALYSE DES DONNEES
# ===============================
# Charger les tables dans pandas
sites_df = pd.read_sql("SELECT * FROM sites", conn)
puits_df = pd.read_sql("SELECT * FROM puits", conn)
equipes_df = pd.read_sql("SELECT * FROM equipes", conn)
production_df = pd.read_sql("SELECT * FROM production", conn)
incidents_df = pd.read_sql("SELECT * FROM incidents", conn)

# 5.1 Production totale par site
prod_par_site = pd.read_sql("""
SELECT s.name AS site, SUM(p.quantite) AS production_totale
FROM production p
JOIN puits pu ON p.puits_id = pu.id
JOIN sites s ON pu.site_id = s.id
GROUP BY s.id
""", conn)
print(prod_par_site)

# Visualisation
plt.figure(figsize=(15,5))
plt.bar(prod_par_site['site'], prod_par_site['production_totale'], color='orange')
plt.xticks(rotation=45)
plt.ylabel("Production totale (barils)")
plt.title("Production Totale par Site")
plt.show()

# 5.2 Taux de disponibilité des puits
# un puits avec incident gravity>=4 est indisponible ce mois-là
puits_incidents = incidents_df[incidents_df['gravity']>=4]
# Nombre de mois où un puits a produit
puits_dispo = production_df.groupby('puits_id').size().reset_index(name='total_mois')
# Nombre de mois où un puits est indisponible (incident grave)
puits_dispo['indisponible'] = puits_dispo['puits_id'].apply(
    lambda x: puits_incidents[puits_incidents.puits_id==x].shape[0])

puits_dispo['taux_disponibilite'] = 1 - puits_dispo['indisponible']/puits_dispo['total_mois']
print(puits_dispo[['puits_id','taux_disponibilite']])

# 5.3 Nombre d'incidents par puits
inc_par_puits = incidents_df.groupby('puits_id').size().reset_index(name='total_incidents')
plt.figure(figsize=(15,4))
plt.bar(inc_par_puits['puits_id'], inc_par_puits['total_incidents'], color='red')
plt.title("Nombre d'incidents par puits")
plt.show()

# ===============================
#  MODELE PREDICTIF - PANNES
# ===============================
# Préparation dataset : prédire si incident gravity>=4
# Fusion production + incidents
merged = pd.merge(production_df, incidents_df[['puits_id','gravity']], on='puits_id', how='left')
merged['gravity'] = merged['gravity'].fillna(0)
merged['incident_critique'] = (merged['gravity']>=4).astype(int)

# Features et target
X = merged[['debit','pression','temperature','quantite']]
y = merged['incident_critique']

# Split train/test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Random Forest
rf = RandomForestClassifier(n_estimators=200, random_state=42)
rf.fit(X_train, y_train)
y_pred = rf.predict(X_test)

print(" Evaluation du modèle :")
print(classification_report(y_test, y_pred))
print("Matrice de confusion :\n", confusion_matrix(y_test, y_pred))
print("Importance des variables :", rf.feature_importances_)

# ===============================
# FIN DU CODE
# ===============================
