"use strict";
// rnakf web UI. All drawing is computed from the API result; nothing is invented client-side.
const $ = (id) => document.getElementById(id);
const NS = "http://www.w3.org/2000/svg";
const NT_COL = { A: "#5aa469", C: "#4a7fc1", G: "#d4a017", U: "#c8553d" };
const EXAMPLE = ">example_hairpins\nGGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACCACUUCGGUCUCGGGACCAAGAAAUCCCGGCUC";

let results = [], cur = null, view = null, selNt = null;

function el(tag, attrs = {}, parent = null) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (parent) parent.appendChild(e);
  return e;
}
function esc(s) { return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }
function css(v) { return getComputedStyle(document.documentElement).getPropertyValue(v).trim(); }
function pairTable(db) {
  const pt = new Array(db.length + 1).fill(0), st = [];
  for (let i = 0; i < db.length; i++) {
    if (db[i] === "(") st.push(i + 1);
    else if (db[i] === ")") { const j = st.pop(); pt[i + 1] = j; pt[j] = i + 1; }
  }
  return pt;
}
// viridis-like ramp, 0..1
function ramp(t) {
  const stops = [[68, 1, 84], [59, 82, 139], [33, 145, 140], [94, 201, 98], [253, 231, 37]];
  t = Math.max(0, Math.min(1, t)) * (stops.length - 1);
  const i = Math.min(stops.length - 2, Math.floor(t)), f = t - i, a = stops[i], b = stops[i + 1];
  return `rgb(${a.map((x, k) => Math.round(x + (b[k] - x) * f)).join(",")})`;
}
// dark text on light fills, white text on dark fills (WCAG-style relative luminance)
function textOn(fill) {
  const m = /rgb\((\d+),(\d+),(\d+)\)/.exec(fill) || /#(..)(..)(..)/.exec(fill);
  if (!m) return "#fff";
  const v = m.slice(1, 4).map((x) => (fill.startsWith("#") ? parseInt(x, 16) : +x) / 255).map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2] > 0.35 ? "#111" : "#fff";
}
function inIntervals(pos, iv) { return (iv || []).some(([a, b]) => pos >= a && pos <= b); }

// ---------- init ----------
async function init() {
  try {
    const v = await (await fetch("/api/version")).json();
    $("ver").textContent = `rnakf ${v.rnakf} · model ${v.model_version} · ViennaRNA ${v.ViennaRNA} · max ${v.max_length} nt`;
    const modes = await (await fetch("/api/modes")).json();
    for (const m of modes.filter((m) => m.available)) {
      const o = document.createElement("option"); o.value = m.id; o.textContent = m.label; $("mode").appendChild(o);
      if (m.validation_note) $("kinnote").textContent = "⚠ " + m.validation_note;
    }
  } catch (e) { $("err").textContent = "Cannot reach the rnakf server: " + e; }
  modeHint();
  $("mode").onchange = modeHint;
  $("example").onclick = () => { $("seq").value = EXAMPLE; };
  $("fasta").onchange = async (ev) => { const f = ev.target.files[0]; if (f) $("seq").value = await f.text(); };
  $("run").onclick = run;
  $("rec").onchange = () => show(results[+$("rec").value]);
  document.querySelectorAll(".tabs button").forEach((b) => { b.setAttribute("role", "tab"); b.onclick = () => tab(b.dataset.tab); });
  ["showstruct", "colour"].forEach((id) => ($(id).onchange = drawStructure));
  $("hl").oninput = drawStructure;
  $("fit").onclick = () => { view = null; drawStructure(); };
  $("svgdl").onclick = () => saveSVG($("svg"), "structure");
  $("pngdl").onclick = () => savePNG($("svg"), "structure");
  $("msvg").onclick = () => saveSVG($("mountain"), "mountain");
  $("mpng").onclick = () => savePNG($("mountain"), "mountain");
  document.querySelectorAll(".exports button").forEach((b) => (b.onclick = () => exportFmt(b.dataset.fmt)));
  setupPanZoom();
  const q = new URLSearchParams(location.search);
  if (q.has("kresult") && window.showKineticResult) {
    const src = q.get("kresult");
    if (/^\/static\/demo\/[\w.-]+\.json$/.test(src)) window.showKineticResult(await (await fetch(src)).json());
    return;
  }
  if (q.has("kdemo")) {
    $("seq").value = EXAMPLE + EXAMPLE.split(String.fromCharCode(10))[1]; $("mode").value = "kinetic_scenario"; modeHint();
    $("kintrons").value = "60-130"; $("kthalf").value = "0.2"; $("kdraws").value = "1"; $("krate").value = "1.0";
    await run(); return;
  }
  if (q.has("demo")) { $("seq").value = EXAMPLE; if (q.get("introns")) $("introns").value = q.get("introns"); await run(); if (q.get("tab")) tab(q.get("tab")); }
}
function modeHint() {
  const m = $("mode").value;
  $("kinopts").hidden = m !== "kinetic_scenario";
  if (m === "kinetic_scenario") {
    $("modehint").textContent = "Simulates folding while the RNA is transcribed and introns are removed. Output is a simulated trajectory, labelled as such.";
    return;
  }
  $("modehint").textContent = m === "constrained"
    ? "Folds with Deigan et al. (2009) SHAPE pseudo-energies (m 1.8, b -0.6). Supply normalised SHAPE reactivities (~0-2 scale). DMS is not modelled separately. This mode has not been benchmarked in rnakf."
    : "Equilibrium ensemble from sequence and Turner 2004 energies only. No kinetic or experimental information is used.";
  if (m === "constrained") $("reacbox").open = true;
}
function tab(name) {
  document.querySelectorAll(".tabs button").forEach((b) => b.classList.toggle("on", b.dataset.tab === name));
  document.querySelectorAll(".tab").forEach((t) => (t.hidden = t.id !== "tab-" + name));
  if (name === "mountain") drawMountain();
  if (name === "dotplot") drawDot();
  if (name === "nts") drawNt();
}

