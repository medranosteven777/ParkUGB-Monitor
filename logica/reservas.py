"""Reservas para visitas. El vigilante elige cualquier espacio general libre (no los de discapacidad ni embarazadas)."""
import re

from datos.config import ZONA_MOTOS, ZONAS_CARRO

VEHICULOS = ("Carro", "Moto")
TIPOS_RESERVABLES = ("normal", "moto")


def zonas_para(vehiculo):
    return list(ZONAS_CARRO) if vehiculo == "Carro" else [ZONA_MOTOS]


def espacios_reservables(espacios, zona):
    return [e for e in espacios if e["zona"] == zona and e["tipo"] in TIPOS_RESERVABLES
            and not e["ocupado"] and not e.get("reserva") and not e.get("mantenimiento")]


def validar(d):
    """Valida el formulario de reserva. Devuelve la lista de errores (vacía si todo está bien)."""
    errores = []
    if len((d.get("visitante") or "").strip()) < 3:
        errores.append("Escriba el nombre completo de la visita (mínimo 3 letras).")
    if not re.fullmatch(r"[A-Za-z0-9\-]{5,20}", (d.get("documento") or "").strip()):
        errores.append("El documento debe tener entre 5 y 20 letras, números o guiones.")
    if d.get("telefono") and not re.fullmatch(r"[0-9+\- ]{8,15}", d["telefono"].strip()):
        errores.append("El teléfono debe tener entre 8 y 15 dígitos.")
    if d.get("vehiculo") not in VEHICULOS:
        errores.append("Seleccione el tipo de vehículo.")
    if not re.fullmatch(r"[A-Z0-9\-]{5,8}", (d.get("placa") or "").strip().upper()):
        errores.append("La placa debe tener entre 5 y 8 letras, números o guiones.")
    if len((d.get("visita_a") or "").strip()) < 3:
        errores.append("Indique a quién o a qué área visita.")
    if len((d.get("motivo") or "").strip()) < 3:
        errores.append("Indique el motivo de la visita.")
    if not isinstance(d.get("horas"), int) or not 1 <= d["horas"] <= 8:
        errores.append("La duración debe ser de 1 a 8 horas.")
    if not d.get("espacio"):
        errores.append("Toque en el mapa el espacio que desea reservar.")
    return errores


def _buscar(espacios, espacio_id):
    for e in espacios:
        if e["id"] == espacio_id:
            return e
    raise ValueError(f"El espacio {espacio_id} no existe.")


def marcar_reservado(espacios, espacio_id, reserva_id):
    e = _buscar(espacios, espacio_id)
    if e["tipo"] not in TIPOS_RESERVABLES:
        raise ValueError("Los espacios de discapacidad, embarazadas y espera no se pueden reservar.")
    if e["ocupado"] or e.get("reserva") or e.get("mantenimiento"):
        raise ValueError(f"El espacio {espacio_id} ya no está disponible.")
    e["reserva"] = reserva_id


def marcar_llegada(espacios, espacio_id):
    _buscar(espacios, espacio_id)["ocupado"] = True


def liberar(espacios, espacio_id):
    e = _buscar(espacios, espacio_id)
    e["ocupado"], e["reserva"] = False, None
