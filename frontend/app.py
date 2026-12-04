import os

import pandas as pd
import requests
import streamlit as st
import plotly.express as px

from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="Urban Mobility Intelligence",
    layout="wide"
)

st.title("Urban Mobility Intelligence")
st.caption("Suivi des véhicules Dott à Paris")


def get_data(endpoint, params=None):
    response = requests.get(
        f"{API_URL}{endpoint}",
        params=params,
        timeout=30
    )
    response.raise_for_status()
    return response.json()

st.sidebar.header("Filtres")

battery = st.sidebar.slider(
    "Batterie (%)", 0, 100, (0, 100)
)

autonomy = st.sidebar.slider(
    "Autonomie (km)", 0, 150, (0, 150)
)

availability = st.sidebar.selectbox(
    "Disponibilité",
    ["Tous", "Disponibles", "Indisponibles"]
)

vehicle_type = st.sidebar.selectbox(
    "Type de véhicule",
    ["Tous", "dott_bicycle"]
)

hours = st.sidebar.selectbox(
    "Période historique (heures)",
    [1, 6, 12, 24, 48, 168],
    index=3
)

st.sidebar.button("Actualiser les données")

params = {
    "min_battery": battery[0],
    "max_battery": battery[1],
    "min_range": autonomy[0]
}

if autonomy[1] < 150:
    params["max_range"] = autonomy[1]

if availability != "Tous":
    params["available"] = availability == "Disponibles"

if vehicle_type != "Tous":
    params["vehicle_type"] = vehicle_type



try:
    metrics = get_data("/metrics")
    weather = get_data("/weather")

    df = pd.DataFrame(
        get_data("/vehicles", params)
    )

    history = pd.DataFrame(
        get_data("/metrics/history", {"hours": hours})
    )

except requests.RequestException:
    st.error("Impossible de communiquer avec FastAPI.")
    st.stop()

last_update = pd.to_datetime(
    metrics["ingested_at"], utc=True
).tz_convert("Europe/Paris")

st.caption(
    f"Dernière ingestion : {last_update:%d/%m/%Y %H:%M:%S}"
)



st.header("Indicateurs globaux")


def format_metric(value, unit):
    if value is None:
        return "N/A"
    return f"{value:.2f} {unit}"


c1, c2, c3, c4 = st.columns(4)

c1.metric("Total véhicules", metrics["total_vehicles"])
c2.metric("Disponibles", metrics["available_vehicles"])
c3.metric(
    "Batterie moyenne",
    format_metric(metrics["avg_battery"], "%")
)
c4.metric("Batterie critique", metrics["critical_vehicles"])

c5, c6, c7 = st.columns(3)

c5.metric("Désactivés", metrics["disabled_vehicles"])
c6.metric("Réservés", metrics["reserved_vehicles"])
c7.metric(
    "Autonomie moyenne",
    format_metric(metrics["avg_range_km"], "km")
)

st.header("Conditions météorologiques à Paris")

w1, w2, w3, w4 = st.columns(4)

w1.metric(
    "Température",
    format_metric(weather["temperature_c"], "°C")
)

w2.metric(
    "Humidité",
    format_metric(weather["humidity_percent"], "%")
)

w3.metric(
    "Précipitations",
    format_metric(weather["precipitation_mm"], "mm")
)

w4.metric(
    "Vitesse du vent",
    format_metric(weather["wind_speed_kmh"], "km/h")
)

st.caption("Source : Open-Meteo — dernière collecte ETL")


st.header("Carte des véhicules")

st.write(f"Véhicules après filtrage : {len(df)}")

if not df.empty:

    def battery_status(value):
        if pd.isna(value):
            return "Inconnue"
        if value < 20:
            return "Critique"
        if value < 40:
            return "Faible"
        return "Normale"

    df["battery_status"] = df["battery_percent"].apply(
        battery_status
    )

    fig_map = px.scatter_map(
        df,
        lat="latitude",
        lon="longitude",
        color="battery_status",
        color_discrete_map={
            "Critique": "red",
            "Faible": "orange",
            "Normale": "green",
            "Inconnue": "gray"
        },
        hover_name="vehicle_id",
        hover_data=[
            "battery_percent",
            "range_km",
            "vehicle_type",
            "is_available"
        ],
        zoom=11,
        center={"lat": 48.8566, "lon": 2.3522},
        map_style="open-street-map",
        height=600
    )

    fig_map.update_traces(marker={"size": 7})

    selection = st.plotly_chart(
        fig_map,
        use_container_width=True,
        on_select="rerun",
        selection_mode="points"
    )

    if selection.selection.points:
        point = selection.selection.points[0]
        vehicle_id = point.get("hovertext")

        if vehicle_id:
            st.subheader("Véhicule sélectionné")
            st.dataframe(
                df[df["vehicle_id"] == vehicle_id]
            )

else:
    st.warning("Aucun véhicule ne correspond aux filtres.")



st.header("Distribution des véhicules")

if not df.empty:

    col1, col2 = st.columns(2)

    with col1:
        fig = px.histogram(
            df,
            x="battery_percent",
            nbins=20,
            title="Distribution des batteries",
            labels={"battery_percent": "Batterie (%)"}
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.histogram(
            df,
            x="range_km",
            nbins=20,
            title="Distribution des autonomies",
            labels={"range_km": "Autonomie (km)"}
        )
        st.plotly_chart(fig, use_container_width=True)

    fig = px.pie(
        df,
        names="battery_status",
        title="Répartition des niveaux de batterie",
        color="battery_status",
        color_discrete_map={
            "Critique": "red",
            "Faible": "orange",
            "Normale": "green",
            "Inconnue": "gray"
        }
    )

    st.plotly_chart(fig, use_container_width=True)



st.header("Statuts des véhicules")

if not df.empty:

    statuses = pd.DataFrame({
        "Statut": [
            "Disponibles",
            "Désactivés",
            "Réservés"
        ],
        "Nombre": [
            df["is_available"].eq(True).sum(),
            df["is_disabled"].eq(True).sum(),
            df["is_reserved"].eq(True).sum()
        ]
    })

    fig = px.bar(
        statuses,
        x="Statut",
        y="Nombre",
        color="Statut"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "La disponibilité est estimée à partir du flux Dott. "
        "Elle ne garantit pas la possibilité de louer un véhicule."
    )


st.header("Évolution historique")

if not history.empty:

    history["ingested_at"] = pd.to_datetime(
        history["ingested_at"], utc=True
    ).dt.tz_convert("Europe/Paris")

    col1, col2 = st.columns(2)

    with col1:
        fig = px.line(
            history,
            x="ingested_at",
            y="avg_battery",
            markers=True,
            title="Évolution de la batterie moyenne",
            labels={
                "ingested_at": "Date",
                "avg_battery": "Batterie (%)"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.line(
            history,
            x="ingested_at",
            y="critical_vehicles",
            markers=True,
            title="Évolution des véhicules critiques",
            labels={
                "ingested_at": "Date",
                "critical_vehicles": "Véhicules critiques"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

else:
    st.info("Aucun historique pour cette période.")