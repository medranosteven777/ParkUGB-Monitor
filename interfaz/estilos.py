"""Estilos CSS: se adaptan al tema claro/oscuro del dispositivo (prefers-color-scheme)."""

CSS = """<style>
:root {
  --bg:#f3f6fb; --card:#ffffff; --borde:#d6dce8; --txt:#14213d; --txt2:#5b6780; --track:#e3e8f2;
  --verde:#10c98a; --rojo:#f2406a; --amarillo:#f5a60a; --azul:#3b82f6; --morado:#8b5cf6;
  --l-bg:#effaf5; --o-bg:#fdecef; --r-bg:#eef4ff; --e-bg:#fff7e6; --sombra:0 6px 24px rgba(20,33,61,.08);
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg:#0b1220; --card:#131c2e; --borde:#25324b; --txt:#e8eefc; --txt2:#93a2c0; --track:#22304a;
    --l-bg:#0f2a24; --o-bg:#32141d; --r-bg:#13264a; --e-bg:#2f2410; --sombra:0 6px 24px rgba(0,0,0,.35);
  }
}
.stApp {background:var(--bg) !important}
#MainMenu, footer {visibility:hidden}
[data-testid="stHeader"] {background:transparent}
[data-testid="stAppDeployButton"], [data-testid="stDecoration"], [data-testid="stStatusWidget"] {display:none}
/* el botón para abrir el menú lateral debe verse siempre */
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {display:flex !important; visibility:visible !important}
.block-container {padding-top:4.5rem; max-width:1320px}
.topbar {display:flex; align-items:center; justify-content:space-between; gap:16px; flex-wrap:wrap;
  background:linear-gradient(120deg,#0e1a3a,#1f2fd1 60%,#6d28d9); color:#fff; border-radius:18px; padding:16px 24px; margin-bottom:16px;
  box-shadow:var(--sombra)}
.brand {display:flex; align-items:center; gap:14px}
.brand img {width:58px; height:58px; border-radius:14px; background:#fff; padding:3px}
.brand h1 {margin:0 !important; padding:0 !important; font-size:26px !important; color:#fff !important; line-height:1.15 !important}
.brand span {font-size:13px; opacity:.85}
.live {background:rgba(255,255,255,.15); border-radius:999px; padding:8px 16px; font-size:13px; font-weight:600; text-align:right}
.live b {color:#5ef2b8; margin-right:6px; animation:blink 1.4s infinite}
@keyframes blink {50% {opacity:.25}}
.rol {display:inline-block; background:rgba(255,255,255,.2); border-radius:99px; padding:2px 10px; font-size:12px; margin-left:8px}
.kpis {display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:14px; margin-bottom:14px}
.kpi {background:var(--card); border-radius:16px; padding:14px 16px; border:1px solid var(--borde); border-left:6px solid var(--c); box-shadow:var(--sombra)}
.kpi small {color:var(--txt2); font-size:12px; font-weight:700; text-transform:uppercase; letter-spacing:.05em}
.kpi b {display:block; font-size:32px; line-height:1.15; color:var(--txt)}
.kpi em {font-style:normal; font-size:12px; color:var(--txt2)}
.bar {height:8px; background:var(--track); border-radius:99px; overflow:hidden; margin-top:6px}
.bar div {height:100%; border-radius:99px; transition:width .6s}
.banner {border-radius:14px; padding:14px 20px; font-weight:600; margin-bottom:16px; border:2px solid; color:var(--txt)}
.banner.ok {background:var(--l-bg); border-color:var(--verde)}
.banner.full {background:var(--o-bg); border-color:var(--rojo); animation:pulso 1.2s infinite}
.banner.moto {background:var(--e-bg); border-color:var(--amarillo)}
@keyframes pulso {50% {box-shadow:0 0 0 7px rgba(242,64,106,.25)}}
.zona {background:var(--card); border:1px solid var(--borde); border-radius:18px; padding:16px; margin-bottom:14px; box-shadow:var(--sombra)}
.zhead {display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap}
.zhead strong {font-size:16px; color:var(--txt)}
.badge {border-radius:99px; padding:3px 12px; font-size:12px; font-weight:700; color:#fff}
.chips {display:flex; flex-wrap:wrap; gap:6px; margin-top:8px}
.chip {font-size:11px; font-weight:700; border-radius:99px; padding:2px 9px; border:1px solid var(--borde); color:var(--txt2)}
.slots {display:grid; grid-template-columns:repeat(auto-fill,minmax(42px,1fr)); gap:6px; margin-top:12px}
.slot {height:48px; border-radius:8px; border:2px solid; display:flex; flex-direction:column; align-items:center;
  justify-content:center; font-size:10px; font-weight:700; line-height:1.1}
.slot span {font-size:16px}
.s-libre {border-color:var(--verde); color:var(--verde); background:var(--l-bg)}
.s-ocupado {border-color:var(--rojo); background:var(--o-bg); color:var(--rojo)}
.s-visita {border-color:var(--morado); color:var(--morado); background:var(--r-bg)}
.s-mant {border-color:var(--amarillo); color:#b45309; background:repeating-linear-gradient(45deg,var(--e-bg),var(--e-bg) 6px,rgba(245,166,10,.28) 6px,rgba(245,166,10,.28) 12px)}
.zmant {margin-top:10px; border:2px solid var(--amarillo); background:var(--e-bg); color:var(--txt); border-radius:12px; padding:8px 12px; font-size:13px; font-weight:600}
.banner.mant {background:var(--e-bg); border-color:var(--amarillo)}
.s-accesible {border-color:#06b6d4; color:#06b6d4; background:var(--r-bg)}
.s-embarazada {border-color:#ec4899; color:#ec4899; background:var(--r-bg)}
.s-espera {border-color:var(--amarillo); color:var(--amarillo); background:var(--e-bg)}
.leyenda {display:flex; flex-wrap:wrap; gap:14px; font-size:13px; color:var(--txt2); padding:4px 4px 12px}
.leyenda i {display:inline-block; width:14px; height:14px; border-radius:4px; margin-right:6px; vertical-align:-2px; border:2px solid}
.hero {text-align:center; padding:8px 0 4px}

.hero h1 {margin:6px 0 0 !important; color:var(--txt) !important; font-size:30px !important}
.hero p {color:var(--txt2); margin:2px 0 14px}
.botcard {display:flex; gap:14px; align-items:center; background:var(--card); border:1px solid var(--borde); border-radius:18px; padding:14px; margin-bottom:10px}
.botcard img {width:84px; border-radius:14px}
.alertas {background:var(--card); border:1px solid var(--borde); border-radius:14px; padding:8px 14px; margin-bottom:12px; font-size:13px; color:var(--txt)}

/* Logo animado (CSS): punto de señal que late, ondas y mini espacios que cambian de color */
.plogo {font-style:normal; position:relative; display:inline-block; width:1em; height:1em; font-size:var(--s,58px); border-radius:.24em;
  background:linear-gradient(135deg,#1f2fd1,#5b4be8); box-shadow:0 .08em .3em rgba(31,47,209,.45); flex:none}
.plogo .P {font-style:normal; position:absolute; inset:0; display:flex; align-items:center; justify-content:center; color:#fff;
  font:900 .68em/1 system-ui,sans-serif; padding-bottom:.06em}
.plogo .dot {position:absolute; right:-.07em; top:-.07em; width:.27em; height:.27em; border-radius:50%; background:#3cd68f;
  border:.05em solid #fff; animation:latido 1.4s ease-in-out infinite}
.plogo .w {position:absolute; right:-.2em; top:-.2em; width:.4em; height:.4em; border:.04em solid #3cd68f; border-radius:50%; opacity:0;
  animation:onda 2.4s ease-out infinite}
.plogo .w2 {animation-delay:1.2s}
.plogo .m {font-style:normal; position:absolute; bottom:.07em; left:.2em; display:flex; gap:.04em}
.plogo .m b {width:.14em; height:.05em; border-radius:.02em; background:#3cd68f; animation:mini 3s infinite}
.plogo .m b:nth-child(2) {animation-delay:1s}
.plogo .m b:nth-child(3) {animation-delay:2s}
@keyframes latido {0%,100% {transform:scale(1)} 50% {transform:scale(1.28)}}
@keyframes onda {0% {transform:scale(.3); opacity:.9} 100% {transform:scale(1.5); opacity:0}}
@keyframes mini {0%,100% {background:#3cd68f} 33% {background:#f2406a} 66% {background:#60a5fa}}
.hero {display:flex; flex-direction:column; align-items:center}
.hero .plogo {margin-bottom:10px}
.hero h1 span {color:#4f46e5}

/* Menú lateral tipo portal UGB */
[data-testid="stSidebar"] {background:#071a45 !important}
[data-testid="stSidebar"] * {color:#e8eefc}
[data-testid="stSidebar"] hr {border-color:rgba(255,255,255,.15)}
[data-testid="stSidebar"] .stButton > button {justify-content:flex-start; text-align:left; background:transparent; border:0; border-radius:10px; padding:.6rem .9rem; font-weight:600}
[data-testid="stSidebar"] .stButton > button:hover {background:rgba(255,255,255,.1)}
[data-testid="stSidebar"] .stButton > button[kind="primary"] {background:rgba(255,255,255,.16); border-left:4px solid #5ef2b8}
[data-testid="stSidebar"] [data-baseweb="select"] > div {background:rgba(255,255,255,.12) !important; border-color:rgba(255,255,255,.25) !important}
[data-testid="stSidebar"] [data-baseweb="select"] svg {fill:#fff}
.side-brand {display:flex; align-items:center; gap:12px; padding:6px 4px 12px}
.side-brand b {display:block; font-size:17px; color:#fff}
.side-brand span {font-size:12px; opacity:.8}
.side-user {background:rgba(255,255,255,.08); border-radius:12px; padding:10px 14px; margin-bottom:12px; font-weight:600}
.side-user small {opacity:.8; font-weight:400}
</style>"""
