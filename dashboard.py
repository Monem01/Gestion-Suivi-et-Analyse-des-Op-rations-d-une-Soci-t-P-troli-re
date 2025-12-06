# ==============================
# Dashboard interactif amélioré
# ==============================
import streamlit as st
import pandas as pd
import sqlite3
from io import BytesIO

# Connexion à la base SQLite
conn = sqlite3.connect("petro_project.db")
sites_df = pd.read_sql("SELECT * FROM sites", conn)
puits_df = pd.read_sql("SELECT * FROM puits", conn)
production_df = pd.read_sql("SELECT * FROM production", conn)
incidents_df = pd.read_sql("SELECT * FROM incidents", conn)

# Convertir la colonne date en datetime
production_df['date'] = pd.to_datetime(production_df['date'])
incidents_df['date'] = pd.to_datetime(incidents_df['date'])

# ===============================
# Fonction pour télécharger CSV
# ===============================
def convert_df_to_csv(df):
    return df.to_csv(index=False).encode('utf-8')

# ===============================
# Fonction principale du dashboard
# ===============================
def run_dashboard():
    st.title("📊 Tableau de Bord Société Pétrolière")

    # ---- Filtrage par site ----
    site_options = list(sites_df['name'])
    site_select = st.selectbox("Choisir un site :", site_options)
    site_id = sites_df[sites_df['name'] == site_select].id.values[0]

    # ---- Filtrage par puits ----
    puits_site = puits_df[puits_df['site_id'] == site_id]
    puits_options = list(puits_site['name'])
    puits_select = st.selectbox("Choisir un puits :", ["Tous"] + puits_options)

    # ---- Filtrage par mois ----
    mois_options = ["Tous"] + [str(i) for i in range(1, 13)]
    mois_select = st.selectbox("Filtrer par mois :", mois_options)

    # ---- Production ----
    if puits_select == "Tous":
        prod_filter = production_df[production_df['puits_id'].isin(puits_site['id'])]
    else:
        puits_id_selected = puits_site[puits_site['name'] == puits_select].id.values[0]
        prod_filter = production_df[production_df['puits_id'] == puits_id_selected]

    if mois_select != "Tous":
        prod_filter = prod_filter[prod_filter['date'].dt.month == int(mois_select)]

    st.subheader("📈 Production")
    if not prod_filter.empty:
        st.line_chart(prod_filter[['debit','pression','temperature','quantite']])
        st.write("Production cumulée :")
        st.write(prod_filter[['date','puits_id','debit','pression','temperature','quantite']])
        st.download_button(
            label="📥 Télécharger CSV Production",
            data=convert_df_to_csv(prod_filter),
            file_name="production.csv",
            mime="text/csv"
        )
    else:
        st.write("Pas de données de production pour ce filtre.")

    # ---- Incidents ----
    if puits_select == "Tous":
        inc_filter = incidents_df[incidents_df['puits_id'].isin(puits_site['id'])]
    else:
        inc_filter = incidents_df[incidents_df['puits_id'] == puits_id_selected]

    if mois_select != "Tous":
        inc_filter = inc_filter[inc_filter['date'].dt.month == int(mois_select)]

    st.subheader("⚠️ Incidents")
    if not inc_filter.empty:
        st.dataframe(inc_filter[['date','puits_id','type','gravity','description']])
        st.download_button(
            label="📥 Télécharger CSV Incidents",
            data=convert_df_to_csv(inc_filter),
            file_name="incidents.csv",
            mime="text/csv"
        )
    else:
        st.write("Pas d'incidents enregistrés pour ce filtre.")

# ===============================
# Lancer le dashboard
# ===============================
run_dashboard()
