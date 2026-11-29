"""Configuración general: zonas, tipos de espacio, roles, textos y colores."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
AVATAR = RAIZ / "assets" / "gerardobot_avatar.png"
IMAGEN_BOT = RAIZ / "assets" / "gerardobot_solo.png"

# Tipos de espacio: normal (autos), moto, discapacidad, embarazada y espera.
# vehiculo: "carro", "moto" o "espera". cupos: cantidad de espacios de cada tipo; la suma es el total de la zona.
# Los espacios de discapacidad y embarazadas son prioritarios y fijos; el resto lo puede reservar un vigilante.
ZONAS = {
    "A": {"nombre": "Auditorio", "vehiculo": "carro",
          "cupos": {"discapacidad": 4, "embarazada": 4, "normal": 32}},                    # 40 espacios
    "B": {"nombre": "Edificio Hugo Lindo", "vehiculo": "carro",
          "cupos": {"discapacidad": 4, "embarazada": 4, "normal": 42}},                    # 50 espacios
    "C": {"nombre": "Edificio Gerardo Barrios", "vehiculo": "carro",
          "cupos": {"discapacidad": 6, "embarazada": 6, "normal": 138}},                   # 150 espacios
    "D": {"nombre": "Motocicletas", "vehiculo": "moto",
          "cupos": {"moto": 30}},                                                          # 30 espacios
    "E": {"nombre": "Edificio de enfermería", "vehiculo": "carro",
          "cupos": {"discapacidad": 5, "embarazada": 5, "normal": 90}},                    # 100 espacios
    "F": {"nombre": "Zona de espera (cancha)", "vehiculo": "espera",
          "cupos": {"espera": 40}},                                                        # 40 espacios
}
ZONA_ESPERA = "F"
ZONA_MOTOS = "D"
ZONAS_CARRO = [z for z, c in ZONAS.items() if c["vehiculo"] == "carro"]
ORDEN_TIPOS = ("discapacidad", "embarazada", "normal", "moto", "espera")
TIPO_GENERAL = {"carro": "normal", "moto": "moto"}

# probabilidad de que el simulador ocupe un espacio en cada escenario
ESCENARIOS = {"Flujo normal": 0.5, "Hora pico": 0.8, "Salida": 0.2}

VERDE, ROJO, AMARILLO, AZUL = "#10c98a", "#f2406a", "#f5a60a", "#3b82f6"

# ---------- Roles y permisos ----------
ROLES = {"estudiante": "Estudiante", "docente": "Docente", "vigilante": "Vigilante",
         "monitor": "Monitoreo", "administrador": "Administrador"}
PERMISOS = {  # pestañas visibles por rol
    "estudiante": ("panel", "bot"),
    "docente": ("panel", "bot"),
    "vigilante": ("panel", "vigilantes", "reservas", "bot"),
    "monitor": ("panel", "historial", "reservas", "mantenimiento", "bot"),
    "administrador": ("panel", "vigilantes", "reservas", "mantenimiento", "historial", "usuarios", "bot"),
}
ROLES_REGISTRAN = ("vigilante", "administrador")        # registran entradas/salidas y crean reservas
ROLES_MANTENIMIENTO = ("monitor", "administrador")      # marcan espacios en mantenimiento o construcción
MOTIVOS_MANTENIMIENTO = ("Mantenimiento", "Construcción", "Limpieza", "Otro")

# Cuentas de demostración (usuario, nombre, rol, aula —no se usa—, contraseña)
USUARIOS_DEMO = [
    ("estudiante", "Estudiante Demo", "estudiante", None, "Estudiante123"),
    ("docente", "Docente Demo", "docente", None, "Docente123"),
    ("vigilante", "Vigilante Demo", "vigilante", None, "Vigilante123"),
    ("monitor", "Encargado de Monitoreo", "monitor", None, "Monitor123"),
    ("admin", "Administrador UGB", "administrador", None, "Admin123"),
]

FRASE_ALERTA = "Alerta. Parqueos llenos. Avisar a los vigilantes."
FRASE_ALERTA_MOTOS = "Alerta. Parqueo de motocicletas lleno. Avisar a los vigilantes."
FRASE_PRUEBA = "Prueba de voz. El sistema de alertas está funcionando."
SALUDO_BOT = ("Hola, soy Gerardo Bot, el asistente virtual de la Universidad Gerardo Barrios. "
              "Pregúnteme por los parqueos de autos y motos, los espacios accesibles, el mantenimiento o las zonas.")
REPETIR_CADA = 30          # segundos entre repeticiones de la alerta de voz mientras siga lleno
INTERVALO_HISTORIAL = 10   # segundos entre registros del historial