// ---------- run ----------
async function run() {
  $("err").textContent = "";
  if ($("mode").value === "kinetic_scenario" && window.runKinetic) return window.runKinetic();
  const body = {
    sequence: $("seq").value, mode: $("mode").value, temperature: +$("temp").value, n_samples: +$("nsamp").value,
    seed: +$("seed").value, max_clusters: +$("maxk").value,
    reactivities: $("reac").value || null, reactivity_source: $("reacsrc").value || null,
    exons: $("exons").value || null, introns: $("introns").value || null,
    polymerase_footprint_nt: +$("footprint").value || 0,
    loop_loop: $("looploop").checked,
  };
  document.body.classList.add("busy"); $("run").textContent = "Predicting…";
  try {
    const r = await fetch("/api/predict", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const j = await r.json();
    if (!r.ok) throw new Error(typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail, null, 1));
    results = j.results;
    $("rec").innerHTML = results.map((x, i) => `<option value="${i}">${esc(x.input.name)} (${x.input.length} nt)</option>`).join("");
    $("rec").parentElement.hidden = results.length < 2;
    show(results[0]);
  } catch (e) { $("err").textContent = String(e.message || e); }
  finally { document.body.classList.remove("busy"); $("run").textContent = "Predict"; }
}

function structOptions() {
  const o = [["mfe", `MFE (${cur.mfe.energy} kcal/mol)`], ["mea", "MEA"], ["centroid", "Ensemble centroid"]];
  cur.alternatives.clusters.forEach((a) => o.push(["alt" + a.rank, `Alternative ${a.rank} centroid (${(a.cluster_fraction * 100).toFixed(1)}% of samples)`]));
  return o;
}
function currentStruct() {
  const k = $("showstruct").value || "mfe";
  if (k === "mfe") return { db: cur.mfe.structure, layout: cur.layout.mfe, label: "MFE" };
  if (k === "mea") return { db: cur.mea.structure, layout: cur.layout.mea, label: "MEA" };
  if (k === "centroid") return { db: cur.centroid.structure, layout: cur.layout.centroid, label: "Centroid" };
  const a = cur.alternatives.clusters.find((x) => "alt" + x.rank === k);
  return { db: a.structure, layout: a.layout, label: "Alternative " + a.rank };
}

