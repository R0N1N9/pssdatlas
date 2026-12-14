(function () {
  "use strict";
  const D = JSON.parse(document.getElementById("data").textContent);
  const G = D.graph, FAMILY = D.family;
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const root = document.documentElement;
  const plain = () => root.dataset.plain === "on";

  const node = Object.fromEntries(G.nodes.map((n) => [n.id, n]));
  const stmt = Object.fromEntries(G.statements.map((s) => [s.id, s]));
  const paper = Object.fromEntries(G.papers.map((p) => [p.id, p]));

  const TYPE = {
    outcome: ["Symptoms and outcomes", "Outcome"],
    class: ["Drug families", "Drug family"],
    drug: ["Drugs", "Drug"],
    molecule: ["Hormones and brain messengers", "Hormone or messenger"],
    target: ["Receptors and enzymes", "Receptor or enzyme"],
    signal: ["Safety reports", "Safety reports"],
  };
  const TYPE_ORDER = ["outcome", "class", "drug", "molecule", "target", "signal"];
  const REL = {
    improves: ["improves", "improves"], worsens: ["worsens", "worsens"],
    no_effect: ["no clear effect on", "no effect on"], persists_after: ["problem persists after stopping", "persists after discontinuation"],
    increases: ["raises", "increases"], decreases: ["lowers", "decreases"],
    binds: ["sticks to", "binds"], reports: ["FDA reports", "FAERS"],
  };
  const TIER = {
    rct: ["Randomised trial", "RCT"], trial: ["Clinical trial, not randomised", "Open trial"],
    observational: ["Observational study", "Observational"], case: ["Case report", "Case report"],
    animal: ["Animal study", "Animal"], review: ["Review article", "Review"],
    opinion: ["Commentary", "Commentary"], other: ["Other article", "Other"],
  };
  const CONTEXT = {
    persistent: ["Paper is about symptoms after stopping", "Persistent (post-discontinuation)"],
    related: ["Paper is about a related lasting syndrome", "Related persistent syndrome"],
    on_treatment: ["Paper is about people still on the drug", "On-treatment"],
  };
  const word = (pair) => pair[plain() ? 0 : 1];
  const relWord = (r) => word(REL[r] || [r, r]);
  const name = (id) => {
    const n = node[id];
    if (n.type === "target" && plain() && n.name) return n.name;
    return n.label;
  };

  const out = {}, inn = {};
  G.edges.forEach((e) => { (out[e.s] = out[e.s] || []).push(e); (inn[e.o] = inn[e.o] || []).push(e); });
  const weight = (id) => (out[id] || []).concat(inn[id] || []).reduce((t, e) => t + (e.kind === "text" ? e.statements.length : 0), 0);

  const state = { focus: null, edge: null, layers: { text: true, binding: true, reports: true }, expanded: {} };

  /* ---------- quote cards ---------- */
  function quoteHtml(s) {
    const spans = s.spans.slice().sort((a, b) => a[0] - b[0]);
    let html = "", at = 0;
    spans.forEach(([a, b]) => { if (a >= at) { html += esc(s.quote.slice(at, a)) + "<mark>" + esc(s.quote.slice(a, b)) + "</mark>"; at = b; } });
    return html + esc(s.quote.slice(at));
  }
  function statementCard(id) {
    const s = stmt[id], p = paper[s.paper];
    const authors = p.authors.length ? esc(p.authors[0]).replace(/\.$/, "") + (p.authors.length > 1 ? " et al. " : ". ") : "";
    return '<article class="card" style="--c:var(--' + s.relation + ')">' +
      '<p class="claim">' + esc(name(s.subject)) + " <em>" + esc(relWord(s.relation)) + "</em> " + esc(name(s.object)) + "</p>" +
      '<div class="chips"><span class="chip strong">' + esc(word(TIER[s.tier])) + "</span>" +
      '<span class="chip' + (s.context === "on_treatment" ? "" : " after") + '">' + esc(word(CONTEXT[s.context])) + "</span>" +
      (s.hedged ? '<span class="chip soft">' + (plain() ? "Worded as a possibility" : "Hedged") + "</span>" : "") + "</div>" +
      "<blockquote>“" + quoteHtml(s) + "”</blockquote>" +
      '<p class="src">' + authors + "<i>" + esc(p.journal || "") + "</i> " + esc(p.year || "") + ". " +
      '<a href="' + esc(p.url) + '" target="_blank" rel="noopener">Read the paper (' + esc(p.id.replace(":", " ")) + ")</a></p></article>";
  }
  function bindingCard(e) {
    const strength = e.pki >= 8 ? "tightly" : e.pki >= 7 ? "moderately" : "weakly";
    const pct = Math.max(4, Math.min(100, ((e.pki - 5) / 5) * 100));
    return '<article class="card"><p class="claim">' + esc(name(e.s)) + ' <em style="--c:var(--binds)">' + esc(relWord("binds")) + "</em> " + esc(name(e.o)) + "</p>" +
      '<p class="measure">' + (plain()
        ? "In lab tests this drug sticks " + strength + " to this site. Strength score <b>" + e.pki.toFixed(1) + "</b> out of about 10."
        : "Mean pK<sub>i</sub> <b>" + e.pki.toFixed(2) + "</b> across " + e.n + " measurement" + (e.n === 1 ? "" : "s") + ".") + "</p>" +
      '<div class="bar"><i style="width:' + pct + '%"></i></div><div class="scale"><span>5 weak</span><span>7</span><span>10 very tight</span></div>' +
      '<p class="src" style="margin-top:12px">Measured in a dish, not in people. ' + (e.url ? '<a href="' + esc(e.url) + '" target="_blank" rel="noopener">Source: ChEMBL</a>' : "Source: ChEMBL") + "</p></article>";
  }
  function reportsCard(e) {
    const pos = (v) => Math.max(0, Math.min(100, (Math.log10(Math.max(v, 0.1)) + 1) / 2.6 * 100));
    return '<article class="card"><p class="claim">' + esc(name(e.s)) + ': <em style="--c:var(--reports)">' + (plain() ? "sexual side-effect reports to the FDA" : "FAERS sexual-dysfunction composite") + "</em></p>" +
      '<p class="measure">' + (plain()
        ? "Sexual problems are reported about <b>" + e.ror.toFixed(1) + " times</b> " + (e.ror >= 1 ? "as" : "as") + " often with this drug as with all other drugs in the FDA database (" + e.count.toLocaleString() + " of " + e.total.toLocaleString() + " reports)."
        : "ROR <b>" + e.ror.toFixed(2) + "</b> (95% CI " + e.lo.toFixed(2) + " to " + e.hi.toFixed(2) + "); " + e.count.toLocaleString() + " / " + e.total.toLocaleString() + " reports.") +
      (e.control ? " This drug is a comparison drug, included to show what a normal level looks like." : "") + "</p>" +
      '<div class="ror"><span class="one" style="left:' + pos(1) + '%"></span><span class="ci" style="left:' + pos(e.lo) + "%;width:" + Math.max(0.6, pos(e.hi) - pos(e.lo)) + '%"></span><span class="pt" style="left:' + pos(e.ror) + '%"></span></div>' +
      '<div class="scale"><span>0.1</span><span>1 = same as other drugs</span><span>10</span><span>40</span></div>' +
      '<p class="src" style="margin-top:12px">Reports are voluntary and cannot show cause. <a href="' + esc(FAMILY.find((f) => f.id === "atlas").url) + '" target="_blank" rel="noopener">Full breakdown in PSSD Atlas</a></p></article>';
  }
  function edgeCards(e) {
    if (e.kind === "binding") return bindingCard(e);
    if (e.kind === "reports") return reportsCard(e);
    const rank = { rct: 0, trial: 1, observational: 2, case: 3, animal: 4, review: 5, opinion: 6, other: 7 };
    return e.statements.slice().sort((a, b) => (stmt[a].hedged - stmt[b].hedged) || (rank[stmt[a].tier] - rank[stmt[b].tier])).map(statementCard).join("");
  }

  /* ---------- map ---------- */
  function edgeColour(e) { return "var(--" + e.relation + ")"; }
  function edgeNote(e) {
    if (e.kind === "binding") return plain() ? "sticks to, strength " + e.pki.toFixed(1) : "pKi " + e.pki.toFixed(1);
    if (e.kind === "reports") return (plain() ? "reported " : "ROR ") + e.ror.toFixed(1) + (plain() ? "× as often" : "");
    const n = e.statements.length;
    return (e.mixed ? "mixed" : e.relation === "persists_after" ? "persists after stopping" : relWord(e.relation)) + " · " + n + (n === 1 ? " sentence" : " sentences");
  }
  function sortEdges(list) {
    return list.slice().sort((a, b) => {
      const k = { text: 0, reports: 1, binding: 2 };
      if (k[a.kind] !== k[b.kind]) return k[a.kind] - k[b.kind];
      if (a.kind === "text") return b.statements.length - a.statements.length;
      if (a.kind === "binding") return b.pki - a.pki;
      return b.ror - a.ror;
    });
  }
  function column(el, edges, side) {
    const visible = sortEdges(edges.filter((e) => state.layers[e.kind]));
    if (!visible.length) {
      el.innerHTML = '<p class="empty">' + (side === "in" ? "Nothing in this set of papers acts on it." : "No recorded effects in this set of papers.") + "</p>";
      return;
    }
    const groups = {};
    visible.forEach((e) => { const t = node[side === "in" ? e.s : e.o].type; (groups[t] = groups[t] || []).push(e); });
    let html = "";
    TYPE_ORDER.filter((t) => groups[t]).forEach((t) => {
      const key = side + t, all = groups[t], cap = state.expanded[key] ? all.length : 9;
      html += "<h3>" + TYPE[t][0] + "</h3>";
      all.slice(0, cap).forEach((e) => {
        const other = side === "in" ? e.s : e.o;
        html += '<button class="nb" data-edge="' + esc(e.id) + '" aria-pressed="' + (state.edge === e.id) + '" style="--c:' + edgeColour(e) + '"><b>' + esc(name(other)) + "</b><span>" + esc(edgeNote(e)) + "</span></button>";
      });
      if (all.length > cap) html += '<button class="more" data-more="' + key + '">Show ' + (all.length - cap) + " more</button>";
    });
    el.innerHTML = html;
  }
  function drawWires() {
    const stage = $("stage"), svg = $("wires"), box = stage.getBoundingClientRect(), f = $("focusCard").getBoundingClientRect();
    let paths = "";
    stage.querySelectorAll(".nb").forEach((b) => {
      const r = b.getBoundingClientRect(), e = edgeById[b.dataset.edge], incoming = b.closest(".col").classList.contains("in");
      const x1 = (incoming ? r.right : r.left) - box.left, y1 = r.top + r.height / 2 - box.top;
      const x2 = (incoming ? f.left : f.right) - box.left, y2 = Math.max(f.top + 12, Math.min(f.bottom - 12, r.top + r.height / 2)) - box.top;
      const mid = (x1 + x2) / 2;
      const w = e.kind === "text" ? Math.min(5, 1.4 + e.statements.length * 0.6) : 1.3;
      const dash = e.kind === "binding" ? ' stroke-dasharray="5 5"' : e.kind === "reports" ? ' stroke-dasharray="1.5 5"' : "";
      const cls = state.edge ? (state.edge === e.id ? "on" : "dim") : "";
      paths += '<path class="' + cls + '" d="M' + x1 + " " + y1 + " C" + mid + " " + y1 + "," + mid + " " + y2 + "," + x2 + " " + y2 + '" stroke="' + edgeColour(e) + '" stroke-width="' + w + '"' + dash + "/>";
    });
    svg.innerHTML = paths;
  }
  const edgeById = Object.fromEntries(G.edges.map((e) => [e.id, e]));

  function renderMap() {
    const n = node[state.focus];
    $("focusCard").innerHTML = "<small>" + TYPE[n.type][1] + "</small><b>" + esc(name(n.id)) + "</b>";
    const has = (list) => (list || []).some((e) => state.layers[e.kind]);
    $("stage").className = "stage" + (!has(inn[n.id]) && has(out[n.id]) ? " no-in" : "") + (!has(out[n.id]) && has(inn[n.id]) ? " no-out" : "");
    column($("colIn"), inn[n.id] || [], "in");
    column($("colOut"), out[n.id] || [], "out");
    const used = new Set((inn[n.id] || []).concat(out[n.id] || []).filter((e) => state.layers[e.kind]).map((e) => e.relation));
    $("legend").innerHTML = Object.keys(REL).filter((r) => used.has(r)).map((r) => '<span style="--c:var(--' + r + ')"><i></i>' + esc(relWord(r)) + "</span>").join("");
    requestAnimationFrame(drawWires);
  }

  /* ---------- reading panel ---------- */
  function renderRead() {
    const n = node[state.focus], el = $("read");
    if (state.edge) {
      const e = edgeById[state.edge], other = e.s === n.id ? e.o : e.s;
      el.innerHTML = '<header><button class="back" data-clear>Back to everything about ' + esc(name(n.id)) + "</button>" +
        "<h2>" + esc(name(e.s)) + " and " + esc(name(e.o)) + "</h2>" +
        "<p>" + (e.kind === "text" ? e.statements.length + (e.statements.length === 1 ? " sentence" : " sentences") + " from " + e.papers + (e.papers === 1 ? " paper" : " papers") + ". Strongest study type first." : e.kind === "binding" ? "A lab measurement, not a clinical finding." : "A pattern in voluntary safety reports.") + "</p>" +
        '<div class="links"><a href="#" data-go="' + esc(other) + '">Make ' + esc(name(other)) + " the centre</a></div></header>" +
        '<div class="cards">' + edgeCards(e) + "</div>";
      return;
    }
    const mine = G.statements.filter((s) => s.subject === n.id || s.object === n.id);
    const links = [];
    if (n.url) links.push('<a href="' + esc(n.url) + '" target="_blank" rel="noopener">' + (n.type === "target" ? "Open Targets record" : "ChEMBL record") + "</a>");
    if (n.atlas_papers) links.push('<a href="' + esc(FAMILY.find((f) => f.id === "atlas").url) + '" target="_blank" rel="noopener">' + n.atlas_papers + " papers mention it in PSSD Atlas</a>");
    const rank = { rct: 0, trial: 1, observational: 2, case: 3, animal: 4, review: 5, opinion: 6, other: 7 };
    mine.sort((a, b) => (a.hedged - b.hedged) || (rank[a.tier] - rank[b.tier]));
    el.innerHTML = "<header><h2>" + esc(name(n.id)) + "</h2>" +
      "<p>" + esc(n.plain || (n.group ? n.group : TYPE[n.type][1])) + (n.type === "target" && plain() ? " Scientific name: " + esc(n.label) + "." : "") + "</p>" +
      (links.length ? '<div class="links">' + links.join("") + "</div>" : "") + "</header>" +
      '<div class="cards">' + (mine.length
        ? '<p class="hint">' + mine.length + (mine.length === 1 ? " sentence mentions" : " sentences mention") + " it. Choose a line on the map to narrow down.</p>" +
          mine.slice(0, state.allCards ? mine.length : 6).map((s) => statementCard(s.id)).join("") +
          (mine.length > 6 && !state.allCards ? '<button class="more" data-allcards>Show all ' + mine.length + " sentences</button>" : "")
        : '<p class="hint">No sentence in this set of papers makes a direct statement about ' + esc(name(n.id)) + ". Choose a dashed or dotted line on the map to see lab and safety-report data.</p>") + "</div>";
  }

  /* ---------- browse list and search ---------- */
  function renderBrowse() {
    const q = $("filter").value.trim().toLowerCase();
    let html = "";
    TYPE_ORDER.forEach((t) => {
      const items = G.nodes.filter((n) => n.type === t && (!q || (n.label + " " + (n.name || "") + " " + n.plain).toLowerCase().includes(q)))
        .sort((a, b) => weight(b.id) - weight(a.id) || a.label.localeCompare(b.label));
      if (!items.length) return;
      html += "<h3>" + TYPE[t][0] + "</h3>" + items.map((n) => {
        const w = weight(n.id);
        return '<button data-go="' + esc(n.id) + '"' + (n.id === state.focus ? ' aria-current="true"' : "") + "><span>" + esc(name(n.id)) + "</span>" + (w ? "<small>" + w + "</small>" : "") + "</button>";
      }).join("");
    });
    $("browse").innerHTML = html || '<p class="hint" style="padding:8px">Nothing matches. Try a drug name such as sertraline.</p>';
  }
  function suggest() {
    const q = $("ask").value.trim().toLowerCase(), box = $("suggest");
    if (!q) { box.hidden = true; return; }
    const hits = G.nodes.filter((n) => (n.label + " " + (n.name || "") + " " + n.plain + " " + n.group).toLowerCase().includes(q))
      .sort((a, b) => (b.label.toLowerCase().startsWith(q) - a.label.toLowerCase().startsWith(q)) || weight(b.id) - weight(a.id)).slice(0, 8);
    box.innerHTML = hits.length
      ? hits.map((n, i) => '<button role="option" class="' + (i ? "" : "on") + '" data-go="' + esc(n.id) + '"><span>' + esc(name(n.id)) + (n.type === "target" && plain() ? " (" + esc(n.label) + ")" : "") + "</span><small>" + TYPE[n.type][1] + "</small></button>").join("")
      : '<p class="none">Not in this graph. It covers ' + G.nodes.length + " drugs, symptoms, hormones and receptors; try the list below.</p>";
    box.hidden = false;
  }

  /* ---------- lower sections ---------- */
  function renderConflicts() {
    $("conflicts").innerHTML = G.conflicts.map((c) =>
      '<div class="pair"><header><h3>' + esc(name(c.s)) + " and " + esc(name(c.o)) + '</h3><button data-go="' + esc(c.s) + '" data-edge="' + esc(c.s + ">" + c.o) + '">See all ' + (c.count_a + c.count_b) + " sentences on the map</button></header>" +
      '<div class="side">' + statementCard(c.a) + '</div><div class="side">' + statementCard(c.b) + "</div></div>").join("") ||
      '<p class="intro">No opposing sentences in the current set of papers.</p>';
  }
  function gapRows(kind) {
    return G.gaps.filter((g) => g.kind === kind).map((g) =>
      '<button data-go="' + esc(g.s) + '" data-edge="' + esc(g.s + ">" + g.o) + '"><span>' + esc(name(g.s)) + " and " + esc(name(g.o)) + "</span><small>" + g.statements.length + (g.statements.length === 1 ? " sentence" : " sentences") + "</small></button>").join("");
  }
  function renderLower() {
    renderConflicts();
    $("gapAfter").innerHTML = gapRows("never_after_stopping");
    $("gapHuman").innerHTML = gapRows("not_shown_in_people");
    const L = G.ledger, pct = L.gold_checked ? Math.round((L.gold_correct / L.gold_checked) * 100) : null;
    $("ledger").innerHTML =
      "<div><b>" + L.papers + "</b><h3>citations re-checked</h3><p>Every paper was fetched again from PubMed or Europe PMC and its title compared. " + L.rejected + " failed.</p></div>" +
      "<div><b>" + L.verified + "</b><h3>abstracts matched</h3><p>Only these can be quoted. The other " + L.title_only + " are real papers with no abstract to compare, so they are never quoted.</p></div>" +
      "<div><b>" + L.statements + "</b><h3>exact sentences kept</h3><p>From " + L.papers_quoted + " papers. Each is a word-for-word piece of the abstract that PubMed serves. " + (L.statements_read - L.statements) + " more were read and then removed because the hand check found the label wrong.</p></div>" +
      "<div><b>" + (pct == null ? "n/a" : L.gold_correct + "<small> of " + L.gold_checked + "</small>") + "</b><h3>labels read correctly</h3><p>" + (pct == null ? "Not yet hand-checked." : "About " + pct + "% on a hand check of every sentence, done by the AI assistant that wrote the reader, not by a clinician.") + "</p></div>";
    $("fam").innerHTML = FAMILY.map((f) => '<a href="' + esc(f.url) + '"' + (f.id === "genesislab" ? ' aria-current="page"' : ' target="_blank" rel="noopener"') + "><b>" + esc(f.name) + "</b><span>" + esc(f.role) + "</span></a>").join("");
    $("stamp").textContent = "Papers from the PSSD Atlas snapshot of " + G.generated + ". Citations last re-checked " + L.last_checked + ". " + L.trials + " registered trials and " + L.fda_reports.toLocaleString() + " FDA reports are summarised in PSSD Atlas.";
  }

  /* ---------- state ---------- */
  function go(id, edge, scroll) {
    if (!node[id]) return;
    state.focus = id; state.edge = edge && edgeById[edge] ? edge : null; state.expanded = {}; state.allCards = false;
    history.replaceState(null, "", "#" + encodeURIComponent(id));
    renderBrowse(); renderMap(); renderRead();
    if (scroll) $("explore").scrollIntoView({ block: "start" });
  }
  function renderAll() { renderBrowse(); renderMap(); renderRead(); renderLower(); }

  document.addEventListener("click", (ev) => {
    const t = ev.target.closest("[data-go],[data-edge],[data-more],[data-clear],[data-layer],[data-allcards]");
    if (!t) { if (!ev.target.closest(".ask")) $("suggest").hidden = true; return; }
    if (t.dataset.layer) {
      state.layers[t.dataset.layer] = !state.layers[t.dataset.layer];
      t.setAttribute("aria-pressed", state.layers[t.dataset.layer]);
      if (state.edge && !state.layers[edgeById[state.edge].kind]) state.edge = null;
      renderMap(); renderRead(); return;
    }
    if ("allcards" in t.dataset) { state.allCards = true; renderRead(); return; }
    if (t.dataset.more) { state.expanded[t.dataset.more] = true; renderMap(); return; }
    if ("clear" in t.dataset) { state.edge = null; renderMap(); renderRead(); return; }
    if (t.dataset.go) {
      ev.preventDefault();
      $("suggest").hidden = true; $("ask").value = "";
      go(t.dataset.go, t.dataset.edge, !t.closest(".frame"));
      return;
    }
    if (t.dataset.edge) { state.edge = state.edge === t.dataset.edge ? null : t.dataset.edge; renderMap(); renderRead(); }
  });
  $("ask").addEventListener("input", suggest);
  $("ask").addEventListener("keydown", (ev) => {
    const first = $("suggest").querySelector("button");
    if (ev.key === "Enter" && first && !$("suggest").hidden) first.click();
    if (ev.key === "Escape") $("suggest").hidden = true;
  });
  $("filter").addEventListener("input", renderBrowse);
  window.addEventListener("resize", drawWires);
  window.addEventListener("scroll", drawWires, { passive: true });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(drawWires);

  $("plainToggle").addEventListener("click", () => {
    root.dataset.plain = plain() ? "off" : "on";
    $("plainToggle").setAttribute("aria-pressed", plain());
    try { localStorage.setItem("gl-plain", root.dataset.plain); } catch (e) {}
    renderAll();
  });
  $("themeToggle").addEventListener("click", () => {
    const light = root.dataset.theme !== "light";
    if (light) root.dataset.theme = "light"; else delete root.dataset.theme;
    $("themeToggle").textContent = light ? "Dark" : "Light";
    try { localStorage.setItem("gl-theme", light ? "light" : "dark"); } catch (e) {}
    requestAnimationFrame(drawWires);
  });
  try {
    if (localStorage.getItem("gl-plain") === "off") { root.dataset.plain = "off"; $("plainToggle").setAttribute("aria-pressed", "false"); }
    if (localStorage.getItem("gl-theme") === "light") { root.dataset.theme = "light"; $("themeToggle").textContent = "Dark"; }
  } catch (e) {}

  function download(file, text, mime) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], { type: mime })); a.download = file;
    document.body.appendChild(a); a.click(); a.remove();
  }
  $("getJson").addEventListener("click", () => download("genesislab-graph.json", JSON.stringify(G, null, 1), "application/json"));
  $("getCsv").addEventListener("click", () => {
    const q = (v) => '"' + String(v == null ? "" : v).replace(/"/g, '""') + '"';
    const rows = [["subject", "relation", "object", "hedged", "study_design", "context", "paper", "year", "url", "quote"]].concat(
      G.statements.map((s) => [node[s.subject].label, s.relation, node[s.object].label, s.hedged ? 1 : 0, s.tier, s.context, s.paper, paper[s.paper].year, paper[s.paper].url, s.quote]));
    download("genesislab-statements.csv", rows.map((r) => r.map(q).join(",")).join("\n"), "text/csv");
  });

  $("familyNav").innerHTML = FAMILY.map((f) => '<a href="' + esc(f.url) + '"' + (f.id === "genesislab" ? ' aria-current="page"' : "") + ">" + esc(f.name) + "</a>").join("");
  $("starts").insertAdjacentHTML("beforeend", D.starts.slice(1).filter((id) => node[id]).map((id) => '<button data-go="' + esc(id) + '">' + esc(name(id)) + "</button>").join(""));

  (function specimen() {
    const rank = { case: 0, observational: 1, rct: 2, trial: 3 };
    const pick = G.statements.filter((s) => s.relation === "persists_after" && !s.hedged && s.tier in rank && s.quote.length < 230)
      .sort((a, b) => (a.context !== "persistent") - (b.context !== "persistent") || rank[a.tier] - rank[b.tier] || a.quote.length - b.quote.length)[0] || G.statements[0];
    if (!pick) return;
    const p = paper[pick.paper];
    $("specimen").innerHTML = "<figcaption>One of " + G.statements.length + " sentences in the graph, exactly as published</figcaption>" +
      "<blockquote>“" + quoteHtml(pick) + "”</blockquote>" +
      '<p class="reads">Read as: ' + esc(name(pick.subject)) + ", <em>" + esc(relWord(pick.relation)) + "</em>, " + esc(name(pick.object).toLowerCase()) + ".</p>" +
      '<p class="src">' + esc(word(TIER[pick.tier])) + ", <i>" + esc(p.journal || "") + "</i> " + esc(p.year) + '. <a href="' + esc(p.url) + '" target="_blank" rel="noopener">Read the paper</a></p>';
  })();

  const fromHash = decodeURIComponent(location.hash.slice(1));
  state.focus = node[fromHash] ? fromHash : D.starts.find((id) => node[id]) || G.nodes[0].id;
  renderAll();
})();
