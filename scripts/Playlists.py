# ╴╴╴╴╴⊹ꮺ˚ ╴╴╴╴╴⊹˚ ╴╴╴╴˚ೃ ╴╴
#Creación de playlists iniciales

import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()
client = MongoClient(os.getenv("MONGO_URI_ADMIN"))
db = client["harmonie_db"]

col_canciones = db["canciones"]
col_playlists = db["playlists"]

# Diccionario {nombre, creador, privacidad, indices} creado en base de mi CSV
catalogo_playlists = [
    {
        "nombre": "Gustos culposos",
        "creador": "nathispunk",
        "privacidad": "privada",
        "indices": [1482, 499, 1810, 1582, 77, 1940, 611, 407, 916, 605, 370, 1085, 668, 1184, 571, 386, 628, 498, 47, 133, 828]
    },
    {
        "nombre": "K-Pop Hall of Fame",
        "creador": "nathispunk",
        "privacidad": "publica",
        "indices": [1607, 1758, 249, 687, 1610, 684, 681, 275, 682, 2079, 4, 1742, 2067, 1613, 543, 685, 679, 157, 25, 149, 1105, 1529, 1997, 1767, 776, 535, 767, 528, 1290, 303, 1526, 1756, 773, 958, 947, 306, 946, 12, 757, 1752]
    },
    {
        "nombre": "English Soundtrack",
        "creador": "nathispunk",
        "privacidad": "publica",
        "indices": [1121, 1125, 1858, 170, 1, 897, 1452, 113, 2081, 14, 123, 580, 418, 396, 8, 1114, 516, 2023, 270, 364, 235, 450, 642, 1913, 496, 497, 925, 362, 1698, 1985, 1349, 723, 1962]
    },
    {
        "nombre": "Mixtape",
        "creador": "nathispunk",
        "privacidad": "publica",
        "indices": [863, 1971, 525, 291, 1921, 480, 1980, 1900, 1887, 1517, 1885, 1492, 860, 1340, 1590, 1876, 1916, 40, 247, 1873, 2004, 245, 196, 1857, 10, 24, 1847, 1641, 1011, 1315, 1845, 1488, 737, 1006, 1478, 1660, 1310, 1723, 1695, 623, 1242, 486, 744]
    },
    {
        "nombre": "Archivo FM",
        "creador": "nathispunk",
        "privacidad": "publica",
        "indices": [523, 1234, 984, 1062, 321, 322, 323, 308, 1704, 309, 1070, 1052, 565, 1068, 2051, 1063, 1049, 1073, 1036, 1060, 1226, 1227, 1066, 319, 1041, 316, 1037]
    },
    {
        "nombre": "En español",
        "creador": "nathispunk",
        "privacidad": "publica",
        "indices": [63, 1304, 1672, 204, 1941, 207, 892, 1259, 1266, 1501, 888, 1301, 298, 202, 1167, 1667, 1190, 180]
    },
    {
        "nombre": "Vibes",
        "creador": "lufermibu",
        "privacidad": "publica",
        "indices": [966, 1464, 1978, 466, 349, 929, 468, 1774, 235, 989, 2082, 1561, 629, 598, 1463, 438, 562, 465, 470, 332, 1461]
    },
    {
        "nombre": "On repeat",
        "creador": "lufermibu",
        "privacidad": "privada",
        "indices": [1370, 1566, 1567, 1568, 1624, 1625, 1377, 1175, 128, 1368, 1281, 289, 1375]
    },
    {
        "nombre": "Luisa's Versión",
        "creador": "lufermibu",
        "privacidad": "publica",
        "indices": [1794, 1791, 1804, 1785, 1788, 1783, 1818, 1807, 1820, 1819, 1837, 1823, 1806, 1822, 1782, 1832, 1829, 1792]
    },
    {
        "nombre": "Liv",
        "creador": "lufermibu",
        "privacidad": "privada",
        "indices": [1347, 1348, 1353, 1358, 1359, 1367, 1368, 1370, 1375, 1377]
    },
    {
        "nombre": "Mandinga",
        "creador": "vladytrash",
        "privacidad": "privada",
        "indices": [1710, 568, 708, 709, 710, 711, 712, 828, 840, 1570, 1596, 2013, 756]
    },
    {
        "nombre": "|m|/",
        "creador": "vladytrash",
        "privacidad": "publica",
        "indices": [236, 474, 475, 1131, 1133, 1134, 1199, 1399, 1470, 1639, 1699, 1721, 1879, 1880, 1881, 1922, 2043]
    }
]

def cargar_playlists():
    # Crear un mapa rápido
    mapa_ids = {
        doc["csv_index"]: doc["_id"]
        for doc in col_canciones.find({}, {"_id": 1, "csv_index": 1})
    }

    playlists_creadas = []
    for pl in catalogo_playlists:
        canciones_ids = [mapa_ids[idx] for idx in pl["indices"] if idx in mapa_ids]
        playlists_creadas.append({
            "nombre": pl["nombre"],
            "creador": pl["creador"],
            "privacidad": pl["privacidad"],
            "canciones_ids": canciones_ids
        })

    col_playlists.delete_many({})
    res = col_playlists.insert_many(playlists_creadas)
    print(f"Playlists listas: {len(res.inserted_ids)} playlists creadas y enlazadas.")

if __name__ == "__main__":
    try:
        cargar_playlists()
    except Exception as e:
        print(f"Error al cargar playlists: {e}")
    finally:
        client.close()