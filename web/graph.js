// The knowledge graph: every name is a dot, every fact is a line between two names.
const canvas = document.getElementById("graph");
const details = document.getElementById("details"), find = document.getElementById("find"), only = document.getElementById("only");
const key = name => name.toLowerCase().replace(/[\s-]/g, "");   // "KV cache" and "KVCache" are one dot
let allFacts = [], dots = new Map(), lines = [], picked = null;
let view = { x: 0, y: 0, zoom: 1 };

// ---------- Build the dots and lines ----------

function buildGraph() {
  const facts = allFacts.filter(f => !only.value || f.paper === only.value);
  dots = new Map();
  const pairs = new Map();
  const dot = name => {
    if (!dots.has(key(name))) {
      // Start on a spiral, so no two dots begin in the same place.
      const i = dots.size, r = 20 * Math.sqrt(i + 1);
      dots.set(key(name), { name, facts: [], papers: new Set(), near: new Set(), x: r * Math.cos(i * 2.4), y: r * Math.sin(i * 2.4) });
    }
    return dots.get(key(name));
  };
  for (const fact of facts) {
    const a = dot(fact.from), b = dot(fact.to);
    for (const d of new Set([a, b])) { d.facts.push(fact); d.papers.add(fact.paper); }
    if (a === b) continue;
    a.near.add(b);
    b.near.add(a);
    pairs.set([key(fact.from), key(fact.to)].sort().join("|"), { a, b });
  }
  lines = [...pairs.values()];
  for (let i = 0; i < 300; i++) settle(1 - i / 300);
}

function settle(strength) {
  // Dots push each other away, lines pull their two ends together, and everything drifts to the middle.
  const all = [...dots.values()];
  for (const d of all) { d.moveX = -d.x * 0.03; d.moveY = -d.y * 0.03; }
  for (let i = 0; i < all.length; i++) {
    for (let j = i + 1; j < all.length; j++) {
      const a = all[i], b = all[j], x = a.x - b.x, y = a.y - b.y, push = 900 / (x * x + y * y + 50);
      a.moveX += x * push; a.moveY += y * push;
      b.moveX -= x * push; b.moveY -= y * push;
    }
  }
  for (const { a, b } of lines) {
    const x = b.x - a.x, y = b.y - a.y, distance = Math.hypot(x, y) || 1;
    const pull = (distance - 60) / distance * 0.5 / Math.min(a.near.size, b.near.size);
    a.moveX += x * pull; a.moveY += y * pull;
    b.moveX -= x * pull; b.moveY -= y * pull;
  }
  for (const d of all) {
    if (d.held) continue;
    const far = Math.max(1, Math.hypot(d.moveX, d.moveY) / 30);   // no big jumps
    d.x += d.moveX / far * strength;
    d.y += d.moveY / far * strength;
  }
}

// ---------- Draw ----------

function drawGraph() {
  canvas.replaceChildren();
  const all = draw("g", { id: "all" }, canvas);
  for (const l of lines) l.item = draw("line", {}, all);
  for (const d of dots.values()) {
    d.size = 4 + Math.sqrt(d.near.size) * 2;
    d.isPaper = allFacts.some(f => key(f.paper) === key(d.name));
    d.item = draw("g", { class: d.isPaper ? "paper" : "" }, all);
    draw("circle", {}, d.item);
    draw("text", {}, d.item).textContent = short(d.name);
    d.item.dot = d;
  }
  moveDots();
  markPicked();
}

function moveDots() {
  for (const { a, b, item } of lines) {
    item.setAttribute("x1", a.x); item.setAttribute("y1", a.y);
    item.setAttribute("x2", b.x); item.setAttribute("y2", b.y);
  }
  for (const d of dots.values()) d.item.setAttribute("transform", `translate(${d.x} ${d.y})`);
}

function moveView() {
  document.getElementById("all")?.setAttribute("transform", `translate(${view.x} ${view.y}) scale(${view.zoom})`);
  // Names stay the same size on screen, and dots never get too small to click.
  // Dots with few links show their name only when there is room.
  for (const d of dots.values()) {
    const text = d.item.lastChild, size = d.size * Math.max(1, 1 / view.zoom);
    const shown = d === picked || picked?.near.has(d) || d.isPaper || dots.size < 60 || d.near.size * view.zoom >= 4;
    d.item.firstChild.setAttribute("r", size);
    text.style.display = shown ? "" : "none";
    text.style.fontSize = 13 / view.zoom + "px";
    text.style.strokeWidth = 4 / view.zoom;
    text.setAttribute("x", size + 4 / view.zoom);
    text.setAttribute("y", 4 / view.zoom);
  }
}

function fit() {
  if (!dots.size || !canvas.clientWidth) return;
  const all = [...dots.values()], xs = all.map(d => d.x), ys = all.map(d => d.y);
  const left = Math.min(...xs), right = Math.max(...xs), top = Math.min(...ys), bottom = Math.max(...ys);
  view.zoom = Math.min((canvas.clientWidth - 140) / (right - left || 1), (canvas.clientHeight - 80) / (bottom - top || 1), 2);
  view.x = canvas.clientWidth / 2 - (left + right) / 2 * view.zoom;
  view.y = canvas.clientHeight / 2 - (top + bottom) / 2 * view.zoom;
  moveView();
}

