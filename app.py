"""ParkUGB Monitor 2.0 · punto de entrada. Ejecutar con: streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="ParkUGB Monitor 2.0", page_icon="🅿️", layout="wide", initial_sidebar_state="expanded")

from datos import db
from datos.config import ESCENARIOS, FRASE_PRUEBA, PERMISOS, ROLES
from interfaz import paginas
from interfaz.componentes import html_hero, html_logo
from interfaz.estilos import CSS
from logica import auth
from logica.estado import crear_estado

TITULOS = {"panel": "📊 Panel", "vigilantes": "🛡️ Vigilantes", "reservas": "🎫 Reservas", "mantenimiento": "🚧 Mantenimiento",
           "historial": "📈 Historial", "usuarios": "👥 Usuarios", "bot": "🤖 Gerardo Bot"}


@st.cache_resource
def estado_global():
    """Estado compartido por todos los usuarios conectados (y base de datos lista)."""
    db.crear_tablas()
    auth.sembrar_usuarios()
    return crear_estado(db.obtener_reservas_activas(), db.obtener_mantenimientos_activos())


def cerrar_sesion():
    for k in ("cuenta", "pagina", "chat", "prev_lleno", "ultima_voz", "res_sel", "voz"):
        st.session_state.pop(k, None)
    st.rerun()


def pantalla_login():
    st.markdown(html_hero(), unsafe_allow_html=True)
    _, centro, _ = st.columns([1, 2, 1])
    with centro:
        st.markdown("##### Seleccione su tipo de acceso")
        pestanas = st.tabs([f"{ROLES[r]}" for r in ROLES])
        for rol, pestana in zip(ROLES, pestanas):
            with pestana, st.form(f"login_{rol}"):
                usuario = st.text_input("Usuario", key=f"u_{rol}")
                clave = st.text_input("Contraseña", type="password", key=f"p_{rol}")
                if st.form_submit_button(f"Ingresar como {ROLES[rol].lower()}", type="primary", use_container_width=True):
                    cuenta, error = auth.autenticar(usuario, clave, rol)
                    if error:
                        st.error(error)
                    else:
                        st.session_state["cuenta"] = cuenta
                        paginas.hablar(f"Bienvenido {cuenta['nombre']}")
                        st.rerun()
        st.caption("Cuentas de demostración: estudiante, docente, vigilante, monitor, admin (contraseñas en el README).")


def main():
    st.markdown(CSS, unsafe_allow_html=True)
    estado = estado_global()
    cuenta = st.session_state.get("cuenta")
    if not cuenta:
        pantalla_login()
        return

    rol = cuenta["rol"]
    claves = PERMISOS[rol]
    if st.session_state.get("pagina") not in claves:
        st.session_state["pagina"] = claves[0]
    actual = st.session_state["pagina"]

    with st.sidebar:
        st.markdown(f'<div class="side-brand">{html_logo(44)}<div><b>ParkUGB Monitor</b><span>Universidad Gerardo Barrios</span></div></div>'
                    f'<div class="side-user">👤 {cuenta["nombre"]}<br><small>{ROLES[rol]}</small></div>', unsafe_allow_html=True)
        for clave in claves:
            if st.button(TITULOS[clave], key=f"nav_{clave}", use_container_width=True,
                         type="primary" if clave == actual else "secondary"):
                st.session_state["pagina"] = clave
                st.rerun()
        st.divider()
        voz_activa = st.toggle("Alerta de voz", value=True)
        if st.button("🔊 Probar voz", use_container_width=True):
            paginas.hablar(FRASE_PRUEBA)
        if rol in ("administrador", "monitor", "vigilante"):
            estado.simulando = st.toggle("Simulación de sensores", value=estado.simulando)
            estado.escenario = st.selectbox("Escenario", list(ESCENARIOS), index=list(ESCENARIOS).index(estado.escenario))
        if rol == "administrador" and st.button("Reiniciar espacios", use_container_width=True):
            estado.reiniciar(db.obtener_reservas_activas(), db.obtener_mantenimientos_activos())
        st.caption("Presione «Probar voz» al iniciar: el navegador exige una interacción antes de permitir el audio.")
        paginas.mostrar_bot(pequeno=True)
        st.divider()
        if st.button("🚪 Cerrar sesión", key="salir_lateral", use_container_width=True):
            cerrar_sesion()

    # Barra superior de respaldo: funciona aunque el menú lateral esté cerrado, para no quedar atrapado
    c1, c2, c3, c4 = st.columns([1.3, 1.7, 1.5, 4])
    with c1.popover("☰ Menú"):
        for clave in claves:
            if st.button(TITULOS[clave], key=f"nav2_{clave}", use_container_width=True):
                st.session_state["pagina"] = clave
                st.rerun()
    if actual != "panel" and c2.button("⬅ Volver al panel", key="volver"):
        st.session_state["pagina"] = "panel"
        st.rerun()
    if c3.button("🚪 Cerrar sesión", key="salir_arriba"):
        cerrar_sesion()
    if actual != "panel":
        c4.markdown(f"### {TITULOS[actual]}")

    paginas_ = {
        "panel": lambda: st.fragment(run_every="2s" if estado.simulando else None)(paginas.pagina_panel)(estado, cuenta, voz_activa),
        "vigilantes": lambda: paginas.pagina_vigilantes(estado, cuenta),
        "reservas": lambda: paginas.pagina_reservas(estado, cuenta),
        "mantenimiento": lambda: paginas.pagina_mantenimiento(estado, cuenta),
        "historial": lambda: paginas.pagina_historial(estado, cuenta),
        "usuarios": lambda: paginas.pagina_usuarios(estado, cuenta),
        "bot": lambda: paginas.pagina_bot(estado, cuenta, voz_activa),
    }
    paginas_[actual]()      # solo se dibuja la página elegida


main()
