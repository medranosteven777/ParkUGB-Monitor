"""Páginas de la aplicación. Cada función dibuja una pestaña; la lógica vive en el paquete logica/."""
import time
from datetime import datetime

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from datos import db
from datos.config import (INTERVALO_HISTORIAL, MOTIVOS_MANTENIMIENTO, REPETIR_CADA, ROLES, ROLES_MANTENIMIENTO,
                          ROLES_REGISTRAN, ZONA_ESPERA, ZONAS)
from interfaz.componentes import (html_banner, html_bot_animado, html_kpis, html_leyenda, html_topbar, html_zona)
from interfaz.voz import frase_a_decir, html_voz
from logica import auth, mantenimiento, reservas, vigilante
from logica.asistente import responder
from logica.estadisticas import a_dataframe, hora_pico, ocupacion_por_hora
from logica.ocupacion import resumen_general, resumen_zona

ESTADOS_RESERVA = ("Reservada", "En curso", "Finalizada", "Cancelada")


# ---------- voz y mascota ----------
def hablar(texto):
    st.session_state["voz"] = {"id": time.time_ns(), "texto": texto}


def mostrar_voz():
    voz = st.session_state.setdefault("voz", {"id": 0, "texto": ""})
    components.html(html_voz(voz["id"], voz["texto"]), height=0)


def mostrar_bot(pequeno=False):
    components.html(html_bot_animado(pequeno), height=95 if pequeno else 170)


# ---------- panel en vivo ----------
def pagina_panel(estado, cuenta, voz_activa):
    """Se ejecuta como fragmento cada 2 s: avanza el estado compartido, guarda eventos y habla."""
    ahora = time.time()
    estado.avanzar(ahora)
    for tipo, detalle in estado.eventos_nuevos():
        db.registrar_evento(tipo, detalle)
    with estado.lock:
        g = resumen_general(estado.espacios)
        if estado.toca_historial(INTERVALO_HISTORIAL, ahora):
            db.guardar_historial(g["ocupados"], g["total"])
        html_zonas = {z: html_zona(estado.espacios, z) for z in ZONAS}
        cabecera = html_kpis(estado.espacios) + html_banner(estado.espacios)
    st.markdown(html_topbar(datetime.now().strftime("%H:%M:%S"), cuenta["nombre"], cuenta["rol"]), unsafe_allow_html=True)
    st.markdown(cabecera, unsafe_allow_html=True)
    normales = [z for z in ZONAS if z != ZONA_ESPERA]
    for i in range(0, len(normales), 2):
        for col, z in zip(st.columns(2), normales[i:i + 2]):
            col.markdown(html_zonas[z], unsafe_allow_html=True)
    st.markdown(html_zonas[ZONA_ESPERA], unsafe_allow_html=True)
    st.markdown(html_leyenda(), unsafe_allow_html=True)
    eventos = db.obtener_eventos(5)
    if eventos:
        st.markdown('<div class="alertas"><b>Últimas alertas</b><br>' + "<br>".join(
            f"{e['hora'][11:]} · {e['tipo']} · {e['detalle']}" for e in eventos) + "</div>", unsafe_allow_html=True)
    previo = st.session_state.get("prev_lleno", (False, False))
    frase = frase_a_decir(g["lleno"], g["moto_lleno"], previo, ahora, st.session_state.get("ultima_voz", 0), REPETIR_CADA)
    if voz_activa and frase:
        hablar(frase)
        st.session_state["ultima_voz"] = ahora
    st.session_state["prev_lleno"] = (g["lleno"], g["moto_lleno"])
    mostrar_voz()


