# ╴╴╴╴╴⊹ꮺ˚ ╴╴╴╴╴⊹˚ ╴╴╴╴˚ೃ ╴╴
# Funciones de agregación

from db_connection import obtener_bd

db = obtener_bd()
col_canciones = db["canciones"]
col_playlists = db["playlists"]

def obtener_metricas_generales() -> dict:
    # Calcula el total de canciones, playlists y minutos acumulados en playlists
    total_canciones = col_canciones.count_documents({})
    total_playlists = col_playlists.count_documents({})

    pipeline_minutos = [
        {"$unwind": "$canciones_ids"},
        {
            "$lookup": {
                "from": "canciones",
                "localField": "canciones_ids",
                "foreignField": "_id",
                "as": "info_cancion"
            }
        },
        {"$unwind": "$info_cancion"},
        {
            "$group": {
                "_id": None,
                "total_segundos": {"$sum": "$info_cancion.duracion_seg"},
                "total_guardadas": {"$sum": 1}
            }
        }
    ]
    res = list(col_playlists.aggregate(pipeline_minutos))
    total_min = round(res[0]["total_segundos"] / 60, 1) if res else 0
    total_guardadas = res[0]["total_guardadas"] if res else 0

    return {
        "total_canciones": total_canciones,
        "total_playlists": total_playlists,
        "total_minutos_playlists": total_min,
        "total_canciones_en_playlists": total_guardadas
    }

def obtener_top_artistas_playlists(limite: int = 5) -> list:
    # Top artistas más incluidos en todas las playlists de todos los usuarios
    pipeline = [
        {"$unwind": "$canciones_ids"},
        {
            "$lookup": {
                "from": "canciones",
                "localField": "canciones_ids",
                "foreignField": "_id",
                "as": "cancion"
            }
        },
        {"$unwind": "$cancion"},
        {
            "$group": {
                "_id": "$cancion.artista",
                "apariciones": {"$sum": 1}
            }
        },
        {"$sort": {"apariciones": -1}},
        {"$limit": limite},
        {"$project": {"_id": 0, "artista": "$_id", "apariciones": 1}}
    ]
    return list(col_playlists.aggregate(pipeline))

def obtener_top_canciones_reproducidas(limite: int = 5) -> list:
    # Top canciones más escuchadas de todo el catálogo
    pipeline = [
        {"$sort": {"reproducciones": -1}},
        {"$limit": limite},
        {
            "$project": {
                "_id": 0,
                "titulo": 1,
                "artista": 1,
                "reproducciones": 1
            }
        }
    ]
    return list(col_canciones.aggregate(pipeline))

def obtener_distribucion_decadas() -> list:
    # Agrupa las canciones del catálogo por década
    pipeline = [
        {"$match": {"anio": {"$ne": None}}},
        {
            "$project": {
                "decada": {
                    "$concat": [
                        {"$toString": {"$subtract": ["$anio", {"$mod": ["$anio", 10]}]}},
                        "s"
                    ]
                }
            }
        },
        {"$group": {"_id": "$decada", "cantidad": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
        {"$project": {"_id": 0, "decada": "$_id", "cantidad": 1}}
    ]
    return list(col_canciones.aggregate(pipeline))

def obtener_distribucion_explicita() -> list:
    # Cuenta cuántas canciones son explícitas vs. aptas para todo público
    pipeline = [
        {"$group": {"_id": "$es_explicita", "cantidad": {"$sum": 1}}},
        {
            "$project": {
                "_id": 0,
                "tipo": {
                    "$cond": {"if": "$_id", "then": "Explícita", "else": "Limpia"}
                },
                "cantidad": 1
            }
        }
    ]
    return list(col_canciones.aggregate(pipeline))