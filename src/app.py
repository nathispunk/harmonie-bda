# ╴╴╴╴╴⊹ꮺ˚ ╴╴╴╴╴⊹˚ ╴╴╴╴˚ೃ ╴╴
#Interfaz de Harmonie
# ╴╴╴╴╴⊹ꮺ˚ ╴╴╴╴╴⊹˚ ╴╴╴╴˚ೃ ╴╴

import os
import streamlit as st
import pandas as pd

# Importaciones
from operaciones_crud import (
    obtener_todos_los_usuarios,
    validar_login,
    registrar_usuario,
    buscar_canciones,
    incrementar_reproduccion,
    agregar_cancion_catalogo,
    obtener_playlists_usuario,
    obtener_detalles_canciones_playlist,
    crear_playlist,
    agregar_cancion_a_playlist,
    quitar_cancion_de_playlist,
    cambiar_privacidad_playlist,
    eliminar_playlist,
)
from agregaciones import (
    obtener_metricas_generales,
    obtener_top_artistas_playlists,
    obtener_top_canciones_reproducidas,
    obtener_distribucion_decadas,
    obtener_distribucion_explicita,
)

# Intentar importar Plotly para gráficas interactivas *Aquí me apoye de Gemini ya que esto es algo de mayor conocimiento de streamlit
try:
    import plotly.express as px
    TIENE_PLOTLY = True
except ImportError:
    TIENE_PLOTLY = False

# =======================================================
# Diseño de páginas
# =======================================================
st.set_page_config(
    page_title="Harmonie | Música y BDA",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded",
)

def formatear_duracion(segundos: int) -> str:
    # Convierte segundos enteros (ej. 200) a formato de minutos (ej. 3:20)
    if not segundos:
        return "0:00"
    minutos = int(segundos) // 60
    segs = int(segundos) % 60
    return f"{minutos}:{segs:02d}"


def mostrar_avatar(ruta_icono: str, ancho: int = 80):
    # Muestra la imagen local del avatar probando rutas relativas o un ícono por defecto
    if ruta_icono:
        posibles_rutas = [
            ruta_icono,
            os.path.join("src", ruta_icono),
            ruta_icono.replace("src/", ""),
        ]
        for ruta in posibles_rutas:
            if os.path.exists(ruta):
                st.image(ruta, width=ancho)
                return

    st.markdown(f"<div style='font-size:{int(ancho*0.65)}px;'>🎧</div>", unsafe_allow_html=True)

    # Hice uso de una IA para ajustar mi formato a como quiero que luzca y tenga mejor presentación ^^

# Inicializar estado de sesión
if "usuario_actual" not in st.session_state:
    st.session_state["usuario_actual"] = None
if "cancion_sonando" not in st.session_state:
    st.session_state["cancion_sonando"] = None

# =======================================================
# Barra lateral de navegación
# =======================================================
with st.sidebar:
    ruta_logo = "src/assets/Harmonie_logo.png"
    if os.path.exists(ruta_logo):
        st.image(ruta_logo, use_container_width=True)
    else:
        st.title("🎵 Harmonie")

    st.caption("Plataforma Social de Música • Bases de Datos Avanzadas")
    st.divider()

    usuario = st.session_state["usuario_actual"]

    if usuario is None:
        st.info("Inicia sesión para gestionar tus playlists y explorar el catálogo.")
        vista = "Inicio"
    else:
        col_av, col_inf = st.columns([1, 2])
        with col_av:
            mostrar_avatar(usuario.get("icono", ""), ancho=55)
        with col_inf:
            st.markdown(f"**{usuario['nombre']}**")
            st.caption(f"@{usuario['usuario']}")

        vista = st.radio(
            "Navegación",
            ["Mi Perfil", "Catálogo", "Amigos", "Harmonie Wrapped"],
            label_visibility="collapsed",
        )

        st.divider()
        if st.button("Cerrar sesión", use_container_width=True):
            st.session_state["usuario_actual"] = None
            st.session_state["cancion_sonando"] = None
            st.rerun()

    # Mini reproductor activo en la barra lateral
    if st.session_state["cancion_sonando"]:
        st.divider()
        track = st.session_state["cancion_sonando"]
        st.success(f"▶ **Sonando ahora:**\n\n{track['titulo']} — *{track['artista']}*")

