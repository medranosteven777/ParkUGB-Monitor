"""Alertas de voz con la Web Speech API del navegador (no usa internet ni APIs externas)."""
import json


def html_voz(voz_id, texto):
    """Componente invisible: dice `texto` una sola vez por cada `voz_id` nuevo."""
    return f"""<script>
(function() {{
  var id = {json.dumps(str(voz_id))}, texto = {json.dumps(texto)};
  if (!texto) return;
  try {{ if (localStorage.getItem('parkugb_voz') === id) return; localStorage.setItem('parkugb_voz', id); }} catch (e) {{}}
  if (!('speechSynthesis' in window)) return;
  var u = new SpeechSynthesisUtterance(texto);
  u.lang = 'es-ES'; u.rate = 0.95;
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(u);
}})();
</script>"""


def frase_a_decir(lleno, moto_lleno, previo, ahora, ultima, repetir=30):
    """Decide qué alerta decir. `previo` = (lleno, moto_lleno) de la revisión anterior.
    Dice la alerta al llenarse y la repite cada `repetir` s mientras siga lleno. Devuelve el texto o ''."""
    from datos.config import FRASE_ALERTA, FRASE_ALERTA_MOTOS
    p_lleno, p_moto = previo
    if lleno and (not p_lleno or ahora - ultima > repetir):
        return FRASE_ALERTA
    if moto_lleno and (not p_moto or ahora - ultima > repetir):
        return FRASE_ALERTA_MOTOS
    return ""
