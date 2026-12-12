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
        "indices": [1482, 499, 1810, 1582, 77, 1940, 611, 407, 916, 605, 370, 1084, 667, 1183, 570, 386, 628, 498, 47, 133, 828]
    },
    {
        "nombre": "K-Pop Hall of Fame",
        "creador": "nathispunk",
        "privacidad": "publica",
        "indices": [1607, 1758, 249, 687, 1610, 684, 681, 275, 682, 2079, 4, 1742, 2067, 1613, 543, 685, 679, 157, 25, 149, 1105, 1529, 1997, 1767, 776, 535, 767, 528, 1290, 303, 1526, 1755, 773, 958, 947, 306, 946, 12, 757, 1752]
    },
    {
        "nombre": "English Soundtrack",
        "creador": "nathispunk",
        "privacidad": "publica",
        "indices": [1121, 1125, 1858, 170, 1, 897, 1452, 113, 2081, 14, 123, 580, 418, 396, 8, 1114, 516, 2023, 270, 364, 235, 450, 642, 1913, 496, 497, 925, 362, 1697, 1984, 1348, 722, 1961]
    },
    {
        "nombre": "Mixtape",
        "creador": "nathispunk",
        "privacidad": "publica",
        "indices": [863, 1970, 524, 290, 1920, 479, 1979, 1900, 1886, 1517, 1884, 1491, 859, 1339, 1589, 1875, 1916, 40, 247, 1872, 2003, 244, 195, 1856, 1023, 1846, 1640, 1010, 1314, 1845, 1487, 736, 1005, 1478, 1660, 1310, 1723, 1695, 623, 1242, 486, 743]
    },
    {
        "nombre": "Archivo FM",
        "creador": "nathispunk",
        "privacidad": "publica",
        "indices": [522, 1233, 984, 1062, 320, 321, 322, 307, 308, 1703, 310, 1069, 1051, 1035, 564, 1069, 2050, 1064, 1065, 1067, 1048, 1072, 1036, 1059, 1226, 1227, 318, 1040, 315, 1036]
    },
    {
        "nombre": "En español",
        "creador": "nathispunk",
        "privacidad": "publica",
        "indices": [65, 1303, 1672, 203, 1940, 206, 891, 1258, 1649, 1500, 888, 1301, 298, 202, 1167, 1667, 1190, 180]
    },
    {
        "nombre": "Vibes",
        "creador": "lufermibu",
        "privacidad": "publica",
        "indices": [966, 1464, 1977, 466, 348, 928, 468, 1773, 234, 989, 2081, 1560, 628, 597, 1463, 437, 561, 465, 469, 331, 1460]
    },
    {
        "nombre": "On repeat",
        "creador": "lufermibu",
        "privacidad": "privada",
        "indices": [1369, 1566, 1567, 1567, 1623, 1624, 1376, 1174, 127, 1367, 1280, 288, 1374]
    },
    {
        "nombre": "Luisa's Versión",
        "creador": "lufermibu",
        "privacidad": "publica",
        "indices": [1794, 1791, 1804, 1785, 1788, 1783, 1818, 1807, 1820, 1819, 1836, 1823, 1806, 1822, 1782, 1832, 1829, 1792]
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