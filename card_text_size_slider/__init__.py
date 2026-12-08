"""Card Text Size Slider

Adds a small floating slider to Anki's review screen that scales the
card text (and everything else on the card) up or down. The chosen size
is remembered between sessions.
"""

from aqt import gui_hooks, mw
from aqt.reviewer import Reviewer
from aqt.webview import WebContent

MSG_PREFIX = "cardTextSize:"
ADDON = __name__


def _config() -> dict:
    return mw.addonManager.getConfig(ADDON) or {}


def _clamp(value: int) -> int:
    cfg = _config()
    lo = int(cfg.get("min_percent", 50))
    hi = int(cfg.get("max_percent", 300))
    return max(lo, min(hi, value))


def _inject(web_content: WebContent, context) -> None:
    if not isinstance(context, Reviewer):
        return
    cfg = _config()
    size = _clamp(int(cfg.get("size_percent", 100)))
    lo = int(cfg.get("min_percent", 50))
    hi = int(cfg.get("max_percent", 300))
    step = int(cfg.get("step_percent", 5))

    web_content.head += f"""
<style id="cts-size">#qa {{ zoom: {size / 100}; }}</style>
<style>
  #cts-box {{
    position: fixed; right: 12px; bottom: 12px; z-index: 99999;
    display: flex; align-items: center; gap: 6px;
    padding: 6px 10px; border-radius: 999px;
    font: 13px/1 system-ui, sans-serif;
    background: rgba(128,128,128,.18); color: inherit;
    opacity: .35; transition: opacity .15s;
    user-select: none;
  }}
  #cts-box:hover, #cts-box:focus-within {{ opacity: 1; }}
  #cts-box button {{
    all: unset; cursor: pointer; width: 20px; text-align: center;
    font-weight: 600; border-radius: 4px;
  }}
  #cts-box button:hover {{ background: rgba(128,128,128,.3); }}
  #cts-box input {{ width: 120px; cursor: pointer; }}
  #cts-val {{ min-width: 38px; text-align: right; cursor: pointer; }}
</style>
"""

    web_content.body += f"""
<div id="cts-box" title="Card text size (click % to reset)">
  <button id="cts-dec" aria-label="Smaller">A&minus;</button>
  <input id="cts-range" type="range" min="{lo}" max="{hi}" step="{step}" value="{size}">
  <button id="cts-inc" aria-label="Larger">A+</button>
  <span id="cts-val">{size}%</span>
</div>
<script>
(function () {{
  const range = document.getElementById("cts-range");
  const val = document.getElementById("cts-val");
  const style = document.getElementById("cts-size");
  const step = {step};
  let saveTimer = null;

  function apply(v, save) {{
    v = Math.max({lo}, Math.min({hi}, Math.round(v)));
    range.value = v;
    val.textContent = v + "%";
    style.textContent = "#qa {{ zoom: " + (v / 100) + "; }}";
    if (save) {{
      clearTimeout(saveTimer);
      saveTimer = setTimeout(() => pycmd("{MSG_PREFIX}" + v), 300);
    }}
  }}

  range.addEventListener("input", () => apply(+range.value, true));
  // Return focus to the card so Anki's keyboard shortcuts keep working.
  range.addEventListener("change", () => range.blur());
  document.getElementById("cts-dec").addEventListener("click", (e) => {{
    apply(+range.value - step, true); e.currentTarget.blur();
  }});
  document.getElementById("cts-inc").addEventListener("click", (e) => {{
    apply(+range.value + step, true); e.currentTarget.blur();
  }});
  val.addEventListener("click", () => apply(100, true));
}})();
</script>
"""


def _on_js_message(handled, message: str, context):
    if not (isinstance(context, Reviewer) and message.startswith(MSG_PREFIX)):
        return handled
    try:
        size = _clamp(int(message[len(MSG_PREFIX):]))
    except ValueError:
        return (True, None)
    cfg = _config()
    cfg["size_percent"] = size
    mw.addonManager.writeConfig(ADDON, cfg)
    return (True, None)


gui_hooks.webview_will_set_content.append(_inject)
gui_hooks.webview_did_receive_js_message.append(_on_js_message)