function show(r) {
  cur = r; view = null; selNt = null;
  $("empty").hidden = true; $("res").hidden = false; $("kres").hidden = true;
  $("evidence").innerHTML = `<b>Evidence class:</b> ${esc(r.evidence_class)}<br><b>Ensemble type:</b> ${esc(r.ensemble_type)}`;
  const k = (t, v) => `<span class="k">${t} <b>${v}</b></span>`;
  $("summary").innerHTML = k("Length", r.input.length + " nt") + k("MFE", r.mfe.energy + " kcal/mol")
    + k("Ensemble ΔG", r.ensemble.free_energy + " kcal/mol") + k("P(MFE)", r.mfe.probability.toExponential(2))
    + k("Ensemble diversity", r.ensemble.mean_bp_distance + " bp") + k("Alternative clusters", r.alternatives.clusters.length);
  $("warnings").innerHTML = r.run.warnings.map((w) => `<div class="warn">⚠ ${esc(w)}</div>`).join("");
  $("showstruct").innerHTML = structOptions().map(([v, l]) => `<option value="${v}">${esc(l)}</option>`).join("");
  $("colour").value = r.input.reactivities ? "reac" : "paired";
  buildSeqNav(); drawStructure(); drawAlternatives(); buildMountainToggles();
  $("runinfo").textContent = JSON.stringify({ run: r.run, input: { ...r.input, reactivities: r.input.reactivities ? `[${r.input.reactivities.length} values]` : null } }, null, 1);
  const active = document.querySelector(".tabs button.on").dataset.tab; tab(active);
}

