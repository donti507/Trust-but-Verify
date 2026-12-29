"use strict";
const el = id => document.getElementById(id);
const put = (id, value) => { el(id).textContent = value; };
function replace(parent, ...items) { parent.textContent = ""; parent.append(...items); }
function node(tag, value, cls = "") {
  const item = document.createElement(tag);
  item.textContent = value;
  item.className = cls;
  return item;
}
const names = ["Schema", "Grounding", "Temporal", "Calendar", "Accrual", "Cross-field", "Convention"];
const fmt = value => value == null ? "—" : Array.isArray(value) ? value.join(", ") : String(value);
const number = x => Number(x.toPrecision(10)).toString();
let doc, field, lambda;
const accept = f => f.p * f.cost <= lambda * f.review;
const icons = [
  "M5 19L19 5 M10 7a3 3 0 1 1-6 0 3 3 0 1 1 6 0 M20 17a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
  "M3 5h18v14H3z M3 6l9 7 9-7",
  "M3 5h18v16H3z M3 10h18 M8 2v6 M16 2v6 M7 15h4 M13 15h4",
  "M3 7h17l-4-4 M21 17H4l4 4"
];
DATA.docs.forEach((d, i) => {
  if (i < 4) {
    const b = node("button", d.title);
    const icon = document.createElementNS(document.querySelector("svg").namespaceURI, "svg");
    icon.setAttribute("viewBox", "0 0 24 24");
    icon.setAttribute("aria-hidden", "true");
    const path = document.createElementNS(icon.namespaceURI, "path");
    path.setAttribute("d", icons[i]);
    icon.append(path);
    b.prepend(icon);
    b.onclick = () => choose(i);
    el("presets").append(b);
  } else el("more").add(new Option(d.title, i));
});
el("more").add(new Option("More examples", ""), 0);
el("more").options[0].disabled = true;
el("more").onchange = e => choose(Number(e.target.value));
el("info").onclick = () => el("about").showModal();

function choose(i) {
  doc = DATA.docs[i];
  put("source", doc.source === "Illustrative" ? "Synthetic · Illustrative" : "Cached synthetic");
  [...el("presets").children].forEach((b, j) => b.setAttribute("aria-pressed", i === j));
  el("more").value = i < 4 ? "" : i;
  replace(el("fields"), ...doc.fields.map(f => {
    const b = node("button", doc.source === "Illustrative" ? f.name.split(" (")[0] : f.name);
    b.append(node("span", ""));
    b.onclick = () => selectField(f);
    return b;
  }));
  el("fields").scrollTop = 0;
  selectField(doc.fields.find(f => f.path === doc.focus));
}

function showText() {
  const paper = el("text");
  replace(paper);
  const [a, b] = field.span || [-1, -1];
  let offset = 0;
  function segment(parent, content) {
    const chars = Array.from(content);
    const start = Math.max(a - offset, 0), end = Math.min(b - offset, chars.length);
    if (start < end) {
      parent.append(chars.slice(0, start).join(""), node("mark", chars.slice(start, end).join("")),
                    chars.slice(end).join(""));
    } else parent.append(content);
    offset += chars.length;
  }
  if (doc.source !== "Illustrative") segment(paper, doc.text);
  else for (const line of doc.text.split("\n")) {
    if (line.includes(": ")) {
      const row = node("div", "", "term");
      const [key, val] = line.split(": ");
      const value = node("span", "");
      row.append(node("span", key), value);
      offset += key.length + 2;
      segment(value, val);
      paper.append(row);
    } else if (line) {
      paper.append(node("h3", line));
      offset += line.length;
    }
    offset++;
  }
  const highlight = paper.querySelector("mark");
  paper.scrollTop = highlight ? paper.scrollTop + highlight.getBoundingClientRect().top -
    paper.getBoundingClientRect().top - paper.clientHeight / 2 : 0;
}

function selectField(f) {
  field = f;
  showText();
  put("name", f.name);
  put("agreement", f.agreement + " / " + DATA.k + " agree");
  replace(el("samples"), ...f.samples.map(s => node("span", fmt(s))));
  put("span", f.span ? "✓ Span found · characters " + f.span.join("–") : "— Span not found");
  put("value", f.rejection ? "Rejected" : fmt(f.value));
  put("gold", fmt(f.gold));
  put("error", f.error ? "Error" : "Match");
  el("error").className = f.error ? "HARD" : "PASS";
  put("rejection", f.rejection || "");
  replace(el("rules"), ...f.checks.map((c, i) => {
    const row = node("div", "", "check");
    const title = node("b", names[i]);
    title.prepend(node("em", c.rule));
    row.append(title, node("span", c.status, "badge " + c.status), node("div", c.reason));
    return row;
  }));
  put("risk", f.p);
  put("cost", f.cost);
  put("severity", f.severity);
  refresh();
}

function refresh() {
  const n = Number(el("slider").value);
  lambda = n === 1980 ? DATA.registered : Number((10 ** (n / 1000 - 1)).toPrecision(4));
  put("lambda", lambda);
  el("slider").setAttribute("aria-valuetext", lambda.toString());
  replace(el("limits"), ...Object.entries(DATA.costs).map(([key, cost]) => {
    const label = node("span", key);
    label.append(node("b", number(lambda * DATA.review / cost)));
    return label;
  }));
  const accepted = doc.fields.filter(accept);
  put("count", (doc.fields.length - accepted.length) + " to review");
  doc.fields.forEach((f, i) => {
    const button = el("fields").children[i];
    button.setAttribute("aria-pressed", f === field);
    button.lastChild.textContent = accept(f) ? "✓ Accept" : "! Review";
    button.lastChild.className = "badge " + (accept(f) ? "PASS" : "HARD");
  });
  const expected = field.p * field.cost, limit = lambda * field.review;
  const scale = Math.max(expected, limit);
  put("expected", number(expected));
  put("cut", number(limit));
  el("riskBar").style.width = 100 * expected / scale + "%";
  el("cutBar").style.width = 100 * limit / scale + "%";
  const ok = accept(field);
  put("outcome", ok ? "✓  Straight-through" : "!  Needs human review");
  el("outcome").className = ok ? "PASS" : "HARD";
  let note = ok ? "Expected error cost is within the review threshold." : "Expected error cost exceeds the review threshold.";
  if (field.cost <= limit) note = "Even at p̂ = 1, this field costs at most " + field.cost + ". Any probability is accepted here.";
  if (field.rejection) note = "The rejected value counts as an error. The selector still applies the cost rule.";
  if (field.path.endsWith("payer") && field.error && doc.focus.endsWith("payer"))
    note = "Blind spot: swapping both parties preserves consistency. The checks pass despite the error.";
  if (field.path.endsWith("fixed_rate") && field.checks[4].status === "HARD")
    note = "V5 flags the amount mismatch. The selector uses expected cost to decide whether to escalate.";
  put("explain", note);
  const errors = accepted.filter(f => f.error);
  const total = errors.reduce((sum, f) => sum + f.cost, 0);
  const loss = Math.min(DATA.budget, total) / DATA.budget;
  put("loss", "L = " + number(loss));
  put("accepted", errors.length + " accepted error" + (errors.length === 1 ? "" : "s"));
  put("calc", "min{" + DATA.budget + ", " + number(total) + "} / " + DATA.budget + " = " + number(loss));
  el("lossBar").style.width = 100 * loss + "%";
}
el("slider").oninput = refresh;
el("reset").onclick = () => { el("slider").value = 1980; refresh(); };
el("slider").value = 1980;
choose(0);
