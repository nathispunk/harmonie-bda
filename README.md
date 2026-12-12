# Harmonie: 

**Harmonie** es una aplicación web desarrollada como proyecto final para la asignatura de Bases de Datos Avanzadas. Permite a los usuarios gestionar su biblioteca musical, crear y compartir playlists con una comunidad, explorar un catálogo de más de 2,000 canciones y visualizar estadísticas mediante pipelines de agregación en MongoDB Atlas.

---

## Stack Tecnológico

* Base de Datos NoSQL: MongoDB Atlas (Clúster en la nube, base de datos `harmonie_db`).
* Backend y Drivers: Python 3, `PyMongo`, `Pandas`, `python-dotenv`.
* Frontend / Interfaz Web: `Streamlit`.
* Visualización de Datos: `Plotly Express`.

---

##  Estructura del Proyecto

```text
ProyectoFinal-BDA/
├── data/
│   └── Catalogo_canciones.csv      # Dataset base con 2,082 canciones e índices
├── scripts/
│   ├── perfiles.py                 # Carga inicial de usuarios precargados
│   ├── 03_cargar_canciones.py      # Limpieza, normalización e ingesta del catálogo
│   └── 04_cargar_playlists.py      # Creación y enlace de 12 playlists iniciales
├── src/
│   ├── assets/
│   │   ├── logo.png                # Logotipo de la plataforma
│   │   └── avatars/                # Avatares locales de perfiles (avatar1 - avatar4)
│   ├── db_connection.py            # Conexión cacheada y segura con MongoDB Atlas
│   ├── operaciones_crud.py         # Funciones CRUD (Usuarios, Catálogo y Playlists)
│   ├── agregaciones.py             # Pipelines de agregación para Harmonie Wrapped
│   └── app.py                      # Aplicación principal y vistas en Streamlit
├── .env                            # Variables de entorno (ignorado en Git)
├── .gitignore                      # Exclusión de credenciales y archivos temporales
├── requirements.txt                # Dependencias del proyecto
└── README.md                       # Documentación general del repositorio
```

---

##  Arquitectura de Datos y Seguridad

### Colecciones en `harmonie_db`
1. `usuarios`: Almacena credenciales, nombre visible, biografía y ruta del avatar local (`usuario` como índice único).
2. `canciones`: Contiene los 2,082 registros normalizados desde `Catalogo_canciones.csv` (duración convertida a segundos enteros `duracion_seg`, año de lanzamiento, indicador de contenido explícito, `csv_index`, `isrc` y contador de `reproducciones`).
3. `playlists`: Documentos con nombre, creador, nivel de privacidad (`publica` o `privada`) y un arreglo de referencias (`canciones_ids`) apuntando a los `ObjectId` reales de la colección `canciones`.

### Separación de perfiles
* `admin_harmonie`: Usuario administrativo utilizado exclusivamente por los scripts de `scripts/` para poblar colecciones y crear índices únicos.
* `app_harmonie`: Usuario técnico con permisos restringidos (`readWrite`) utilizado por la interfaz web en Streamlit mediante `MONGO_URI_APP`.

---

##  Funcionalidades Principales

* Autenticación y Registro: Inicio de sesión con perfiles precargados (`nathispunk`, `lufermibu`, `vladytrash`) y registro de cuentas nuevas con validación de duplicados (`DuplicateKeyError`).
* Gestión de Playlists (CRUD): Creación de playlists, control de visibilidad (pública/privada), adición sin duplicados (`$addToSet`), eliminación de pistas (`$pull`) y borrado de listas verificando la propiedad del usuario.
* Catálogo Interactivo: Búsqueda insensible a mayúsculas mediante expresiones regulares (`$regex`), ordenamiento multicriterio, registro de reproducciones en tiempo real (`$inc`) y alta de nuevas canciones.
* Comunidad (Amigos):Exploración de otros perfiles y consulta de sus playlists públicas en modo lectura.
* Harmonie Wrapped: Panel analítico construido con etapas `$unwind`, `$lookup`, `$group`, `$sort` y `$project` para calcular métricas generales, Top 5 artistas, Top 5 canciones más escuchadas, distribución por décadas y proporción de contenido explícito.

---

##  Instalación y Ejecución Local

1. Clonar el repositorio:
   ```bash
   git clone https://github.com/TU_USUARIO/ProyectoFinal-BDA.git
   cd ProyectoFinal-BDA
   ```

2. Crear y activar el entorno virtual (Conda o venv):
   ```bash
   conda create -n bda_spotify python=3.11 -y
   conda activate bda_spotify
   pip install -r requirements.txt
   ```

3. Configurar las variables de entorno:
   Crea un archivo `.env` en la raíz del proyecto con las cadenas de conexión de MongoDB Atlas:
   ```env
   MONGO_URI_ADMIN=mongodb+srv://<usuario_admin>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority
   MONGO_URI_APP=mongodb+srv://<usuario_app>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority
   ```

4. Poblar la base de datos (opcional si ya está cargada en Atlas):
   ```bash
   python scripts/perfiles.py
   python scripts/canciones.py
   python scripts/playlists.py
   ```

5. Ejecutar la aplicación web:
   ```bash
   streamlit run src/app.py
   ```

---

##  Trabajo Futuro (Mejoras Planificadas)

* Integración de previsualizaciones de audio real (30 segundos) en el reproductor lateral.
* Cifrado de contraseñas mediante algoritmos de *hashing* seguro (`bcrypt`).