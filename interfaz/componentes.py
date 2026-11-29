"""Componentes HTML del panel (funciones puras que devuelven texto HTML)."""
import base64
from html import escape

from datos.config import AMARILLO, RAIZ, ROJO, ROLES, VERDE, ZONA_MOTOS, ZONAS
from logica.mantenimiento import alertas, rangos, texto_rango
from logica.ocupacion import color_por_pct, resumen_general, resumen_zona


def html_logo(tamano=58):
    """Logo animado hecho con CSS (se ve en cualquier navegador, sin imágenes)."""
    return (f'<i class="plogo" style="--s:{tamano}px" role="img" aria-label="Logo ParkUGB Monitor"><b class="P">P</b>'
            '<i class="w w1"></i><i class="w w2"></i><i class="dot"></i><em class="m"><b></b><b></b><b></b></em></i>')


def html_hero():
    return (f'<div class="hero">{html_logo(120)}<h1>Park<span>UGB</span> Monitor 2.0</h1>'
            '<p>Universidad Gerardo Barrios · Monitoreo inteligente de parqueos</p></div>')


def html_topbar(hora, nombre="", rol=""):
    quien = f'<span class="rol">{escape(ROLES.get(rol, rol))}</span> {escape(nombre)}' if nombre else ""
    return (f'<div class="topbar"><div class="brand">{html_logo(56)}<div>'
            '<h1>ParkUGB Monitor 2.0</h1><span>Universidad Gerardo Barrios · Monitoreo de parqueos</span></div></div>'
            f'<div class="live"><b>●</b>EN VIVO · {hora}<br><small>{quien}</small></div></div>')


def html_bot_animado(pequeno=False):
    """Página HTML (para components.html) con Gerardo Bot flotando, aura pulsante y burbuja de saludo."""
    ruta = RAIZ / "assets" / ("gerardobot_avatar.png" if pequeno else "gerardobot_solo.png")
    try:
        img = "data:image/png;base64," + base64.b64encode(ruta.read_bytes()).decode()
    except OSError:
        img = ""
    ancho = 70 if pequeno else 130
    burbuja = "" if pequeno else ('<div class="b">¡Hola! Soy <b>Gerardo Bot</b>, el asistente virtual de la UGB.'
                                  '<div class="p"><i></i><i></i><i></i></div></div>')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
