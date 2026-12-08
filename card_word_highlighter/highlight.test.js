// Run: npm i --no-save jsdom && node card_word_highlighter/highlight.test.js
const assert = require("assert");
const fs = require("fs");
const path = require("path");
const { JSDOM } = require("jsdom");

const dom = new JSDOM(
  `<div id="qa">日本語を話す。日本は国。<ruby>漢字<rt>かんじ</rt></ruby> Cat cat</div>`,
  { runScripts: "outside-only" }
);
dom.window.eval(fs.readFileSync(path.join(__dirname, "highlight.js"), "utf8"));
const qa = dom.window.document.getElementById("qa");
const marks = () => [...qa.querySelectorAll("mark.awh")].map((m) => m.textContent);

dom.window.ankiWordHighlight(["日本", "日本語", "かんじ", "cat"]);
assert.deepStrictEqual(marks(), ["日本語", "日本", "Cat", "cat"]); // longest wins, <rt> skipped, case-insensitive

dom.window.ankiWordHighlight(["日本"]); // re-run with a removed word
assert.deepStrictEqual(marks(), ["日本", "日本"]);

dom.window.ankiWordHighlight([]);
assert.deepStrictEqual(marks(), []);
assert.strictEqual(qa.textContent, "日本語を話す。日本は国。漢字かんじ Cat cat");

console.log("ok");