# =======================================================
# Vista 1: INICIO 
# Login y registro 
# =======================================================
if vista == "Inicio":
    st.header("Bienvenido a Harmonie")
    st.write("Conecta con tus amigos, arma tus playlists y descubre las estadísticas de la comunidad")

    tab_login, tab_registro = st.tabs(["Iniciar Sesión", "Crear Cuenta Nueva"])

    with tab_login:
        usuarios_disponibles = obtener_todos_los_usuarios()
        if not usuarios_disponibles:
            st.warning("No hay usuarios cargados en la base de datos. Ejecuta scripts/perfiles.py primero.")
        else:
            mapa_usuarios = {f"{u['nombre']} (@{u['usuario']})": u["usuario"] for u in usuarios_disponibles}
            seleccion = st.selectbox("Selecciona un perfil:", list(mapa_usuarios.keys()))
            password_input = st.text_input("Contraseña:", type="password", key="login_pass")

            if st.button("Entrar a Harmonie", type="primary"):
                user_slug = mapa_usuarios[seleccion]
                perfil = validar_login(user_slug, password_input)
                if perfil:
                    st.session_state["usuario_actual"] = perfil
                    st.rerun()
                else:
                    st.error("Contraseña incorrecta. Intenta de nuevo.")

                    # Líneas 120 a 136 optimizadas con Gemini. Se recomendó agregar que hacer si no hay usuarios
                    # Ayuda para gestionar seguridad

    with tab_registro:
        with st.form("form_registro"):
            nuevo_user = st.text_input("Nombre de usuario (sin espacios, ej. alex_music):")
            nuevo_nombre = st.text_input("Nombre para mostrar:")
            nueva_pass = st.text_input("Contraseña:", type="password")
            nueva_bio = st.text_area("Biografía corta (opcional):", max_chars=140)
            submit_reg = st.form_submit_button("Registrarme")

            if submit_reg:
                if not nuevo_user.strip() or not nuevo_nombre.strip() or not nueva_pass.strip():
                    st.warning("Completa usuario, nombre y contraseña.")
                else:
                    ok, msg = registrar_usuario(nuevo_user, nuevo_nombre, nueva_pass, nueva_bio)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)

# ========================================================
# Vista 2: PERFIL
# Gestión de playlists
# ========================================================
elif vista == "Mi Perfil":
    col1, col2 = st.columns([1.3, 4.7])
    with col1:
        mostrar_avatar(usuario.get("icono", ""), ancho=140)
    with col2:
        st.header(usuario["nombre"])
        st.caption(f"@{usuario['usuario']} • {usuario.get('bio', '')}")

    st.divider()

    # Formulario desplegable para crear nueva playlist
    with st.expander("➕ Crear nueva playlist"):
        with st.form("form_crear_playlist", clear_on_submit=True):
            c_nom, c_priv = st.columns([3, 1])
            with c_nom:
                nombre_pl = st.text_input("Nombre de la playlist:")
            with c_priv:
                priv_pl = st.selectbox("Privacidad:", ["publica", "privada"])
            if st.form_submit_button("Crear playlist", type="primary"):
                ok, msg = crear_playlist(nombre_pl, usuario["usuario"], priv_pl)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.warning(msg)

    st.subheader("Mis Playlists")
    mis_playlists = obtener_playlists_usuario(usuario["usuario"], solo_publicas=False)

    if not mis_playlists:
        st.info("Aún no tienes playlists. Crea una arriba o añade canciones desde el Catálogo.")
    else:
        for pl in mis_playlists:
            pl_id = str(pl["_id"])
            es_publica = pl["privacidad"] == "publica"
            etiqueta_priv = "🌐 Pública" if es_publica else "🔒 Privada"
            total_tracks = len(pl.get("canciones_ids", []))

            with st.expander(f"**{pl['nombre']}** — {etiqueta_priv} ({total_tracks} canciones)"):
                # Controles de privacidad y eliminación de la playlist
                btn_col1, btn_col2, _ = st.columns([1.5, 1.5, 4])
                with btn_col1:
                    nuevo_estado = "privada" if es_publica else "publica"
                    texto_btn = "Hacer Privada" if es_publica else "Hacer Pública"
                    if st.button(texto_btn, key=f"priv_{pl_id}"):
                        cambiar_privacidad_playlist(pl_id, usuario["usuario"], nuevo_estado)
                        st.rerun()
                with btn_col2:
                    if st.button("🗑️ Eliminar playlist", key=f"del_pl_{pl_id}"):
                        eliminar_playlist(pl_id, usuario["usuario"])
                        st.rerun()

                # Listado de canciones dentro de la playlist
                canciones_pl = obtener_detalles_canciones_playlist(pl.get("canciones_ids", []))
                if not canciones_pl:
                    st.caption("Esta playlist está vacía. Ve al Catálogo para agregar canciones.")
                else:
                    for c in canciones_pl:
                        c_id = str(c["_id"])
                        r1, r2, r3, r4 = st.columns([4, 3, 1, 1])
                        r1.write(f"**{c['titulo']}**")
                        r2.write(f"{c['artista']} ({c.get('anio') or 'S/A'})")
                        r3.write(formatear_duracion(c.get("duracion_seg", 0)))
                        if r4.button("✖", key=f"rm_{pl_id}_{c_id}", help="Quitar de la playlist"):
                            quitar_cancion_de_playlist(pl_id, usuario["usuario"], c_id)
                            st.rerun()

