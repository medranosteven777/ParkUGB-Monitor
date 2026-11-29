"""Gerardo Bot: asistente virtual basado en reglas (sin internet ni APIs externas)."""
import unicodedata

from datos.config import SALUDO_BOT, ZONA_ESPERA, ZONA_MOTOS, ZONAS
from logica.mantenimiento import alertas as alertas_mantenimiento
from logica.ocupacion import resumen_general, resumen_zona, zonas_llenas

NOMBRES_TIPO = {"discapacidad": "para personas con discapacidad", "embarazada": "para mujeres embarazadas"}


def normalizar(texto):
    sin_tilde = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin_tilde if unicodedata.category(c) != "Mn").strip()


def _zona_mencionada(t):
    palabras = t.replace("?", " ").replace(",", " ").split()
    for z, cfg in ZONAS.items():
        if f"zona {z.lower()}" in t or z.lower() in palabras:
            return z
        nombre = normalizar(cfg["nombre"].split("(")[0])
        if nombre in t:
            return z
    return None


def _texto_zona(espacios, z):
    cfg, r = ZONAS[z], resumen_zona(espacios, z)
    if r["espera"]:
        return f"La zona de espera ({cfg['nombre']}) tiene {r['libres']} lugares libres de {r['total']}."
    txt = f"Zona {z} ({cfg['nombre']}): {r['libres']} libres de {r['total']}, {r['pct']}% ocupada."
    if r["llena"]:
        txt += " Está LLENA."
    if r["mantenimiento"]:
        txt += f" {r['mantenimiento']} espacios están en mantenimiento."
    esp = [f"{l} {NOMBRES_TIPO[t]}" for t, (l, _) in r["especiales"].items()]
    return txt + (" Espacios especiales libres: " + ", ".join(esp) + "." if esp else "")


def responder(pregunta, espacios):
    t = normalizar(pregunta or "")
    g = resumen_general(espacios)
    if not t:
        return "Escriba su pregunta, por ejemplo: «¿cuántos espacios libres hay?»."
    if any(p in t for p in ("hola", "buenas", "quien eres", "ayuda", "que puedes")):
        return SALUDO_BOT
    if any(p in t for p in ("moto", "motocicleta")):
        txt = f"Zona {ZONA_MOTOS} de motocicletas: {g['moto_libres']} libres de {g['moto_total']}."
        return txt + (" Está LLENA." if g["moto_lleno"] else "")
    if any(p in t for p in ("discapacidad", "discapacitado", "accesible", "silla de ruedas")):
        return f"Hay {g['discapacidad_libres']} espacios libres para personas con discapacidad en las zonas de autos."
    if "embaraz" in t:
        return f"Hay {g['embarazada_libres']} espacios libres para mujeres embarazadas."
    if any(p in t for p in ("mantenimiento", "construccion", "obra", "cerrado", "bloqueado")):
        al = alertas_mantenimiento(espacios)
        return "Hay espacios fuera de servicio: " + "; ".join(al) + "." if al else "No hay espacios en mantenimiento ni construcción."
    if any(p in t for p in ("visita", "reserva", "visitante")):
        return (f"Hay {g['reservados']} espacios reservados para visitas. Las reservas las registra un vigilante "
                "(solo para visitas) tocando el espacio en el mapa de la pestaña Reservas.")
    if any(p in t for p in ("espera", "cancha")):
        return f"La zona de espera ({ZONAS[ZONA_ESPERA]['nombre']}) tiene {g['espera_libres']} lugares libres."
    z = _zona_mencionada(t)
    if z:
        return _texto_zona(espacios, z)
    if any(p in t for p in ("lleno", "llena", "alerta")):
        if g["lleno"]:
            return "Sí, el parqueo de autos está LLENO. Dirija a los conductores a la zona de espera."
        llenas = sorted(zonas_llenas(espacios))
        return "Zonas llenas: " + ", ".join(llenas) + "." if llenas else "No hay zonas llenas por ahora."
    if any(p in t for p in ("mejor", "recomienda", "donde", "estacionar", "parquear")):
        if not g["libres_por_zona"] or g["libres"] == 0:
            return "No hay espacios generales libres. Use la zona de espera."
        z, n = max(g["libres_por_zona"].items(), key=lambda x: x[1])
        return f"Le recomiendo la zona {z} ({ZONAS[z]['nombre']}), con {n} espacios libres."
    if any(p in t for p in ("cuanto", "libre", "disponible", "ocupa", "porcentaje", "espacio")):
        return (f"Autos: {g['libres']} libres de {g['total']} ({g['pct']}% ocupado). "
                f"Motos: {g['moto_libres']} libres de {g['moto_total']}.")
    return "No entendí. Pruebe: «espacios libres», «zona B», «motos», «discapacidad», «embarazadas», «reservas», «mantenimiento» o «dónde estaciono»."
