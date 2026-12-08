# anki-magnifier

Small Anki add-ons for studying Japanese.

## Card Text Size Slider (`card_text_size_slider`)

Adds a slider to the bottom-right corner of the review screen that scales the card from 50% to 300%.
The A− / A+ buttons change it in 5% steps, and clicking the percentage resets it to 100%.
Your chosen size is remembered.

## Card Word Highlighter (`card_word_highlighter`)

While reviewing, select a word on a card and press **H**.
That word is then highlighted on every card in every deck.
Select it again and press **H** to remove it.
The word list is stored in your collection, so it syncs with AnkiWeb.

Limitation: a word split across formatting (for example kanji with furigana on each character) is not matched.

## Install

Double-click a `.ankiaddon` file with Anki installed, or copy an add-on folder into
`%APPDATA%\Anki2\addons21\`. Restart Anki.

## Test

```bash
npm i --no-save jsdom && node card_word_highlighter/highlight.test.js
```