# ---------- vigilantes ----------
def pagina_vigilantes(estado, cuenta):
    st.subheader("Registro de entradas y salidas")
    st.caption("Use esta pestaña cuando el sensor no detecte un vehículo o para registrar manualmente un movimiento.")
    c1, c2 = st.columns(2)
    zona = c1.selectbox("Zona", list(ZONAS), format_func=lambda z: f"{z} · {ZONAS[z]['nombre']}", key="vig_zona")
    cats = ["general"] + [t for t in ("discapacidad", "embarazada") if ZONAS[zona]["cupos"].get(t)]
    etiquetas = {"general": "General", "discapacidad": "♿ Discapacidad", "embarazada": "🤰 Embarazada"}
    categoria = c2.selectbox("Categoría", cats, format_func=etiquetas.get, key="vig_cat")
    b1, b2 = st.columns(2)
    for boton, accion, texto in ((b1, vigilante.registrar_entrada, "entrada"), (b2, vigilante.registrar_salida, "salida")):
        if boton.button(f"{'🟢' if texto == 'entrada' else '🔴'} Registrar {texto}", use_container_width=True, key=f"vig_{texto}"):
            with estado.lock:
                try:
                    esp = accion(estado.espacios, zona, categoria)
                except ValueError as err:
                    st.error(str(err))
                    esp = False
            if esp:
                db.registrar_evento("MANUAL", f"{cuenta['nombre']} registró {texto} en {esp} ({etiquetas[categoria]}).")
                st.success(f"{texto.capitalize()} registrada en el espacio {esp}.")
            elif esp is None:
                st.warning("No hay espacios libres en esa categoría." if texto == "entrada" else "No hay vehículos registrados en esa categoría.")
    with estado.lock:
        r = resumen_zona(estado.espacios, zona)
    st.info(f"Zona {zona}: {r['libres']} libres de {r['total']} ({r['pct']}% ocupada).")


# ---------- reservas de visitas ----------
def pagina_reservas(estado, cuenta):
    puede = cuenta["rol"] in ROLES_REGISTRAN
    st.subheader("Reservas de espacios para visitas")
    st.caption("Las reservas son exclusivas para visitas. El vigilante toca en el mapa el espacio que quiere reservar; "
               "los espacios de discapacidad y embarazadas no se pueden reservar.")
    if puede:
        c1, c2 = st.columns(2)
        veh = c1.selectbox("Tipo de vehículo", reservas.VEHICULOS, key="res_veh")
        zona = c2.selectbox("Zona", reservas.zonas_para(veh), format_func=lambda z: f"{z} · {ZONAS[z]['nombre']}", key="res_zona")
        with estado.lock:
            libres = [e["id"] for e in reservas.espacios_reservables(estado.espacios, zona)]
        sel = st.session_state.get("res_sel")
        if sel not in libres:
            sel = st.session_state["res_sel"] = None
        if libres:
            st.markdown(f"**Toque el espacio que desea reservar** · {len(libres)} libres en la zona {zona}")
            por_fila = 10
            for i in range(0, len(libres), por_fila):
                for col, eid in zip(st.columns(por_fila), libres[i:i + por_fila]):
                    if col.button(("✔ " if eid == sel else "") + eid[1:], key=f"sel_{eid}", use_container_width=True,
                                  type="primary" if eid == sel else "secondary"):
                        st.session_state["res_sel"] = eid
                        st.rerun()
        else:
            st.warning("No hay espacios libres para reservar en esta zona. Elija otra zona.")
        if sel:
            st.success(f"Espacio seleccionado: **{sel}** (zona {zona})")
        with st.form("form_reserva", clear_on_submit=True):
            a, b = st.columns(2)
            visitante = a.text_input("Nombre de la visita")
            documento = b.text_input("Documento (DUI / pasaporte)")
            tel = a.text_input("Teléfono (opcional)")
            placa = b.text_input("Placa del vehículo")
            visita_a = a.text_input("Visita a (persona o área)")
            horas = b.number_input("Duración (horas)", 1, 8, 2)
            motivo = st.text_area("Motivo de la visita", height=70)
            enviar = st.form_submit_button("Guardar reserva", type="primary", use_container_width=True)
        if enviar:
            datos = {"visitante": visitante, "documento": documento, "telefono": tel, "vehiculo": veh,
                     "placa": placa.strip().upper(), "visita_a": visita_a, "motivo": motivo, "zona": zona,
                     "espacio": sel, "horas": int(horas), "vigilante": cuenta["nombre"]}
            errores = reservas.validar(datos)
            if errores:
                for e in errores:
                    st.error(e)
            else:
                with estado.lock:
                    if sel not in [e["id"] for e in reservas.espacios_reservables(estado.espacios, zona)]:
                        st.error(f"El espacio {sel} ya no está disponible.")
                    else:
                        rid = db.crear_reserva(datos)
                        if rid:
                            reservas.marcar_reservado(estado.espacios, sel, rid)
                            db.registrar_evento("RESERVA", f"Reserva #{rid}: {datos['visitante']} en {sel}.")
                            st.session_state["res_sel"] = None
                            st.success(f"Reserva #{rid} guardada. Espacio {sel} reservado para {datos['visitante']}.")
                        else:
                            st.error("No se pudo guardar la reserva en la base de datos.")
        st.divider()
        _gestionar_reservas(estado)
    registro = db.obtener_reservas()
    st.markdown("#### Registro de reservas")
    if not registro:
        st.info("Aún no hay reservas registradas.")
        return
    df = pd.DataFrame(registro)
    filtro = st.multiselect("Filtrar por estado", ESTADOS_RESERVA, default=list(ESTADOS_RESERVA), key="res_filtro")
    df = df[df["estado"].isin(filtro)]
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("Descargar CSV", df.to_csv(index=False).encode("utf-8"), "reservas.csv", "text/csv")


