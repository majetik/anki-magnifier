"""Card Word Highlighter

While reviewing, select a word on the card and press the highlight key
(default H). That word is then highlighted on every card in every deck.
Select it again and press H to remove it.

The word list lives in the collection, so it syncs through AnkiWeb.
"""

import json
from pathlib import Path

from aqt import gui_hooks, mw
from aqt.utils import tooltip

CONFIG_KEY = "card_word_highlighter_words"
MAX_WORD_LEN = 60
HIGHLIGHT_JS = (Path(__file__).parent / "highlight.js").read_text(encoding="utf-8")


def _words() -> list:
    return mw.col.get_config(CONFIG_KEY, [])


def _js_list(words: list) -> str:
    # Escape "</" so a saved word can never close the <script> tag.
    return json.dumps(words).replace("</", "<\\/")


def _script(words: list) -> str:
    return f"<script>{HIGHLIGHT_JS}\nankiWordHighlight({_js_list(words)});</script>"


def _on_card_will_show(text: str, card, kind: str) -> str:
    # Covers the reviewer, the browser preview and the card layout screen.
    return text + _script(_words())


def _toggle(selected) -> None:
    word = " ".join((selected or "").split())
    if not word:
        tooltip("Select a word on the card first, then press the highlight key.")
        return
    if len(word) > MAX_WORD_LEN:
        tooltip(f"Selection too long (max {MAX_WORD_LEN} characters).")
        return

    words = _words()
    match = next((w for w in words if w.lower() == word.lower()), None)
    if match:
        words.remove(match)
        tooltip(f"Removed highlight: {word}")
    else:
        words.append(word)
        tooltip(f"Highlighted everywhere: {word}")
    mw.col.set_config(CONFIG_KEY, words)
    mw.reviewer.web.eval(
        f"window.ankiWordHighlight && ankiWordHighlight({_js_list(words)});"
    )


def _on_shortcuts(state: str, shortcuts: list) -> None:
    if state != "review":
        return
    key = (mw.addonManager.getConfig(__name__) or {}).get("shortcut", "h")
    shortcuts.append(
        (
            key,
            lambda: mw.reviewer.web.evalWithCallback(
                "window.getSelection().toString()", _toggle
            ),
        )
    )


gui_hooks.card_will_show.append(_on_card_will_show)
gui_hooks.state_shortcuts_will_change.append(_on_shortcuts)