// ---------- structure viewer ----------
async function layoutFor(s) {
  if (s.layout) return s.layout;
  // MEA / centroid layouts are not precomputed: fall back to the matching alternative or MFE if identical
  for (const a of cur.alternatives.clusters) if (a.structure === s.db) return a.layout;
  if (s.db === cur.mfe.structure) return cur.layout.mfe;
  return null;
}
function circleLayout(n) {
  const R = Math.max(40, n * 2.2);
  return Array.from({ length: n }, (_, i) => [R * Math.cos((2 * Math.PI * i) / n), R * Math.sin((2 * Math.PI * i) / n)]);
}
function ntColour(i) {
  const mode = $("colour").value, pos = i + 1;
  const fp = (cur.run && cur.run.polymerase_footprint_nt) || 0;
  if (fp && pos > cur.input.length - fp) return "#d0d0d0";  // inside RNA polymerase (not foldable)
  if (mode === "paired") return ramp(cur.per_nucleotide.paired_probability[i]);
  if (mode === "looploop") {
    const u = cur.loop_loop && cur.loop_loop.unpaired_probability_with_loop_loop;
    return u ? ramp(1 - u[i]) : "#bbb";
  }
  if (mode === "calibrated") {
    const c = cur.per_nucleotide.paired_probability_calibrated_bpRNA;
    return c ? ramp(c[i]) : "#bbb";
  }
  if (mode === "entropy") { const m = Math.max(1e-9, ...cur.per_nucleotide.positional_entropy_bits); return ramp(cur.per_nucleotide.positional_entropy_bits[i] / m); }
  if (mode === "arch") return inIntervals(pos, cur.input.introns) ? css("--intron") : inIntervals(pos, cur.input.exons) ? css("--exon") : "#aaa";
  if (mode === "reac") {
    const r = cur.input.reactivities; if (!r || r[i] === null) return "#bbb";
    return ramp(Math.min(1, Math.max(0, r[i]) / 1.5));
  }
  return NT_COL[cur.input.sequence[i]] || "#999";
}
function legend() {
  const mode = $("colour").value, bar = `<span class="bar" style="background:linear-gradient(90deg,${[0, .25, .5, .75, 1].map(ramp).join(",")})"></span>`;
  const L = {
    paired: `Equilibrium pairing probability under the energy model (not a probability of correctness) 0 ${bar} 1`,
    calibrated: `${esc(cur.run.calibration_view || "calibration map unavailable")} 0 ${bar} 1`,
    looploop: `Pairing probability including crossing (loop–loop) helices, approximate two-level model 0 ${bar} 1`,
    entropy: `Positional entropy (predicted, scaled to max) low ${bar} high`,
    arch: `<span style="color:${css("--exon")}">■ exon</span> <span style="color:${css("--intron")}">■ intron</span> ■ unannotated (user-supplied annotation)`,
    reac: cur.input.reactivities ? `Input reactivity (MEASURED, user supplied) 0 ${bar} ≥1.5 · grey = missing` : "No reactivities supplied",
    none: Object.entries(NT_COL).map(([k, c]) => `<span style="color:${c}">● ${k}</span>`).join(" "),
  };
  const fp = (cur.run && cur.run.polymerase_footprint_nt) || 0;
  $("legend").innerHTML = L[mode] + ` · <span>— predicted base pair</span> · <span style="color:#6b4fa3">- - loop–loop helix (approx.)</span>` + (fp ? ` · <span style="color:#999">● last ${fp} nt inside RNA polymerase (assumed, not foldable)</span>` : "");
}
async function drawStructure() {
  if (!cur) return;
  const s = currentStruct(), svg = $("svg"), n = cur.input.length;
  let pts = await layoutFor(s), approx = false;
  if (!pts) { pts = circleLayout(n); approx = true; }
  svg.innerHTML = "";
  const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
  const pad = 20, x0 = Math.min(...xs) - pad, y0 = Math.min(...ys) - pad, w = Math.max(...xs) - x0 + pad, h = Math.max(...ys) - y0 + pad;
  if (!view) view = { x: x0, y: y0, w, h };
  svg.setAttribute("viewBox", `${view.x} ${view.y} ${view.w} ${view.h}`);
  el("rect", { x: x0 - 1e4, y: y0 - 1e4, width: w + 2e4, height: h + 2e4, fill: css("--bg") || "#fff" }, svg);
  const g = el("g", {}, svg);
  const hl = parseRange($("hl").value);
  // backbone, coloured by architecture when annotated
  for (let i = 0; i < n - 1; i++) {
    const col = inIntervals(i + 1, cur.input.introns) ? css("--intron") : inIntervals(i + 1, cur.input.exons) ? css("--exon") : css("--pair");
    el("line", { x1: pts[i][0], y1: pts[i][1], x2: pts[i + 1][0], y2: pts[i + 1][1], stroke: col, "stroke-width": cur.input.introns.length || cur.input.exons.length ? 3 : 1.5 }, g);
  }
  const pt = pairTable(s.db);
  for (let i = 1; i <= n; i++) if (pt[i] > i) {
    const a = pts[i - 1], b = pts[pt[i] - 1];
    el("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke: css("--ink"), "stroke-width": 1.4, opacity: 0.7 }, g);
  }
  // predicted loop-loop (crossing) helices: dashed, opacity = probability (shown when >= 0.1)
  const fpN = (cur.run && cur.run.polymerase_footprint_nt) || 0;
  for (const h of (cur.loop_loop && cur.loop_loop.top_crossing_helices) || []) {
    if (h.probability < 0.1) continue;
    const fits = h.pairs.every(([a, b]) => pt[a] === 0 && pt[b] === 0 && b <= n - fpN);
    if (!fits) continue;  // only draw loop-loop helices that are compatible with the structure shown
    for (const [a, b] of h.pairs) {
      if (a > n || b > n) continue;
      el("line", { x1: pts[a - 1][0], y1: pts[a - 1][1], x2: pts[b - 1][0], y2: pts[b - 1][1], stroke: "#6b4fa3",
        "stroke-width": 1.6, "stroke-dasharray": "3 2", opacity: Math.max(0.25, h.probability) }, g);
    }
  }
  // splice-site markers
  for (const ss of cur.splice_sites || []) {
    const p = pts[ss.position - 1];
    el("path", { d: `M${p[0]},${p[1] - 11} l-5,-9 h10 z`, fill: css("--intron") }, g);
    const t = el("text", { x: p[0], y: p[1] - 22, "font-size": 8, "text-anchor": "middle", fill: css("--intron") }, g); t.textContent = ss.site;
  }
  const showLabels = view.w / n < 8 || n <= 150;
  for (let i = 0; i < n; i++) {
    const [x, y] = pts[i], inHl = hl && i + 1 >= hl[0] && i + 1 <= hl[1];
    const c = el("circle", { cx: x, cy: y, r: 5.2, fill: ntColour(i), stroke: inHl || selNt === i + 1 || (selNt && pt[selNt] === i + 1) ? css("--accent") : "none", "stroke-width": 2.5, "data-i": i + 1 }, g);
    c.style.cursor = "pointer";
    c.addEventListener("click", (ev) => { ev.stopPropagation(); selectNt(i + 1); });
    const title = el("title", {}, c);
    title.textContent = `${cur.input.sequence[i]}${i + 1}  paired p=${cur.per_nucleotide.paired_probability[i]}  entropy=${cur.per_nucleotide.positional_entropy_bits[i]}` + (pt[i + 1] ? `  pairs with ${pt[i + 1]}` : "");
    if (showLabels) {
      const t = el("text", { x, y: y + 2.6, "font-size": 7, "text-anchor": "middle", fill: textOn(ntColour(i)), "pointer-events": "none", "font-family": "sans-serif", "font-weight": 700 }, g);
      t.textContent = cur.input.sequence[i];
    }
    if ((i + 1) % 10 === 0 || i === 0) {
      const t = el("text", { x: x + 7, y: y - 6, "font-size": 6.5, fill: css("--muted"), "pointer-events": "none" }, g); t.textContent = i + 1;
    }
  }
  if (approx) { const t = el("text", { x: x0 + 5, y: y0 + 12, "font-size": 10, fill: css("--warn") }, svg); t.textContent = "Circular layout (no planar layout precomputed for this structure)"; }
  legend();
  $("dbline").textContent = `${s.label}: ${s.db}`;
  updateSeqNav(pt, hl);
}
function parseRange(t) { const m = /^\s*(\d+)\s*-\s*(\d+)\s*$/.exec(t || ""); return m ? [+m[1], +m[2]] : null; }
function selectNt(i) { selNt = selNt === i ? null : i; drawStructure(); }
function buildSeqNav() {
  $("seqnav").innerHTML = [...cur.input.sequence].map((c, i) => `<span data-i="${i + 1}" title="${c}${i + 1}">${c}</span>`).join("");
  $("seqnav").onclick = (e) => { const i = +e.target.dataset.i; if (i) selectNt(i); };
}
function updateSeqNav(pt, hl) {
  $("seqnav").querySelectorAll("span").forEach((s) => {
    const i = +s.dataset.i;
    s.classList.toggle("sel", selNt === i || (selNt && pt[selNt] === i));
    s.classList.toggle("hl", !!hl && i >= hl[0] && i <= hl[1]);
  });
}
function setupPanZoom() {
  const svg = $("svg"); let drag = null;
  svg.addEventListener("wheel", (e) => {
    if (!view) return; e.preventDefault();
    const r = svg.getBoundingClientRect(), f = e.deltaY > 0 ? 1.15 : 1 / 1.15;
    const mx = view.x + ((e.clientX - r.left) / r.width) * view.w, my = view.y + ((e.clientY - r.top) / r.height) * view.h;
    view = { x: mx - (mx - view.x) * f, y: my - (my - view.y) * f, w: view.w * f, h: view.h * f };
    svg.setAttribute("viewBox", `${view.x} ${view.y} ${view.w} ${view.h}`);
  }, { passive: false });
  svg.addEventListener("pointerdown", (e) => { drag = { x: e.clientX, y: e.clientY, v: { ...view } }; svg.setPointerCapture(e.pointerId); });
  svg.addEventListener("pointermove", (e) => {
    if (!drag || !view) return; const r = svg.getBoundingClientRect();
    view.x = drag.v.x - ((e.clientX - drag.x) / r.width) * view.w; view.y = drag.v.y - ((e.clientY - drag.y) / r.height) * view.h;
    svg.setAttribute("viewBox", `${view.x} ${view.y} ${view.w} ${view.h}`);
  });
  svg.addEventListener("pointerup", () => (drag = null));
}

// ---------- alternatives ----------
function drawAlternatives() {
  const A = cur.alternatives;
  $("altmethod").innerHTML = `${esc(A.method)}. ${A.n_samples} samples. Mass outside listed clusters: ${(A.unclustered_fraction * 100).toFixed(1)}%. `
    + `Cluster fractions estimate equilibrium (thermodynamic-model) probability, not measured populations.`;
  $("alttable").innerHTML = "<tr><th>#</th><th>Fraction of samples (95% CI)</th><th>Centroid ΔG</th><th>bp distance to MFE</th><th>Within-cluster spread</th><th>Centroid structure</th></tr>"
    + A.clusters.map((a) => `<tr data-k="alt${a.rank}" style="cursor:pointer"><td>${a.rank}</td><td>${(a.cluster_fraction * 100).toFixed(1)}% (${(a.cluster_fraction_ci95[0] * 100).toFixed(1)}–${(a.cluster_fraction_ci95[1] * 100).toFixed(1)})</td>`
      + `<td>${a.energy}</td><td>${a.bp_distance_to_mfe}</td><td>${a.mean_within_cluster_bp_distance} bp</td><td class="db">${diffDb(a.structure, cur.mfe.structure)}</td></tr>`).join("");
  $("alttable").querySelectorAll("tr[data-k]").forEach((tr) => {
    const go = () => { $("showstruct").value = tr.dataset.k; view = null; tab("structure"); drawStructure(); };
    tr.tabIndex = 0; tr.onclick = go; tr.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } };
  });
  const LL = cur.loop_loop;
  $("llmethod").textContent = LL ? `${LL.method}. ${LL.interpretation || ""}. Aggregate loop–loop score = ${LL.p_any_crossing_helix}. Dashed purple lines in the structure view show only helices compatible with the displayed structure.` : "Loop–loop scoring not run.";
  $("lltable").innerHTML = LL && LL.top_crossing_helices.length
    ? "<tr><th>Type</th><th>Strand 1</th><th>Strand 2</th><th>bp</th><th>Relative score (approximate)</th></tr>" + LL.top_crossing_helices.map((h) =>
      `<tr><td>${h.type === "K" ? "kissing loops" : h.type === "H" ? "H-type pseudoknot" : "other loop–loop"}</td><td>${h.i}–${h.i + h.length - 1}</td><td>${h.j - h.length + 1}–${h.j}</td><td>${h.length}</td><td>${h.probability.toFixed(3)}</td></tr>`).join("")
    : "<tr><td>No crossing helix with appreciable probability.</td></tr>";
  $("toptable").innerHTML = "<tr><th>Samples</th><th>Boltzmann probability (exact, model)</th><th>ΔG</th><th>bp dist. to MFE</th><th>Structure</th></tr>"
    + A.most_frequent_structures.map((t) => `<tr><td>${t.sample_count}</td><td>${t.boltzmann_probability.toExponential(2)}</td><td>${t.energy}</td><td>${t.bp_distance_to_mfe}</td><td class="db">${diffDb(t.structure, cur.mfe.structure)}</td></tr>`).join("");
}
// Characters that differ from the MFE are bold, so competing helices stand out.
function diffDb(s, ref) { return [...s].map((c, i) => (c !== ref[i] ? `<b style="color:var(--intron)">${c}</b>` : c)).join(""); }

