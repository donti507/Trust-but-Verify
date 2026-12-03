"use strict";

(() => {
  // Each folded UTF-16 unit points back into the untouched textarea value.
  // Whitespace runs share one searchable space but retain their full source span.
  function searchIndex(text) {
    let value = "";
    const starts = [], ends = [];
    for (let offset = 0; offset < text.length;) {
      const character = String.fromCodePoint(text.codePointAt(offset));
      const end = offset + character.length;
      if (/\s/u.test(character)) {
        if (value.endsWith(" ")) ends[ends.length - 1] = end;
        else { value += " "; starts.push(offset); ends.push(end); }
      } else {
        const folded = character.toLowerCase();
        value += folded;
        for (let unit = 0; unit < folded.length; unit++) {
          starts.push(offset);
          ends.push(end);
        }
      }
      offset = end;
    }
    return {value, starts, ends};
  }

  function findMatches(index, query) {
    const needle = searchIndex(query).value.trim();
    const matches = [];
    if (!needle) return matches;
    let offset = index.value.indexOf(needle);
    while (offset !== -1) {
      matches.push([index.starts[offset], index.ends[offset + needle.length - 1]]);
      offset = index.value.indexOf(needle, offset + needle.length);
    }
    return matches;
  }

  if (typeof module !== "undefined" && module.exports) module.exports = {searchIndex, findMatches};
  if (typeof document === "undefined") return;
  const source = document.querySelector("#source-text");
  const input = document.querySelector("#source-search");
  const mirror = document.querySelector("#source-highlights");
  if (!source || !input || !mirror) return;
  const previous = document.querySelector("#source-search-prev");
  const next = document.querySelector("#source-search-next");
  const counter = document.querySelector("#source-search-count");
  const original = source.value;
  const index = searchIndex(original);
  let matches = [], current = -1;

  function syncScroll() {
    mirror.scrollTop = source.scrollTop;
    mirror.scrollLeft = source.scrollLeft;
  }

  function resizeMirror() {
    const style = getComputedStyle(source);
    for (const property of ["fontFamily", "fontSize", "fontWeight", "fontStyle", "lineHeight", "letterSpacing",
      "wordSpacing", "textIndent", "textTransform", "tabSize", "paddingTop", "paddingRight", "paddingBottom", "paddingLeft"]) {
      mirror.style[property] = style[property];
    }
    mirror.style.width = (source.clientWidth + parseFloat(style.borderLeftWidth) + parseFloat(style.borderRightWidth)) + "px";
    mirror.style.height = (source.clientHeight + parseFloat(style.borderTopWidth) + parseFloat(style.borderBottomWidth)) + "px";
    syncScroll();
  }

  function paint() {
    const fragment = document.createDocumentFragment();
    let end = 0;
    matches.forEach(([start, stop], number) => {
      fragment.append(document.createTextNode(original.slice(end, start)));
      const mark = document.createElement("mark");
      mark.textContent = original.slice(start, stop);
      if (number === current) mark.dataset.currentMatch = "";
      fragment.append(mark);
      end = stop;
    });
    fragment.append(document.createTextNode(original.slice(end)));
    mirror.replaceChildren(fragment);
    counter.textContent = `${current + 1} of ${matches.length}`;
    previous.disabled = next.disabled = !matches.length;
    resizeMirror();
  }

  function selectCurrent() {
    paint();
    if (current < 0) {
      source.setSelectionRange(source.selectionStart, source.selectionStart);
      return;
    }
    const [start, end] = matches[current];
    // Do not steal focus from the search input or dispatch a selection/save event.
    source.setSelectionRange(start, end);
    syncScroll();
    const mark = mirror.querySelector("[data-current-match]");
    const matchBox = mark.getBoundingClientRect();
    const viewport = source.getBoundingClientRect();
    source.scrollTop += matchBox.top - viewport.top - (source.clientHeight - matchBox.height) / 2;
    syncScroll();
  }

  function search() {
    matches = findMatches(index, input.value);
    current = matches.length ? 0 : -1;
    selectCurrent();
  }

  function move(delta) {
    if (!matches.length) return;
    current = (current + delta + matches.length) % matches.length;
    selectCurrent();
  }

  input.addEventListener("input", search);
  input.addEventListener("keydown", event => {
    if (event.key === "Enter") {
      event.preventDefault();
      move(event.shiftKey ? -1 : 1);
    }
  });
  previous.addEventListener("click", () => move(-1));
  next.addEventListener("click", () => move(1));
  for (const chip of document.querySelectorAll("[data-search-query]")) {
    chip.addEventListener("click", () => {
      input.value = chip.dataset.searchQuery;
      input.focus({preventScroll: true});
      search();
    });
  }
  source.addEventListener("scroll", syncScroll);
  window.addEventListener("resize", resizeMirror);
  if (typeof ResizeObserver !== "undefined") new ResizeObserver(resizeMirror).observe(source);
  paint();
})();
