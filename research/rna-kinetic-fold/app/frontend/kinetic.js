"use strict";
// Kinetic scenario explorer UI. Everything shown here is a SIMULATED model output and is labelled as such.
(function () {
  const $ = (id) => document.getElementById(id);
  const NS = "http://www.w3.org/2000/svg";
  let K = null, KB = null;

  function el(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs || {})) e.setAttribute(k, v);
    if (parent) parent.appendChild(e);
    return e;
  }
  function esc(s) { return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }
  function css(v) { return getComputedStyle(document.documentElement).getPropertyValue(v).trim(); }
  function ramp(t) {
    const s = [[68, 1, 84], [59, 82, 139], [33, 145, 140], [94, 201, 98], [253, 231, 37]];
    t = Math.max(0, Math.min(1, t)) * 4; const i = Math.min(3, Math.floor(t)), f = t - i;
    return `rgb(${s[i].map((x, k) => Math.round(x + (s[i + 1][k] - x) * f)).join(",")})`;
  }

  function body(multiplier) {
    return {
      sequence: $("seq").value, introns: $("kintrons").value || $("introns").value || null,
      intron_half_lives_min: $("kthalf").value || null, intron_retention: $("kret").value || null,
      rate_kb_min: $("krate").value ? +$("krate").value : null, rate_multiplier: multiplier,
      pauses: $("kpause").value || null, n_draws: +$("kdraws").value || 3, seed: +$("seed").value || 1,
      label: multiplier === 1 ? "scenario A" : `scenario x${multiplier}`,
    };
  }

  async function submit(b) {
    const r = await fetch("/api/kinetic", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(b) });
    const j = await r.json();
    if (!r.ok) throw new Error(typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail));
    for (let i = 0; i < 1200; i++) {
      await new Promise((res) => setTimeout(res, 1000));
      const s = await fetch(`/api/jobs/${j.job_id}`), sj = await s.json();
      if (sj.status === "done") return sj.result;
      if (sj.status === "failed") throw new Error(sj.detail || "kinetic job failed");
      $("run").textContent = `Simulating… ${i + 1}s`;
    }
    throw new Error("kinetic job timed out");
  }

  window.runKinetic = async function () {
    document.body.classList.add("busy");
    try {
      K = await submit(body(+$("kmult").value || 1)); KB = null;
      render();
    } catch (e) { $("err").textContent = String(e.message || e); }
    finally { document.body.classList.remove("busy"); $("run").textContent = "Predict"; }
  };

  window.showKineticResult = function (res) {
    K = res; KB = null;
    $("seq").value = ">" + res.input.name + String.fromCharCode(10) + res.input.sequence;
    $("kintrons").value = (res.input.introns || []).map(([a, b]) => a + "-" + b).join(", ");
    render();
  };

  function render() {
    if ([...$("mode").options].some((o) => o.value === "kinetic_scenario")) { $("mode").value = "kinetic_scenario"; $("mode").dispatchEvent(new Event("change")); }
    $("empty").hidden = true; $("res").hidden = true; $("kres").hidden = false;
    $("kevidence").innerHTML = `<b>Evidence class:</b> ${esc(K.evidence_class)}<br><b>Ensemble type:</b> ${esc(K.ensemble_type)}<br><b>Validation:</b> ${esc(K.validation_note)}`;
    $("kwarnings").innerHTML = K.run.warnings.map((w) => `<div class="warn">⚠ ${esc(w)}</div>`).join("");
    const tr = K.run.kinetic_assumptions.transcription, sp = K.run.kinetic_assumptions.splicing;
    const k = (a, b) => `<span class="k">${a} <b>${b}</b></span>`;
    $("ksummary").innerHTML = k("Length", K.input.length + " nt") + k("Elongation", `${tr.rate_kb_per_min.median} kb/min × ${tr.global_multiplier} (${esc(tr.rate_kb_per_min.source)})`)
      + k("Exit offset", tr.exit_channel_offset_nt + " nt") + k("Introns", sp ? sp.introns.length : 0)
      + K.draws.map((d) => k(`Splice times draw ${d.draw}`, d.splice_times_s.map((t) => (t === null ? "not spliced" : t + " s")).join(", ") || "–")).join("");
    $("kdraw").innerHTML = K.draws.map((d) => `<option value="${d.draw}">${d.draw}</option>`).join("");
    $("kdraw").onchange = () => { setupStage(); };
    setupStage();
    drawComparison();
    $("kjson").onclick = () => {
      const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify(K, null, 1)], { type: "application/json" }));
      a.download = `${K.input.name}_rnakf_kinetic_${K.run.run_id}.json`; a.click();
    };
    $("kcompare").onclick = async () => {
      document.body.classList.add("busy");
      try { KB = await submit(body(+$("kmultB").value || 0.5)); drawComparison(); }
      catch (e) { $("err").textContent = String(e.message || e); }
      finally { document.body.classList.remove("busy"); $("run").textContent = "Predict"; }
    };
  }

  function snaps() { return K.draws[+$("kdraw").value || 0].snapshots; }

  function setupStage() {
    const S = snaps();
    $("kstage").max = S.length - 1; $("kstage").value = S.length - 1;
    $("kstage").oninput = () => { drawHeat(); drawStage(); };
    drawHeat(); drawStage();
  }

  function drawHeat() {
    const cv = $("kheat"), ctx = cv.getContext("2d"), S = snaps(), n = K.input.length;
    const W = cv.width, H = cv.height, cw = W / n, rh = H / S.length, sel = +$("kstage").value;
    ctx.clearRect(0, 0, W, H);
    S.forEach((s, r) => {
      s.paired_probability.forEach((p, i) => { ctx.fillStyle = p === null ? "#d9d9d9" : ramp(p); ctx.fillRect(i * cw, r * rh, Math.ceil(cw), Math.ceil(rh)); });
      if (s.event.startsWith("splice")) { ctx.strokeStyle = "#e07b2a"; ctx.lineWidth = 2; ctx.strokeRect(0, r * rh, W, rh); }
    });
    ctx.strokeStyle = "#000"; ctx.lineWidth = 1.5; ctx.strokeRect(0, sel * rh, W, Math.max(rh, 2));
    // row time labels (every ~6th snapshot) and colour bar
    ctx.font = "10px sans-serif"; ctx.fillStyle = "#111";
    const every = Math.max(1, Math.ceil(S.length / 6));
    S.forEach((s, r) => { if (r % every === 0) { ctx.fillStyle = "rgba(255,255,255,0.8)"; ctx.fillRect(2, r * rh + 1, 62, 11); ctx.fillStyle = "#111"; ctx.fillText(`t=${s.time_s.toFixed(1)} s`, 4, r * rh + 10); } });
    for (let k = 0; k < 100; k++) { ctx.fillStyle = ramp(k / 99); ctx.fillRect(W - 110 + k, H - 14, 1, 10); }
    ctx.fillStyle = "rgba(255,255,255,0.85)"; ctx.fillRect(W - 140, H - 15, 28, 12); ctx.fillRect(W - 8, H - 15, 8, 12);
    ctx.fillStyle = "#111"; ctx.fillText("paired 0", W - 160, H - 6); ctx.fillText("1", W - 7, H - 6);
  }

  function drawStage() {
    const s = snaps()[+$("kstage").value];
    $("kstagelabel").textContent = `t = ${s.time_s} s · molecule ${s.length} nt · ${s.event}` + (s.pruned_mass > 0 ? ` · pruned ${s.pruned_mass}` : "");
    $("kstates").innerHTML = "<tr><th>Simulated occupancy</th><th>ΔG (kcal/mol)</th><th>Structure (current molecule)</th></tr>"
      + s.top_states.map((t) => `<tr><td>${(t.occupancy * 100).toFixed(1)}%</td><td>${t.energy}</td><td class="db">${t.structure}</td></tr>`).join("");
    const svg = $("ksvg"); svg.innerHTML = "";
    const pts = s.top_layout; if (!pts.length) return;
    const db = s.top_states[0].structure, pos = s.original_positions, seq = K.input.sequence;
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    const x0 = Math.min(...xs) - 20, y0 = Math.min(...ys) - 20, w = Math.max(...xs) - x0 + 20, h = Math.max(...ys) - y0 + 20;
    svg.setAttribute("viewBox", `${x0} ${y0} ${w} ${h}`);
    const introns = K.input.introns || [];
    for (let i = 0; i < pts.length - 1; i++) {
      // a junction (non-consecutive original positions) marks an exon-exon ligation
      const junction = pos[i + 1] !== pos[i] + 1;
      el("line", { x1: pts[i][0], y1: pts[i][1], x2: pts[i + 1][0], y2: pts[i + 1][1], stroke: junction ? "#e07b2a" : css("--pair"), "stroke-width": junction ? 3 : 1.5 }, svg);
    }
    const st = [];
    for (let i = 0; i < db.length; i++) {
      if (db[i] === "(") st.push(i); else if (db[i] === ")") { const j = st.pop(); el("line", { x1: pts[i][0], y1: pts[i][1], x2: pts[j][0], y2: pts[j][1], stroke: css("--ink"), "stroke-width": 1.3, opacity: 0.7 }, svg); }
    }
    pts.forEach(([x, y], i) => {
      const inIntron = introns.some(([a, b]) => pos[i] >= a && pos[i] <= b);
      const c = el("circle", { cx: x, cy: y, r: 5, fill: inIntron ? css("--intron") : css("--exon") }, svg);
      el("title", {}, c).textContent = `${seq[pos[i] - 1]}${pos[i]} (pre-mRNA position)`;
      if (pts.length <= 200) { const t = el("text", { x, y: y + 2.5, "font-size": 6.5, "text-anchor": "middle", fill: "#fff", "pointer-events": "none" }, svg); t.textContent = seq[pos[i] - 1]; }
    });
    const lab = el("text", { x: x0 + 6, y: y0 + 14, "font-size": 11, fill: css("--muted") }, svg);
    lab.textContent = "Most occupied simulated state · blue = exon, orange = intron, orange backbone = exon junction";
  }

  function drawComparison() {
    const svg = $("kcomp"); svg.innerHTML = "";
    const W = 900, H = 340, m = { l: 48, r: 14, t: 20, b: 36 }, n = K.input.length;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    const X = (i) => m.l + ((i - 1) / Math.max(1, n - 1)) * (W - m.l - m.r), Y = (v) => H - m.b - v * (H - m.t - m.b);
    for (const [a, b] of K.input.introns || []) el("rect", { x: X(a), y: m.t, width: X(b) - X(a), height: H - m.t - m.b, fill: css("--intron"), opacity: 0.12 }, svg);
    el("line", { x1: m.l, y1: H - m.b, x2: W - m.r, y2: H - m.b, stroke: css("--muted") }, svg);
    [0, 0.5, 1].forEach((v) => { const t = el("text", { x: m.l - 6, y: Y(v) + 4, "font-size": 11, "text-anchor": "end", fill: css("--muted") }, svg); t.textContent = v; });
    const series = [["Kinetic final (simulated, A)", K.final_mean_paired_probability, "#0f6e6a"],
                    ["Equilibrium pre-mRNA", K.equilibrium_comparison.pre_mRNA_equilibrium_paired_probability, "#888"]];
    const comp = K.equilibrium_comparison;
    if (comp.mature_equilibrium_paired_probability) {
      const mapped = new Array(n).fill(null); let k = 0;
      for (let i = 1; i <= n; i++) if (!(K.input.introns || []).some(([a, b]) => i >= a && i <= b)) mapped[i - 1] = comp.mature_equilibrium_paired_probability[k++];
      series.push(["Equilibrium mature mRNA", mapped, "#6b4fa3"]);
    }
    if (KB) series.push([`Kinetic final (simulated, B: ×${KB.run.kinetic_assumptions.transcription.global_multiplier})`, KB.final_mean_paired_probability, "#c0752a"]);
    series.forEach(([name, ys, col], k) => {
      let d = "", pen = false;
      ys.forEach((v, i) => { if (v === null || v === undefined) { pen = false; return; } d += `${pen ? "L" : "M"}${X(i + 1).toFixed(1)},${Y(v).toFixed(1)}`; pen = true; });
      el("path", { d, fill: "none", stroke: col, "stroke-width": 1.5 }, svg);
      el("rect", { x: m.l + 8 + k * 210, y: 4, width: 12, height: 3, fill: col }, svg);
      const t = el("text", { x: m.l + 24 + k * 210, y: 9, "font-size": 10.5, fill: css("--ink") }, svg); t.textContent = name;
    });
    const tx = el("text", { x: (W + m.l) / 2, y: H - 4, "font-size": 12, "text-anchor": "middle", fill: css("--ink") }, svg); tx.textContent = "Pre-mRNA position";
    let hint = "Paired probability by pre-mRNA position. Gaps: nucleotides removed by splicing in all realisations. All curves are model predictions.";
    if (KB) {
      const a = K.final_mean_paired_probability, b = KB.final_mean_paired_probability;
      const diffs = a.map((v, i) => (v === null || b[i] === null ? null : Math.abs(v - b[i]))).filter((x) => x !== null);
      hint += ` Mean |A − B| = ${(diffs.reduce((s, x) => s + x, 0) / Math.max(1, diffs.length)).toFixed(3)} over ${diffs.length} positions (simulated scenario difference, not an observed effect).`;
    }
    $("kcomphint").textContent = hint;
  }
})();