// ---------- mountain ----------
let mOn = { mfe: true, ensemble_expected: true, mea: false };
function buildMountainToggles() {
  const items = [["mfe", "MFE"], ["ensemble_expected", "Ensemble expected"], ["mea", "MEA"]];
  cur.alternatives.clusters.forEach((a) => items.push(["alt" + a.rank, "Alt " + a.rank]));
  $("mtoggles").innerHTML = items.map(([k, l]) => `<label><input type="checkbox" data-k="${k}" ${mOn[k] ? "checked" : ""}> ${l}</label>`).join("");
  $("mtoggles").querySelectorAll("input").forEach((c) => (c.onchange = () => { mOn[c.dataset.k] = c.checked; drawMountain(); }));
}
const SERIES_COL = ["#0f6e6a", "#c0752a", "#6b4fa3", "#2f6db3", "#b3261e", "#5aa469", "#8a5a00", "#444"];
function drawMountain() {
  if (!cur) return;
  const svg = $("mountain"); svg.innerHTML = "";
  const W = 900, H = 340, m = { l: 48, r: 14, t: 14, b: 36 }; svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const series = [];
  if (mOn.mfe) series.push(["MFE", cur.mountain.mfe]);
  if (mOn.ensemble_expected) series.push(["Ensemble expected", cur.mountain.ensemble_expected]);
  if (mOn.mea) series.push(["MEA", cur.mountain.mea]);
  cur.alternatives.clusters.forEach((a) => { if (mOn["alt" + a.rank]) series.push(["Alt " + a.rank, a.mountain]); });
  const n = cur.input.length, ymax = Math.max(1, ...series.flatMap((s) => s[1]));
  const X = (i) => m.l + ((i - 1) / Math.max(1, n - 1)) * (W - m.l - m.r), Y = (v) => H - m.b - (v / ymax) * (H - m.t - m.b);
  for (const [a, b] of cur.input.introns) el("rect", { x: X(a), y: m.t, width: X(b) - X(a), height: H - m.t - m.b, fill: css("--intron"), opacity: 0.12 }, svg);
  el("line", { x1: m.l, y1: H - m.b, x2: W - m.r, y2: H - m.b, stroke: css("--muted") }, svg);
  el("line", { x1: m.l, y1: m.t, x2: m.l, y2: H - m.b, stroke: css("--muted") }, svg);
  const step = niceStep(n);
  for (let i = step; i <= n; i += step) { const t = el("text", { x: X(i), y: H - m.b + 14, "font-size": 11, "text-anchor": "middle", fill: css("--muted") }, svg); t.textContent = i; }
  for (let v = 0; v <= ymax; v += niceStep(ymax, 6)) { const t = el("text", { x: m.l - 6, y: Y(v) + 4, "font-size": 11, "text-anchor": "end", fill: css("--muted") }, svg); t.textContent = v; }
  const lab = (x, y, s, rot) => { const t = el("text", { x, y, "font-size": 12, "text-anchor": "middle", fill: css("--ink"), transform: rot ? `rotate(-90 ${x} ${y})` : "" }, svg); t.textContent = s; };
  lab((W + m.l) / 2, H - 4, "Nucleotide position"); lab(14, H / 2, "Mountain height (bp)", true);
  series.forEach(([name, ys], k) => {
    el("path", { d: ys.map((v, i) => `${i ? "L" : "M"}${X(i + 1).toFixed(1)},${Y(v).toFixed(1)}`).join(""), fill: "none", stroke: SERIES_COL[k % 8], "stroke-width": 1.6 }, svg);
    el("rect", { x: m.l + 10 + k * 130, y: m.t, width: 12, height: 3, fill: SERIES_COL[k % 8] }, svg);
    const t = el("text", { x: m.l + 26 + k * 130, y: m.t + 5, "font-size": 11, fill: css("--ink") }, svg); t.textContent = name;
  });
}
function niceStep(n, target = 10) { const raw = n / target, p = Math.pow(10, Math.floor(Math.log10(raw || 1))); return [1, 2, 5, 10].map((x) => x * p).find((x) => x >= raw) || p; }

