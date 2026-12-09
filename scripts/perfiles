import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

# Conexión con privilegios de administrador para poblar la BD
MONGO_URI = os.getenv("MONGO_URI_ADMIN", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI)
db = client["harmonie_db"]
col_usuarios = db["usuarios"]

# ╴╴╴╴╴⊹ꮺ˚ ╴╴╴╴╴⊹˚ ╴╴╴╴˚ೃ ╴╴╴╴╴╴╴⊹ꮺ˚ ╴╴╴╴╴⊹˚ ╴╴╴╴˚ೃ ╴╴
# Usuarios creados previamente

usuarios_iniciales = [
    {
        "usuario": "Nath",                
        "nombre": "nathispunk",     
        "password": "CLAVE_1",                     
        "icono": "src/assets/avatars/avatar1.png",
        "bio": "⊙⊝⊜"
    },
    {
        "usuario": "Luisa Fernanda",       
        "nombre": "lufermibu",
        "password": "CLAVE_2",
        "icono": "src/assets/avatars/avatar2.png",
        "bio": "I am so evolved, now I ask for more."
    },
    {
        "usuario": "USUARIO_3",                    
        "nombre": "NOMBRE_COMPLETO_3",             
        "password": "CLAVE_3",
        "icono": "src/assets/avatars/avatar3.png",
        "bio": "system.out.print('hola')"
    }
]

def cargar_usuarios():
    # Limpiar solo la colección de usuarios
    col_usuarios.delete_many({})

    # Índice único para evitar usernames repetidos al registrar cuentas nuevas
    col_usuarios.create_index("usuario", unique=True)

    res = col_usuarios.insert_many(usuarios_iniciales)
    print(f"Usuarios listos: {len(res.inserted_ids)} perfiles precargados en 'harmonie_db'.")

if __name__ == "__main__":
    try:
        cargar_usuarios()
    except Exception as e:
        print(f"Error al cargar usuarios: {e}")
    finally:
        client.close()