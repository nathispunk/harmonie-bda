import os
import random
import pandas as pd
import numpy as np
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()
client = MongoClient(os.getenv("MONGO_URI_ADMIN"))
db = client["harmonie_db"]
col_canciones = db["canciones"]

def convertir_duracion_a_segundos(valor: str) -> int:
   #Corregir el formato que Excel no puede modificar
   # día, hora:minutos:segundos a segundos
    partes = str(valor).split(":")
    return int(partes[0]) * 60 + int(partes[1])

def extraer_anio(fecha):
    if pd.isna(fecha):
        return None
    # pd.to_datetime lee '2018-05-04' y '04/05/2018' por igual
    # esta función arregla un detalle técnico para leer las fechas en un formato
    fecha_dt = pd.to_datetime(fecha, errors="coerce")
    if pd.isna(fecha_dt):
        return None
    return int(fecha_dt.year)

def cargar_catalogo():
    ruta_csv = os.path.join("data", "Catalogo_canciones.csv")
    df = pd.read_csv(ruta_csv, encoding="latin1")

    # Limpieza (al usar segundos esto nos ayuda más tarde con las funciones de agregación)

    df["duracion_seg"] = df["Duration"].apply(convertir_duracion_a_segundos)
    df["anio"] = df["Album Date"].apply(extraer_anio)
    df["es_explicita"] = df["Explicit"].str.lower() == "yes"

    # Renombrar columnas
    df_limpio = pd.DataFrame({
        "csv_index": df["Index"].astype(int),
        "titulo": df["Song"],
        "artista": df["Artist"],
        "album": df["Album"],
        "anio": df["anio"],
        "duracion_seg": df["duracion_seg"],
        "bpm": df["BPM"],
        "tonalidad": df["Key"],
        "es_explicita": df["es_explicita"],
        "spotify_id": df["Spotify Track Id"],
        "isrc": df["ISRC"],
        "reproducciones": [random.randint(10, 95) for _ in range(len(df))]
    })

    # Reemplazar Nan por None
    df_limpio = df_limpio.replace({np.nan: None})
    catalogo_canciones = df_limpio.to_dict(orient="records")

    # Reemplazar colecciones e insertar
    col_canciones.delete_many({})
    col_canciones.create_index("csv_index", unique=True)
    col_canciones.create_index("isrc", unique=True)

    res = col_canciones.insert_many(catalogo_canciones)
    print(f"Catálogo cargado: {len(res.inserted_ids)} canciones insertadas.")

if __name__ == "__main__":
    try:
        cargar_catalogo()
    except Exception as e:
        print(f"Error al cargar catálogo: {e}")
    finally:
        client.close()