def _gestionar_reservas(estado):
    activas = db.obtener_reservas_activas()
    st.markdown("#### Gestionar reservas activas")
    if not activas:
        st.caption("No hay reservas activas.")
        return
    opciones = {r["id"]: f"#{r['id']} · {r['visitante']} · {r['espacio']} · {r['estado']}" for r in activas}
    rid = st.selectbox("Reserva", list(opciones), format_func=opciones.get, key="res_gest")
    actual = next(r for r in activas if r["id"] == rid)
    c1, c2, c3 = st.columns(3)
    with estado.lock:
        if actual["estado"] == "Reservada" and c1.button("🚗 Registrar llegada", use_container_width=True):
            reservas.marcar_llegada(estado.espacios, actual["espacio"])
            db.actualizar_estado_reserva(rid, "En curso")
            db.registrar_evento("RESERVA", f"Llegó la visita de la reserva #{rid}.")
            st.rerun()
        if c2.button("✅ Finalizar", use_container_width=True):
            reservas.liberar(estado.espacios, actual["espacio"])
            db.actualizar_estado_reserva(rid, "Finalizada")
            db.registrar_evento("RESERVA", f"Reserva #{rid} finalizada.")
            st.rerun()
        if c3.button("✖ Cancelar", use_container_width=True):
            reservas.liberar(estado.espacios, actual["espacio"])
            db.actualizar_estado_reserva(rid, "Cancelada")
            db.registrar_evento("RESERVA", f"Reserva #{rid} cancelada.")
            st.rerun()


# ---------- mantenimiento / construcción ----------
def pagina_mantenimiento(estado, cuenta):
    st.subheader("Mantenimiento y construcción")
    st.caption("Los espacios marcados se bloquean, salen en amarillo con la leyenda «en mantenimiento» y dejan de contarse "
               "como disponibles en el panel.")
    puede = cuenta["rol"] in ROLES_MANTENIMIENTO
    if puede:
        c1, c2 = st.columns([2, 1])
        zona = c1.selectbox("Zona", list(ZONAS), format_func=lambda z: f"{z} · {ZONAS[z]['nombre']}", key="man_zona")
        motivo = c2.selectbox("Motivo", MOTIVOS_MANTENIMIENTO, key="man_motivo")
        with estado.lock:
            total = mantenimiento.total_zona(estado.espacios, zona)
        d, h = st.columns(2)
        desde = d.number_input("Desde el espacio N.º", 1, total, 1, key=f"man_desde_{zona}")
        hasta = h.number_input("Hasta el espacio N.º", 1, total, min(4, total), key=f"man_hasta_{zona}")
        st.caption(f"La zona {zona} tiene {total} espacios (números 1 al {total}). Ejemplo: del 1 al 4 deja cuatro espacios fuera de servicio.")
        if st.button("🚧 Poner en mantenimiento", type="primary", use_container_width=True):
            with estado.lock:
                try:
                    ids = mantenimiento.poner(estado.espacios, zona, int(desde), int(hasta), motivo)
                    mid = db.crear_mantenimiento(zona, int(desde), int(hasta), motivo, cuenta["nombre"])
                    if mid:
                        db.registrar_evento("MANTENIMIENTO", f"Zona {zona}: {mantenimiento.texto_rango(int(desde), int(hasta))} en {motivo.lower()}.")
                        st.success(f"{len(ids)} espacios de la zona {zona} quedaron en {motivo.lower()}.")
                    else:
                        mantenimiento.quitar(estado.espacios, zona, int(desde), int(hasta))
                        st.error("No se pudo guardar en la base de datos.")
                except ValueError as err:
                    st.error(str(err))
        activos = db.obtener_mantenimientos_activos()
        st.markdown("#### Terminar un mantenimiento")
        if activos:
            op = {m["id"]: f"#{m['id']} · Zona {m['zona']} · {mantenimiento.texto_rango(m['desde'], m['hasta'])} · {m['motivo']}" for m in activos}
            mid = st.selectbox("Mantenimiento activo", list(op), format_func=op.get, key="man_sel")
            if st.button("✅ Finalizar y habilitar los espacios", use_container_width=True):
                m = next(x for x in activos if x["id"] == mid)
                with estado.lock:
                    n = mantenimiento.quitar(estado.espacios, m["zona"], m["desde"], m["hasta"])
                db.finalizar_mantenimiento(mid)
                db.registrar_evento("MANTENIMIENTO", f"Zona {m['zona']}: {n} espacios habilitados de nuevo.")
                st.rerun()
        else:
            st.caption("No hay mantenimientos activos.")
    else:
        with estado.lock:
            al = mantenimiento.alertas(estado.espacios)
        for a in al:
            st.warning("🚧 " + a)
        if not al:
            st.info("No hay espacios en mantenimiento.")
    historial = db.obtener_mantenimientos()
    if historial:
        st.markdown("#### Registro de mantenimientos")
        st.dataframe(pd.DataFrame(historial), use_container_width=True, hide_index=True)