# ========================================================
# Vista 3: CATÁLOGO GLOBAL
# Buscar, añadir a playlist y dar de alta más canciones
# ========================================================
elif vista == "Catálogo":
    st.header("Catálogo de Canciones")

    # Formulario para agregar una canción nueva al catálogo global
    with st.expander("✚ Agregar nueva canción al catálogo"):
        with st.form("form_nueva_cancion", clear_on_submit=True):
            fc1, fc2, fc3 = st.columns(3)
            with fc1:
                t_nuevo = st.text_input("Título *")
                anio_nuevo = st.number_input("Año", min_value=1950, max_value=2026, value=2024)
            with fc2:
                a_nuevo = st.text_input("Artista *")
                dur_nuevo = st.number_input("Duración (segundos)", min_value=30, max_value=1200, value=210)
            with fc3:
                alb_nuevo = st.text_input("Álbum")
                exp_nuevo = st.checkbox("Contenido explícito")

            if st.form_submit_button("Guardar en catálogo", type="primary"):
                if not t_nuevo.strip() or not a_nuevo.strip():
                    st.warning("El título y el artista son obligatorios.")
                else:
                    ok, msg = agregar_cancion_catalogo(
                        t_nuevo, a_nuevo, alb_nuevo, anio_nuevo, dur_nuevo, exp_nuevo
                    )
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

    # Barra de búsqueda y ordenamiento
    col_busq, col_ord, col_lim = st.columns([3, 2, 1])
    with col_busq:
        query_texto = st.text_input("🔍︎ Buscar por canción, artista o álbum:", placeholder="Ej. NSYNC, Taylor, 2000...")
    with col_ord:
        opciones_orden = {
            "Título (A - Z)": "titulo_asc",
            "Título (Z - A)": "titulo_desc",
            "Más escuchadas": "mas_escuchadas",
            "Año (Más recientes)": "anio_reciente",
            "Año (Más antiguas)": "anio_antiguo",
        }
        orden_sel = st.selectbox("Ordenar por:", list(opciones_orden.keys()))
    with col_lim:
        limite_res = st.selectbox("Mostrar:", [25, 50, 100], index=0)

    resultados = buscar_canciones(query_texto, opciones_orden[orden_sel], limite=limite_res)
    playlists_usuario = obtener_playlists_usuario(usuario["usuario"], solo_publicas=False)
    mapa_pl_usuario = {pl["nombre"]: str(pl["_id"]) for pl in playlists_usuario}

    st.caption(f"Mostrando {len(resultados)} canciones")

    for c in resultados:
        c_id = str(c["_id"])
        with st.container(border=True):
            col_info, col_meta, col_play, col_add = st.columns([4, 2, 1.3, 2.7])

            with col_info:
                badge_exp = " 🅴" if c.get("es_explicita") else ""
                st.markdown(f"**{c['titulo']}**{badge_exp}")
                st.caption(f"{c['artista']} • *{c.get('album', 'S/A')}*")

            with col_meta:
                st.write(f"📅 {c.get('anio') or 'S/A'} | ⏱ {formatear_duracion(c.get('duracion_seg', 0))}")
                st.caption(f"🎧 {c.get('reproducciones', 0)} reproducciones")

            with col_play:
                if st.button("▶ Play", key=f"play_{c_id}", use_container_width=True):
                    incrementar_reproduccion(c_id)
                    st.session_state["cancion_sonando"] = c
                    st.rerun()

            with col_add:
                if not mapa_pl_usuario:
                    st.caption("Crea una playlist primero")
                else:
                    sub1, sub2 = st.columns([3, 1])
                    with sub1:
                        pl_destino = st.selectbox(
                            "Playlist",
                            list(mapa_pl_usuario.keys()),
                            key=f"sel_pl_{c_id}",
                            label_visibility="collapsed",
                        )
                    with sub2:
                        if st.button("➕", key=f"add_{c_id}", help="Añadir a playlist"):
                            agregada = agregar_cancion_a_playlist(
                                mapa_pl_usuario[pl_destino], usuario["usuario"], c_id
                            )
                            if agregada:
                                st.toast(f"Añadida a '{pl_destino}'")
                            else:
                                st.toast("Esa canción ya estaba en esa playlist")

