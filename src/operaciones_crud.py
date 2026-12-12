from bson.objectid import ObjectId
from pymongo.errors import DuplicateKeyError
try:
    from db_connection import obtener_bd
except ModuleNotFoundError:
    from src.db_connection import obtener_bd

db = obtener_bd()
col_usuarios = db["usuarios"]
col_canciones = db["canciones"]
col_playlists = db["playlists"]

# ==============================================================================
# 1. OPERACIONES DE USUARIOS (Login, Registro y Comunidad)
# ==============================================================================

def obtener_todos_los_usuarios() -> list:
    """Devuelve la lista de perfiles para el desplegable del Login y Amigos."""
    return list(col_usuarios.find({}, {"password": 0}))

def validar_login(usuario: str, password: str) -> dict | None:
    """Verifica credenciales en texto plano y devuelve el perfil sin contraseña."""
    user_doc = col_usuarios.find_one({"usuario": usuario, "password": password})
    if user_doc:
        user_doc.pop("password", None)
        return user_doc
    return None

def registrar_usuario(usuario: str, nombre: str, password: str, bio: str = "") -> tuple[bool, str]:
    """Crea un usuario nuevo con avatar por defecto. Controla duplicados."""
    nuevo_usuario = {
        "usuario": usuario.strip().lower(),
        "nombre": nombre.strip(),
        "password": password,
        "icono": "src/assets/avatars/default.png",
        "bio": bio.strip() or "Nuevo miembro en Harmonie."
    }
    try:
        col_usuarios.insert_one(nuevo_usuario)
        return True, "Cuenta creada con éxito. Ya puedes iniciar sesión."
    except DuplicateKeyError:
        return False, "Ese nombre de usuario ya está en uso. Elige otro."
    except Exception as e:
        return False, f"Error al registrar usuario: {e}"

# ==============================================================================
# 2. OPERACIONES DEL CATÁLOGO DE CANCIONES (Búsqueda, Reproducción, Insert)
# ==============================================================================

def buscar_canciones(texto_busqueda: str = "", ordenar_por: str = "titulo_asc", limite: int = 100) -> list:
    """Busca por título, artista o álbum usando $regex y ordena resultados."""
    filtro = {}
    if texto_busqueda.strip():
        regex = {"$regex": texto_busqueda.strip(), "$options": "i"}
        filtro = {"$or": [{"titulo": regex}, {"artista": regex}, {"album": regex}]}

    criterios_orden = {
        "titulo_asc": ("titulo", 1),
        "titulo_desc": ("titulo", -1),
        "anio_reciente": ("anio", -1),
        "anio_antiguo": ("anio", 1),
        "mas_escuchadas": ("reproducciones", -1)
    }
    campo, direccion = criterios_orden.get(ordenar_por, ("titulo", 1))

    cursor = col_canciones.find(filtro).sort(campo, direccion).limit(limite)
    return list(cursor)

def incrementar_reproduccion(id_cancion: str) -> bool:
    """Suma +1 al contador de reproducciones de una canción ($inc)."""
    res = col_canciones.update_one(
        {"_id": ObjectId(id_cancion)},
        {"$inc": {"reproducciones": 1}}
    )
    return res.modified_count > 0

def agregar_cancion_catalogo(titulo: str, artista: str, album: str, anio: int, duracion_seg: int, es_explicita: bool = False) -> tuple[bool, str]:
    """Permite a cualquier usuario logueado añadir una canción nueva al catálogo."""
    # Obtener el siguiente csv_index disponible
    ultima = col_canciones.find_one(sort=[("csv_index", -1)])
    siguiente_index = (ultima["csv_index"] + 1) if ultima and "csv_index" in ultima else 3000

    nueva_cancion = {
        "csv_index": siguiente_index,
        "titulo": titulo.strip(),
        "artista": artista.strip(),
        "album": album.strip() or "Sencillo",
        "anio": int(anio),
        "duracion_seg": int(duracion_seg),
        "bpm": None,
        "tonalidad": None,
        "es_explicita": es_explicita,
        "spotify_id": None,
        "isrc": f"CUSTOM-{siguiente_index}",
        "reproducciones": 1
    }
    try:
        col_canciones.insert_one(nueva_cancion)
        return True, f"'{titulo}' agregada al catálogo global."
    except Exception as e:
        return False, f"Error al agregar canción: {e}"

# ==============================================================================
# 3. OPERACIONES DE PLAYLISTS (CRUD con control de dueño y privacidad)
# ==============================================================================

def obtener_playlists_usuario(usuario: str, solo_publicas: bool = False) -> list:
    """Trae todas las playlists de un usuario (o solo las públicas si es un amigo)."""
    filtro = {"creador": usuario}
    if solo_publicas:
        filtro["privacidad"] = "publica"
    return list(col_playlists.find(filtro))

def obtener_detalles_canciones_playlist(lista_ids: list) -> list:
    """Recibe una lista de ObjectId y devuelve los documentos completos de esas canciones."""
    if not lista_ids:
        return []
    return list(col_canciones.find({"_id": {"$in": lista_ids}}))

def crear_playlist(nombre: str, creador: str, privacidad: str = "publica") -> tuple[bool, str]:
    """Crea una nueva playlist vacía para el usuario logueado."""
    if not nombre.strip():
        return False, "El nombre de la playlist no puede estar vacío."
    nueva_pl = {
        "nombre": nombre.strip(),
        "creador": creador,
        "privacidad": privacidad,
        "canciones_ids": []
    }
    col_playlists.insert_one(nueva_pl)
    return True, f"Playlist '{nombre}' creada."

def agregar_cancion_a_playlist(id_playlist: str, creador: str, id_cancion: str) -> bool:
    """Añade una canción usando $addToSet (evita duplicados) solo si el usuario es el dueño."""
    res = col_playlists.update_one(
        {"_id": ObjectId(id_playlist), "creador": creador},
        {"$addToSet": {"canciones_ids": ObjectId(id_cancion)}}
    )
    return res.modified_count > 0

def quitar_cancion_de_playlist(id_playlist: str, creador: str, id_cancion: str) -> bool:
    """Elimina una canción de la playlist usando $pull solo si el usuario es el dueño."""
    res = col_playlists.update_one(
        {"_id": ObjectId(id_playlist), "creador": creador},
        {"$pull": {"canciones_ids": ObjectId(id_cancion)}}
    )
    return res.modified_count > 0

def cambiar_privacidad_playlist(id_playlist: str, creador: str, nueva_privacidad: str) -> bool:
    """Alterna entre 'publica' y 'privada' verificando propiedad."""
    res = col_playlists.update_one(
        {"_id": ObjectId(id_playlist), "creador": creador},
        {"$set": {"privacidad": nueva_privacidad}}
    )
    return res.modified_count > 0

def eliminar_playlist(id_playlist: str, creador: str) -> bool:
    """Borra la playlist completa solo si pertenece al usuario logueado."""
    res = col_playlists.delete_one({"_id": ObjectId(id_playlist), "creador": creador})
    return res.deleted_count > 0

if __name__ == "__main__":
    print("Usuarios encontrados:", len(obtener_todos_los_usuarios()))
    print("Canciones encontradas:", len(buscar_canciones(limite=5)))