function zoom(times, x = canvas.clientWidth / 2, y = canvas.clientHeight / 2) {
  const next = Math.min(8, Math.max(0.1, view.zoom * times));
  view.x = x - (x - view.x) * next / view.zoom;   // the point under the mouse stays still
  view.y = y - (y - view.y) * next / view.zoom;
  view.zoom = next;
  moveView();
}

// ---------- Pick a name ----------

function markPicked() {
  for (const d of dots.values()) {
    d.item.classList.toggle("on", d === picked);
    d.item.classList.toggle("faded", !!picked && d !== picked && !picked.near.has(d));
  }
  for (const { a, b, item } of lines) item.setAttribute("class", a === picked || b === picked ? "on" : picked ? "faded" : "");
  moveView();
}

function pick(dot, centre = false) {
  picked = dot;
  find.value = dot ? dot.name : "";
  if (dot && centre) {
    view.x = canvas.clientWidth / 2 - dot.x * view.zoom;
    view.y = canvas.clientHeight / 2 - dot.y * view.zoom;
  }
  markPicked();
  details.replaceChildren();
  if (!dot) {
    write("h1", "Knowledge graph", details);
    write("p", allFacts.length ? `${dots.size} names and ${lines.length} links. Each link comes from a fact that Claude found in a paper.`
                               : "No facts yet. Add a paper on the left.", details);
    write("p", "Click a dot to see its facts. Drag a dot to move it, drag the background to move around, and scroll to zoom.", details);
    write("p", "Orange dots are your own papers. Bigger dots have more links.", details);
    return;
  }
  write("h1", dot.name.replaceAll("_", " "), details);
  write("p", `${dot.facts.length} facts from ${dot.papers.size} of your papers.`, details);
  for (const paper of [...dot.papers].sort()) {
    write("h2", paper.replaceAll("_", " "), details);
    const list = write("ul", "", details);
    for (const f of dot.facts.filter(f => f.paper === paper)) {
      const item = write("li", "", list);
      nameButton(f.from, dot, item);
      item.append(` ${f.relation} `);
      nameButton(f.to, dot, item);
      item.append(", ");
      pageLink(f.paper, f.page, `page ${f.page}`, item);
    }
  }
  details.scrollTop = 0;
}

function nameButton(name, dot, parent) {
  const shown = name.replaceAll("_", " ");
  if (key(name) === key(dot.name)) return parent.append(shown);
  write("button", shown, parent).onclick = () => pick(dots.get(key(name)), true);
}

// ---------- Mouse, touch and the two boxes ----------

let drag = null;
canvas.onpointerdown = event => {
  canvas.setPointerCapture(event.pointerId);
  drag = { dot: event.target.closest("g[class]")?.dot, x: event.clientX, y: event.clientY, moved: false };
};
canvas.onpointermove = event => {
  if (!drag) return;
  const x = event.clientX - drag.x, y = event.clientY - drag.y;
  if (!drag.moved && Math.hypot(x, y) < 4) return;   // a small shake is still a click
  Object.assign(drag, { x: event.clientX, y: event.clientY, moved: true });
  if (drag.dot) {
    drag.dot.held = true;
    drag.dot.x += x / view.zoom;
    drag.dot.y += y / view.zoom;
    settle(0.2);   // the neighbours follow
    moveDots();
  } else {
    view.x += x;
    view.y += y;
    moveView();
  }
};
canvas.onpointerup = canvas.onpointercancel = event => {
  if (drag?.dot) drag.dot.held = false;
  if (drag && !drag.moved && event.type === "pointerup") pick(drag.dot || null);
  drag = null;
};
canvas.addEventListener("wheel", event => {
  event.preventDefault();
  const box = canvas.getBoundingClientRect();
  zoom(Math.exp(-event.deltaY * (event.ctrlKey ? 0.01 : 0.002)), event.clientX - box.left, event.clientY - box.top);
}, { passive: false });

document.getElementById("closer").onclick = () => zoom(1.4);
document.getElementById("further").onclick = () => zoom(1 / 1.4);
document.getElementById("fit").onclick = fit;
find.onchange = () => {
  const typed = key(find.value);
  const match = dots.get(typed) || (typed && [...dots.values()].find(d => key(d.name).includes(typed)));
  pick(match || null, true);
};
only.onchange = () => showGraph();

function showGraph() {
  buildGraph();
  const names = document.getElementById("names");
  names.replaceChildren();
  for (const d of [...dots.values()].sort((a, b) => a.name.localeCompare(b.name))) write("option", d.name, names);
  picked = null;
  drawGraph();
  fit();
  pick(null);
}

document.getElementById("showgraph").onclick = async () => {
  show(graphView);
  const facts = await (await fetch("/graph")).json();
  if (dots.size && facts.length === allFacts.length) return;   // nothing new, so keep the view as it was
  allFacts = facts;
  const chosen = only.value;
  only.replaceChildren(new Option("All papers", ""), ...[...new Set(facts.map(f => f.paper))].sort().map(p => new Option(short(p), p)));
  only.value = chosen;
  showGraph();
};