// ---------- dot plot ----------
function drawDot() {
  if (!cur) return;
  const cv = $("dot"), ctx = cv.getContext("2d"), n = cur.input.length, S = cv.width, m = 30, c = (S - m - 6) / n;
  ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, S, S); ctx.strokeStyle = "#999"; ctx.strokeRect(m, m, n * c, n * c);
  ctx.beginPath(); ctx.moveTo(m, m); ctx.lineTo(m + n * c, m + n * c); ctx.stroke();
  ctx.fillStyle = "#222";
  for (const [i, j, p] of cur.bpp) { const s = Math.sqrt(p) * c; ctx.fillRect(m + (j - 1) * c + (c - s) / 2, m + (i - 1) * c + (c - s) / 2, Math.max(s, 0.6), Math.max(s, 0.6)); }
  const pt = pairTable(currentStruct().db); ctx.fillStyle = "#0f6e6a";
  for (let i = 1; i <= n; i++) if (pt[i] > i) ctx.fillRect(m + (i - 1) * c, m + (pt[i] - 1) * c, Math.max(c, 0.8), Math.max(c, 0.8));
  ctx.fillStyle = "#555"; ctx.font = "10px sans-serif";
  for (let i = niceStep(n); i <= n; i += niceStep(n)) { ctx.fillText(i, m + (i - 1) * c - 6, m - 6); ctx.fillText(i, 2, m + (i - 1) * c + 4); }
}

