import os
import streamlit as st
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from dotenv import load_dotenv

load_dotenv()

@st.cache_resource
def obtener_bd():
    """
    Establece y almacena en caché la conexión con MongoDB Atlas
    usando el usuario técnico de la aplicación (rol readWrite).
    """
    uri = os.getenv("MONGO_URI_APP")
    if not uri:
        st.error("No se encontró MONGO_URI_APP en el archivo .env.")
        st.stop()

    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        # Verificar que el clúster responde
        client.admin.command("ping")
        return client["harmonie_db"]
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        st.error(f"Error al conectar con MongoDB Atlas: {e}")
        st.stop()