# ---------- historial ----------
def pagina_historial(estado, cuenta):
    st.subheader("Historial de ocupación")
    df = a_dataframe(db.obtener_historial(500))
    if df.empty:
        st.info("Todavía no hay registros. Se guardan automáticamente mientras la simulación está activa.")
    else:
        pico = hora_pico(df)
        c1, c2, c3 = st.columns(3)
        c1.metric("Registros", len(df))
        c2.metric("Ocupación media", f"{df['pct'].mean():.1f}%")
        c3.metric("Hora pico", f"{pico[0]:02d}:00 ({pico[1]:.0f}%)")
        st.line_chart(df.set_index("hora")["pct"])
        st.bar_chart(ocupacion_por_hora(df))
        st.download_button("Descargar CSV", df.to_csv(index=False).encode("utf-8"), "historial.csv", "text/csv")
    ev = db.obtener_eventos(30)
    if ev:
        st.markdown("#### Eventos recientes")
        st.dataframe(pd.DataFrame(ev), use_container_width=True, hide_index=True)
    if cuenta["rol"] == "administrador" and st.button("Borrar historial y eventos"):
        db.limpiar_historial()
        st.rerun()


# ---------- usuarios ----------
def pagina_usuarios(estado, cuenta):
    st.subheader("Administración de usuarios")
    usuarios = db.listar_usuarios()
    st.dataframe(pd.DataFrame(usuarios), use_container_width=True, hide_index=True)
    with st.form("nuevo_usuario", clear_on_submit=True):
        st.markdown("**Crear cuenta**")
        a, b = st.columns(2)
        usuario = a.text_input("Usuario")
        nombre = b.text_input("Nombre completo")
        rol = a.selectbox("Rol", list(ROLES), format_func=ROLES.get)
        password = b.text_input("Contraseña", type="password")
        if st.form_submit_button("Crear", type="primary"):
            try:
                auth.crear_usuario(usuario, nombre, rol, password)
                st.success("Cuenta creada.")
            except ValueError as err:
                st.error(str(err))
    st.markdown("**Activar / desactivar o cambiar contraseña**")
    otros = [u["usuario"] for u in usuarios if u["usuario"] != cuenta["usuario"]]
    if otros:
        sel = st.selectbox("Usuario", otros, key="usr_sel")
        c1, c2 = st.columns(2)
        actual = next(u for u in usuarios if u["usuario"] == sel)
        if c1.button("Desactivar" if actual["activo"] else "Activar", use_container_width=True):
            db.actualizar_activo(sel, not actual["activo"])
            st.rerun()
        nueva = c2.text_input("Nueva contraseña", type="password", key="usr_pw")
        if c2.button("Cambiar contraseña", use_container_width=True):
            try:
                auth.cambiar_password(sel, nueva)
                st.success("Contraseña actualizada.")
            except ValueError as err:
                st.error(str(err))


# ---------- asistente ----------
def pagina_bot(estado, cuenta, voz_activa):
    st.subheader("Gerardo Bot · asistente virtual")
    mostrar_bot()
    chat = st.session_state.setdefault("chat", [])
    for rol, texto in chat:
        st.chat_message("user" if rol == "user" else "assistant").write(texto)
    pregunta = st.chat_input("Escriba su pregunta…")
    if pregunta:
        with estado.lock:
            respuesta = responder(pregunta, estado.espacios)
        chat += [("user", pregunta), ("bot", respuesta)]
        if voz_activa:
            hablar(respuesta)
        st.rerun()
    mostrar_voz()