# =========================================================
# Vista 4: AMIGOS
# Perfiles de amigos
# =========================================================
elif vista == "Amigos":
    st.header("Comunidad Harmonie")
    st.write("Explora los perfiles de tus amigos y escucha sus playlists públicas.")

    todos = obtener_todos_los_usuarios()
    amigos = [u for u in todos if u["usuario"] != usuario["usuario"]]

    if not amigos:
        st.info("Aún no hay otros usuarios registrados.")
    else:
        for amigo in amigos:
            with st.container(border=True):
                a_col1, a_col2 = st.columns([1.2, 5.8])
                with a_col1:
                    mostrar_avatar(amigo.get("icono", ""), ancho=110)
                with a_col2:
                    st.subheader(amigo["nombre"])
                    st.caption(f"@{amigo['usuario']} • {amigo.get('bio', '')}")

                playlists_publicas = obtener_playlists_usuario(amigo["usuario"], solo_publicas=True)
                if not playlists_publicas:
                    st.caption("Este usuario no tiene playlists públicas por ahora.")
                else:
                    for pl in playlists_publicas:
                        canciones_pl = obtener_detalles_canciones_playlist(pl.get("canciones_ids", []))
                        with st.expander(f"🌐 **{pl['nombre']}** ({len(canciones_pl)} canciones)"):
                            for c in canciones_pl:
                                st.write(
                                    f"• **{c['titulo']}** — {c['artista']} "
                                    f"({formatear_duracion(c.get('duracion_seg', 0))})"
                                )

# =========================================================
# Vista 5: HARMONIE STATS
# Gráficas y funciones de agregación
# =========================================================
elif vista == "Harmonie Wrapped":
    st.header("Harmonie Wrapped")
    st.write("Descubre artistas y explora canciones.")

    metricas = obtener_metricas_generales()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Canciones en Catálogo", f"{metricas['total_canciones']:,}")
    m2.metric("Playlists Creadas", metricas["total_playlists"])
    m3.metric("Canciones Guardadas", metricas["total_canciones_en_playlists"])
    m4.metric("Minutos en Playlists", f"{metricas['total_minutos_playlists']:,.1f} min")

    st.divider()

    g1, g2 = st.columns(2)

    with g1:
        st.subheader("Top 5 Artistas en Playlists")
        top_artistas = obtener_top_artistas_playlists(5)
        if top_artistas:
            df_art = pd.DataFrame(top_artistas)
            if TIENE_PLOTLY:
                fig_art = px.bar(
                    df_art,
                    x="apariciones",
                    y="artista",
                    orientation="h",
                    labels={"apariciones": "Apariciones en playlists", "artista": "Artista"},
                    color="apariciones",
                    color_continuous_scale="Viridis",
                )
                fig_art.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False)
                st.plotly_chart(fig_art, use_container_width=True)
            else:
                st.bar_chart(df_art.set_index("artista")["apariciones"])

    with g2:
        st.subheader("Top 5 Canciones Más Escuchadas")
        top_canciones = obtener_top_canciones_reproducidas(5)
        if top_canciones:
            df_can = pd.DataFrame(top_canciones)
            df_can["etiqueta"] = df_can["titulo"] + " (" + df_can["artista"] + ")"
            if TIENE_PLOTLY:
                fig_can = px.bar(
                    df_can,
                    x="reproducciones",
                    y="etiqueta",
                    orientation="h",
                    labels={"reproducciones": "Reproducciones", "etiqueta": "Canción"},
                    color="reproducciones",
                    color_continuous_scale="Magenta",
                )
                fig_can.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False)
                st.plotly_chart(fig_can, use_container_width=True)
            else:
                st.bar_chart(df_can.set_index("etiqueta")["reproducciones"])

    st.divider()
    g3, g4 = st.columns(2)

    with g3:
        st.subheader("Catálogo por Década")
        decadas = obtener_distribucion_decadas()
        if decadas:
            df_dec = pd.DataFrame(decadas)
            if TIENE_PLOTLY:
                fig_dec = px.bar(
                    df_dec,
                    x="decada",
                    y="cantidad",
                    labels={"decada": "Década", "cantidad": "Canciones"},
                    color_discrete_sequence=["#1DB954"],
                )
                st.plotly_chart(fig_dec, use_container_width=True)
            else:
                st.bar_chart(df_dec.set_index("decada")["cantidad"])

    with g4:
        st.subheader("Contenido Explícito vs. Limpio")
        explicita = obtener_distribucion_explicita()
        if explicita:
            df_exp = pd.DataFrame(explicita)
            if TIENE_PLOTLY:
                fig_exp = px.pie(
                    df_exp,
                    names="tipo",
                    values="cantidad",
                    hole=0.45,
                    color_discrete_sequence=["#1DB954", "#FF4B4B"],
                )
                st.plotly_chart(fig_exp, use_container_width=True)
            else:
                st.dataframe(df_exp, use_container_width=True, hide_index=True)