:root {{ color-scheme: light dark; --t:#14213d; --c:#ffffff; --l:#d6dce8; }}
@media (prefers-color-scheme: dark) {{ :root {{ --t:#e8eefc; --c:#131c2e; --l:#25324b; }} }}
body {{ margin:0; background:transparent; font-family:system-ui,sans-serif; color:var(--t); display:flex; align-items:center; gap:16px; padding:10px 6px; }}
.bot {{ position:relative; width:{ancho}px; flex:none; animation:flota 3s ease-in-out infinite; }}
.bot img {{ width:100%; display:block; filter:drop-shadow(0 10px 12px rgba(31,47,209,.35)); animation:guino 5s infinite; transform-origin:50% 30%; }}
.aura {{ position:absolute; inset:-6px; border-radius:50%; border:2px solid #5ef2b8; opacity:0; animation:aura 2.4s ease-out infinite; }}
.aura.a2 {{ animation-delay:1.2s; }}
.on {{ position:absolute; right:2px; top:2px; width:14px; height:14px; border-radius:50%; background:#3cd68f; border:3px solid var(--c); animation:latido 1.4s infinite; }}
.b {{ background:var(--c); border:1px solid var(--l); border-radius:16px; padding:12px 16px; font-size:14px; line-height:1.4; position:relative; box-shadow:0 6px 18px rgba(20,33,61,.12); }}
.b:before {{ content:""; position:absolute; left:-8px; top:26px; width:14px; height:14px; background:var(--c); border-left:1px solid var(--l); border-bottom:1px solid var(--l); transform:rotate(45deg); }}
.p {{ margin-top:6px; }} .p i {{ display:inline-block; width:7px; height:7px; margin-right:4px; border-radius:50%; background:#4f46e5; animation:punto 1.2s infinite; }}
.p i:nth-child(2) {{ animation-delay:.2s; }} .p i:nth-child(3) {{ animation-delay:.4s; }}
@keyframes flota {{ 50% {{ transform:translateY(-9px); }} }}
@keyframes aura {{ 0% {{ transform:scale(.85); opacity:.8; }} 100% {{ transform:scale(1.3); opacity:0; }} }}
@keyframes latido {{ 50% {{ transform:scale(1.3); }} }}
@keyframes punto {{ 0%,80%,100% {{ transform:translateY(0); opacity:.4; }} 40% {{ transform:translateY(-5px); opacity:1; }} }}
@keyframes guino {{ 0%,92%,100% {{ transform:rotate(0); }} 94% {{ transform:rotate(-4deg); }} 97% {{ transform:rotate(4deg); }} }}
</style></head><body><div class="bot"><i class="aura"></i><i class="aura a2"></i><img src="{img}" alt="Gerardo Bot"><i class="on"></i></div>{burbuja}</body></html>"""


def html_kpis(espacios):
    g = resumen_general(espacios)
    color = color_por_pct(g["pct"])
    tarjetas = [
        (VERDE, "Autos libres", g["libres"], f"de {g['total']} espacios habilitados", ""),
        (ROJO, "Autos ocupados", g["ocupados"], f"{g['pct']}% de ocupación", ""),
        (AMARILLO, "Motos libres", g["moto_libres"], f"de {g['moto_total']} en zona {ZONA_MOTOS}", ""),
        ("#06b6d4", "Accesibles libres", g["discapacidad_libres"], "discapacidad", ""),
        ("#ec4899", "Embarazadas libres", g["embarazada_libres"], "espacios preferenciales", ""),
        ("#8b5cf6", "Reservados", g["reservados"], "visitas con reserva", ""),
        ("#f59e0b", "En mantenimiento", g["mantenimiento"], "espacios fuera de servicio", ""),
        (color, "Ocupación", f"{g['pct']}%", "", f'<div class="bar"><div style="width:{g["pct"]}%;background:{color}"></div></div>'),
    ]
    return '<div class="kpis">' + "".join(
        f'<div class="kpi" style="--c:{c}"><small>{t}</small><b>{v}</b><em>{d}</em>{b}</div>' for c, t, v, d, b in tarjetas
    ) + "</div>"


def html_banner(espacios):
    g = resumen_general(espacios)
    out = ""
    mant = alertas(espacios)
    if mant:
        out += '<div class="banner mant">🚧 ' + "<br>🚧 ".join(escape(a) for a in mant) + "</div>"
    if g["lleno"]:
        destino = (f"dirigir los vehículos a la zona de espera ({g['espera_libres']} lugares libres)"
                   if g["espera_libres"] else "pedir a los conductores esperar en la calle de acceso")
        out += f'<div class="banner full">🚨 PARQUEO LLENO · Avisar a los vigilantes de la entrada y {destino}.</div>'
    else:
        mejores = ", ".join(f"Zona {z} ({n})" for z, n in sorted(g["libres_por_zona"].items(), key=lambda x: -x[1]) if n)
        out += f'<div class="banner ok">✅ Hay espacios disponibles para autos · Dirigir a: {mejores}</div>'
    if g["moto_lleno"]:
        out += f'<div class="banner moto">🏍️ PARQUEO DE MOTOCICLETAS LLENO (zona {ZONA_MOTOS}) · Avisar a los vigilantes.</div>'
    return out


def html_slot(e):
    t, ocupado, num = e["tipo"], e["ocupado"], e["id"][1:]
    if e.get("mantenimiento"):
        clase, icono, titulo = "s-mant", "🚧", f'{e["id"]} · en {e["mantenimiento"].lower()}'
    elif ocupado:
        clase, icono, titulo = "s-ocupado", "🏍" if t == "moto" else "🚗", f'{e["id"]} · ocupado'
    elif e.get("reserva"):
        clase, icono, titulo = "s-visita", "RES", f'{e["id"]} · reservado para visita'
    else:
        clase, icono = {"normal": ("s-libre", "P"), "moto": ("s-libre", "🏍"), "discapacidad": ("s-accesible", "♿"),
                        "embarazada": ("s-embarazada", "🤰"), "espera": ("s-espera", "P")}[t]
        titulo = f'{e["id"]} · libre'
    return f'<div class="slot {clase}" title="{titulo}"><span>{icono}</span>{num}</div>'


def html_zona(espacios, zona):
    cfg, r = ZONAS[zona], resumen_zona(espacios, zona)
    color = color_por_pct(r["pct"])
    texto = "EN MANTENIMIENTO" if r["cerrada"] else "LLENA" if r["llena"] else f"{r['libres']} libres"
    if r["cerrada"]:
        color = AMARILLO
    titulo = "Zona de espera" if r["espera"] else f"Zona {zona}"
    chips = "".join(f'<span class="chip">{n} {libres}/{total}</span>' for n, (libres, total) in
                    ((_nombre_corto(t), v) for t, v in r["especiales"].items()))
    if r["reservados"]:
        chips += f'<span class="chip">Reservados {r["reservados"]}</span>'
    if r["mantenimiento"]:
        chips += f'<span class="chip">🚧 Mantenimiento {r["mantenimiento"]}</span>'
    avisos = "".join(
        f'<div class="zmant">🚧 EN {m.upper()}: {texto_rango(d, h)}</div>' for m, d, h in rangos(espacios, zona))
    slots = "".join(html_slot(e) for e in espacios if e["zona"] == zona)
    return (f'<div class="zona"><div class="zhead"><strong>{titulo} · {escape(cfg["nombre"])}</strong>'
            f'<span class="badge" style="background:{color}">{texto}</span></div>'
            f'<div class="bar"><div style="width:{r["pct"]}%;background:{color}"></div></div>'
            f'<div class="chips">{chips}</div>{avisos}<div class="slots">{slots}</div></div>')


def _nombre_corto(t):
    return {"discapacidad": "♿ Accesibles", "embarazada": "🤰 Embarazadas"}[t]


def html_leyenda():
    items = [("var(--verde)", "Libre"), ("var(--rojo)", "Ocupado"), ("#06b6d4", "Discapacidad"), ("#ec4899", "Embarazada"),
             ("var(--morado)", "Reservado (visita)"), ("var(--amarillo)", "Mantenimiento / zona de espera")]
    return '<div class="leyenda">' + "".join(f'<span><i style="border-color:{c}"></i>{n}</span>' for c, n in items) + "</div>"