// ---------- per-nucleotide plot ----------
function drawNt() {
  const svg = $("ntplot"); svg.innerHTML = "";
  const W = 900, H = 340, m = { l: 48, r: 14, t: 18, b: 36 }; svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const n = cur.input.length, X = (i) => m.l + ((i - 1) / Math.max(1, n - 1)) * (W - m.l - m.r), Y = (v) => H - m.b - v * (H - m.t - m.b);
  for (const [a, b] of cur.input.introns) el("rect", { x: X(a), y: m.t, width: X(b) - X(a), height: H - m.t - m.b, fill: css("--intron"), opacity: 0.12 }, svg);
  el("line", { x1: m.l, y1: H - m.b, x2: W - m.r, y2: H - m.b, stroke: css("--muted") }, svg);
  const up = cur.per_nucleotide.unpaired_probability;
  el("path", { d: up.map((v, i) => `${i ? "L" : "M"}${X(i + 1).toFixed(1)},${Y(v).toFixed(1)}`).join(""), fill: "none", stroke: "#0f6e6a", "stroke-width": 1.4 }, svg);
  const r = cur.input.reactivities;
  if (r) {
    const mx = Math.max(1e-9, ...r.filter((x) => x !== null));
    r.forEach((v, i) => { if (v !== null) el("rect", { x: X(i + 1) - 1, y: Y(Math.max(0, v) / mx), width: 2, height: H - m.b - Y(Math.max(0, v) / mx), fill: "#c0752a", opacity: 0.6 }, svg); });
  }
  const t = el("text", { x: m.l + 4, y: m.t - 4, "font-size": 11, fill: css("--ink") }, svg);
  t.textContent = "— predicted unpaired probability" + (r ? "   ▮ measured input reactivity (scaled to max)" : "");
  [0, 0.5, 1].forEach((v) => { const tt = el("text", { x: m.l - 6, y: Y(v) + 4, "font-size": 11, "text-anchor": "end", fill: css("--muted") }, svg); tt.textContent = v; });
  for (let i = niceStep(n); i <= n; i += niceStep(n)) { const tt = el("text", { x: X(i), y: H - m.b + 14, "font-size": 11, "text-anchor": "middle", fill: css("--muted") }, svg); tt.textContent = i; }
  const xl = el("text", { x: (W + m.l) / 2, y: H - 4, "font-size": 12, "text-anchor": "middle", fill: css("--ink") }, svg); xl.textContent = "Nucleotide position";
  const sites = cur.splice_sites || [];
  $("sitesummary").innerHTML = sites.length
    ? "Predicted splice-site accessibility (mean unpaired probability in window): " + sites.map((s) => `intron ${s.intron} ${s.site} @${s.position} [${s.window.join("–")}]: <b>${s.mean_unpaired_probability}</b>`).join("; ")
    : "Annotate introns to obtain predicted splice-site accessibility summaries.";
}

