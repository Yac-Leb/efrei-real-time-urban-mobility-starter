import pandas as pd

from data_pipeline.extract import extract_data


data = extract_data()

df = pd.DataFrame(data["vehicles"])

print("\n--- DIMENSIONS ---")
print(df.shape)

print("\n--- COLONNES ---")
print(df.columns.tolist())

print("\n--- TYPES ---")
print(df.dtypes)

print("\n--- VALEURS MANQUANTES ---")
print(df.isna().sum())

print("\n--- IDENTIFIANTS DUPLIQUES ---")
print(df["bike_id"].duplicated().sum())

print("\n--- STATISTIQUES ---")
print(
    df[
        ["current_fuel_percent", "current_range_meters"]
    ].describe()
)

print("\n--- TYPES DE VEHICULES ---")
print(df["vehicle_type_id"].value_counts())

print("\n--- PREMIER VEHICULE BRUT ---")
print(data["vehicles"][0])

print("\n--- METEO ---")
print(data["weather"]["current"])