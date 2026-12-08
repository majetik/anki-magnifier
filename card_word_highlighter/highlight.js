// Wraps every occurrence of the saved words inside #qa in <mark class="awh">.
// Called again with a new list after a word is added or removed.
window.ankiWordHighlight = function (words) {
  const root = document.getElementById("qa") || document.body;

  // Undo previous highlights so removed words disappear.
  root.querySelectorAll("mark.awh").forEach((m) => {
    m.replaceWith(document.createTextNode(m.textContent));
  });
  root.normalize();
  if (!words.length) return;

  const escaped = words
    .slice()
    .sort((a, b) => b.length - a.length) // longest first, so 日本語 wins over 日本
    .map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  const re = new RegExp(escaped.join("|"), "gi");

  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode: (n) =>
      n.parentElement.closest("script, style, rt, mark.awh, #cts-box")
        ? NodeFilter.FILTER_REJECT
        : NodeFilter.FILTER_ACCEPT,
  });
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);

  for (const node of nodes) {
    const text = node.nodeValue;
    re.lastIndex = 0;
    if (!re.test(text)) continue;
    re.lastIndex = 0;
    const frag = document.createDocumentFragment();
    let last = 0;
    for (const m of text.matchAll(re)) {
      frag.append(text.slice(last, m.index));
      const mark = document.createElement("mark");
      mark.className = "awh";
      mark.style.cssText =
        "background: rgba(255, 213, 0, .45); color: inherit; border-radius: 3px; padding: 0 1px;";
      mark.textContent = m[0];
      frag.append(mark);
      last = m.index + m[0].length;
    }
    frag.append(text.slice(last));
    node.replaceWith(frag);
  }
};