// ---------- export ----------
async function exportFmt(fmt) {
  const r = await fetch("/api/export", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ result: cur, format: fmt }) });
  if (!r.ok) { $("err").textContent = "Export failed: " + (await r.text()); return; }
  const cd = r.headers.get("Content-Disposition") || "", name = (/filename="([^"]+)"/.exec(cd) || [])[1] || "rnakf_" + fmt;
  download(await r.blob(), name);
}
function download(blob, name) { const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000); }
function svgString(svg) {
  const c = svg.cloneNode(true); c.setAttribute("xmlns", NS);
  const vb = svg.getAttribute("viewBox").split(" ").map(Number); c.setAttribute("width", vb[2]); c.setAttribute("height", vb[3]);
  const meta = document.createElementNS(NS, "desc");
  meta.textContent = `rnakf run ${cur.run.run_id}; model ${cur.run.model_version}; ${cur.evidence_class}`; c.insertBefore(meta, c.firstChild);
  return new XMLSerializer().serializeToString(c);
}
function saveSVG(svg, name) { download(new Blob([svgString(svg)], { type: "image/svg+xml" }), `${cur.input.name}_${name}.svg`); }
function savePNG(svg, name) {
  const vb = svg.getAttribute("viewBox").split(" ").map(Number), scale = Math.max(2, 2400 / vb[2]);
  const img = new Image(); img.onload = () => {
    const cv = document.createElement("canvas"); cv.width = vb[2] * scale; cv.height = vb[3] * scale;
    const ctx = cv.getContext("2d"); ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, cv.width, cv.height); ctx.drawImage(img, 0, 0, cv.width, cv.height);
    cv.toBlob((b) => download(b, `${cur.input.name}_${name}.png`));
  };
  img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svgString(svg));
}

init();
