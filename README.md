<p align="center"><img src="assets/logo.svg" alt="Logo ParkUGB Monitor 2.0" width="380"></p>

# ParkUGB Monitor 2.0

Sistema web de monitoreo de parqueos de la **Universidad Gerardo Barrios** · Programación Computacional III · Entrega 2 (Laboratorio 2).

## Integrantes
| Nombre | Carnet |
|---|---|
| Melvin Lizandro Castro Sorto | SMSS018725 |
| Luis Jeovanny Majano Rivera | SMSS025725 |
| Steven Moises Medrano Arbaiza | SMSS025425 |
| William Edgardo Vasquez Lopez | SMSS020525 |

## Descripción
ParkUGB Monitor 2.0 muestra en tiempo real el estado de cada espacio de parqueo del campus, avisa por voz y en pantalla cuando un parqueo se llena y permite gestionar reservas de visitas, mantenimientos de espacios y registros de los vigilantes. Los datos de ocupación son simulados (módulo `fuente_datos/`), que puede reemplazarse por sensores reales sin cambiar el resto del sistema.

**Funcionalidades**
- **5 tipos de inicio de sesión:** estudiante, docente, vigilante, monitoreo y administrador. Cada rol ve solo las opciones de su menú lateral. Las contraseñas se guardan con PBKDF2-SHA256 y sal.
- **Panel en vivo** (actualiza cada 2 s) con KPIs, porcentaje de ocupación por zona y alertas.
- **Zonas y capacidad:** A Auditorio (40), B Edificio Hugo Lindo (50), C Edificio Gerardo Barrios (150), **D Motocicletas (30)**, E Edificio de enfermería (100) y F Zona de espera (40).
- **Espacios prioritarios:** discapacidad ♿ y embarazadas 🤰 (fijos, no se reservan). Los docentes no tienen espacios propios: la prioridad son estudiantes, visitas, discapacidad y embarazadas.
- **Reservas exclusivas para visitas:** el vigilante toca en el mapa el espacio que quiere reservar y llena el formulario (visita, documento, placa, motivo, duración). Hay registro histórico, estados (Reservada, En curso, Finalizada, Cancelada) y descarga en CSV.
- **Mantenimiento y construcción:** monitoreo y administrador marcan rangos de espacios (por ejemplo, zona C del 1 al 4). Salen en amarillo con «EN MANTENIMIENTO», dejan de contarse como disponibles y se muestran en una alerta del panel. Se guardan en la base de datos.
- **Registro manual de entradas y salidas** por zona y categoría (vigilantes).
- **Alertas de voz** («Alerta. Parqueos llenos. Avisar a los vigilantes.») y **Gerardo Bot**, asistente virtual animado con voz. Ambos funcionan sin internet ni APIs externas (Web Speech API del navegador).
- **Logo animado** y diseño que se adapta al tema claro/oscuro del dispositivo.

## Cuentas de demostración
| Tipo | Usuario | Contraseña |
|---|---|---|
| Estudiante | `estudiante` | `Estudiante123` |
| Docente | `docente` | `Docente123` |
| Vigilante | `vigilante` | `Vigilante123` |
| Monitoreo | `monitor` | `Monitor123` |
| Administrador | `admin` | `Admin123` |

## Librerías y versiones
| Librería | Uso | Versión |
|---|---|---|
| Python | lenguaje | VERSION_PYTHON |
| streamlit | interfaz web | VERSION_STREAMLIT |
| pandas | tablas y estadísticas | VERSION_PANDAS |
| pytest | pruebas automáticas | VERSION_PYTEST |
| sqlite3 | base de datos (incluida en Python) | — |

Para ver las versiones instaladas en su equipo: `python3 versiones.py`.

## Instalación y ejecución
**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
**Windows**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Se abre el navegador en `http://localhost:8501`. La app se ejecuta con `streamlit run app.py`, no con el botón de ejecutar de VS Code. Pruebas: `python3 -m pytest`.

## Estructura
```
app.py            punto de entrada: login, pestañas y permisos
datos/            config.py (zonas, roles) y db.py (SQLite) + parkugb.db (base incluida)
fuente_datos/     simulador de sensores (reemplazable)
logica/           reglas sin Streamlit: ocupación, reservas, auth, asistente, estado...
interfaz/         estilos, componentes HTML, páginas y voz
tests/            pruebas automáticas
docs/             manual de usuario y documentación técnica
assets/           logos y mascota Gerardo Bot
```
