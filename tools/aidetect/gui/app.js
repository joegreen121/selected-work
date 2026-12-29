"use strict";
/* AI text checker - front end. All scoring happens in the local Python
   backend, so the browser never holds a second copy of the model. */

const $ = (id) => document.getElementById(id);
let LAST = null;

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function statusClassFor(verdict) {
  if (/^reads as human/.test(verdict)) return "v-good";
  if (/^mixed/.test(verdict)) return "v-warning";
  if (/^largely/.test(verdict)) return "v-serious";
  return "v-critical";
}

/* ---------- theme ---------- */
$("theme").addEventListener("click", () => {
  const cur = document.documentElement.getAttribute("data-theme");
  const next = cur === "dark" ? "light" : cur === "light" ? "dark"
    : (window.matchMedia("(prefers-color-scheme: dark)").matches ? "light" : "dark");
  document.documentElement.setAttribute("data-theme", next);
  try { localStorage.setItem("aidetect-theme", next); } catch (e) { /* ignore */ }
});
try {
  const saved = localStorage.getItem("aidetect-theme");
  if (saved) document.documentElement.setAttribute("data-theme", saved);
} catch (e) { /* ignore */ }

/* ---------- provenance line ---------- */
fetch("api/about").then((r) => r.json()).then((a) => {
  $("prov").innerHTML =
    "Trained on <b>" + a.human_words.toLocaleString() + "</b> words of human scientific writing"
    + " (" + a.human_sources + " sources, pre-2020 papers and the 2020 PD-L1 MSc thesis) against <b>"
    + a.ai_words.toLocaleString() + "</b> words of Claude output from this machine."
    + " Held-out accuracy " + (a.auc * 100).toFixed(1) + "% AUC; human writing false-alarms at "
    + (a.human_fpr * 100).toFixed(0) + "%. Model built " + a.built + ".";
}).catch(() => { $("prov").textContent = "model loaded"; });

/* ---------- scan ---------- */
async function scan() {
  const text = $("input").value;
  if (!text.trim()) { $("hint").textContent = "Paste some text first."; return; }
  $("scan").disabled = true;
  $("hint").innerHTML = "<span class='spin'>checking&hellip;</span>";
  try {
    const res = await fetch("api/scan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: text,
        sensitivity: $("sens").value,
        rewrite: $("dorw").checked,
      }),
    });
    if (!res.ok) throw new Error("server said " + res.status);
    LAST = await res.json();
    render(LAST);
    $("hint").textContent = LAST.hygiene || "";
  } catch (err) {
    $("hint").innerHTML = "<span class='err'>" + esc(err.message) + "</span>";
  } finally {
    $("scan").disabled = false;
  }
}
$("scan").addEventListener("click", scan);
$("clear").addEventListener("click", () => {
  $("input").value = "";
  ["verdictCard", "mapCard", "sentCard", "statsCard", "famCard", "promptCard"]
    .forEach((id) => { $(id).hidden = true; });
});
$("input").addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") scan();
});

/* ---------- render ---------- */
function render(r) {
  const cls = statusClassFor(r.verdict);

  // headline: a share of words for a document, the passage score for an excerpt
  const isDoc = r.mode === "document";
  const val = isDoc ? r.share_flagged_words : r.document_score;
  $("heroNum").textContent = Math.round(val * 100);
  $("heroUnit").textContent = isDoc ? "%" : "% likeness";
  $("verdictText").textContent = r.verdict;
  $("verdictLine").className = "verdict " + cls;
  $("meter").className = "meter " + cls;
  $("meterFill").style.width = Math.max(1, Math.round(val * 100)) + "%";

  const hb = (r.bands && r.bands.human_p95) || 0.09;
  const ab = (r.bands && r.bands.ai_p05) || 0.54;
  if (isDoc) {
    $("tickHuman").style.left = (hb * 100) + "%";
    $("tickAI").style.left = (ab * 100) + "%";
    $("tickHuman").hidden = false; $("tickAI").hidden = false;
    $("scaleMid").textContent = "human ceiling " + Math.round(hb * 100)
      + "%  |  AI floor " + Math.round(ab * 100) + "%";
    $("bandNote").textContent = r.n_words.toLocaleString() + " words, "
      + r.n_windows + " passages, " + r.n_flagged_windows + " flagged.";
    $("meaning").textContent = "The number is the share of this document's words "
      + "sitting in passages the model calls AI. In the calibration corpus, human "
      + "documents stay under " + Math.round(hb * 100) + "% and AI documents start at "
      + Math.round(ab * 100) + "%.";
  } else {
    $("tickHuman").hidden = true; $("tickAI").hidden = true;
    $("scaleMid").textContent = "threshold " + Math.round(r.document_threshold * 100) + "%";
    $("bandNote").textContent = r.n_words + " words, " + r.n_sentences
      + " sentences. Short passages carry less evidence than a full section.";
    $("meaning").textContent = "This is one passage, so the number is the model's "
      + "probability that it was written by an LLM, from sentence shape, punctuation, "
      + "vocabulary rates and the patterns listed below.";
  }
  $("verdictCard").hidden = false;

  // style leaning
  if (r.fingerprint && r.fingerprint.leaning) {
    const sh = r.fingerprint.shares;
    const order = ["claude", "claude_code", "gpt"];
    const colors = { claude: "var(--seq-400)", claude_code: "var(--seq-550)", gpt: "var(--seq-250)" };
    $("fpBar").innerHTML = order.map((k) =>
      "<span style=\"width:" + Math.round((sh[k] || 0) * 100) + "%;background:" + colors[k] + "\" title=\""
      + k + " " + Math.round((sh[k] || 0) * 100) + "%\"></span>").join("");
    $("fpText").textContent = order.map((k) => k.replace("_", " ") + " "
      + Math.round((sh[k] || 0) * 100) + "%").join(", ");
    $("fpRow").hidden = false;
  } else {
    $("fpRow").hidden = true;
  }

  // passage map
  if (r.windows && r.windows.length > 1) {
    $("map").innerHTML = r.windows.map((w) =>
      "<div class='maprow" + (w.flagged ? " flag" : "") + "' title='" + esc(w.preview) + "'>"
      + "<span class='idx'>" + w.index + "</span>"
      + "<span class='tag'>" + (w.flagged ? "AI" : "") + "</span>"
      + "<span class='track'><span class='bar' style='width:"
      + Math.max(2, Math.round(w.score * 100)) + "%'></span></span>"
      + "<span class='val'>" + Math.round(w.score * 100) + "</span>"
      + "</div>").join("");
    $("mapCard").hidden = false;
  } else {
    $("mapCard").hidden = true;
  }

  // style comparison
  const rows = Object.entries(r.style_vs_human || {});
  if (rows.length) {
    const LABEL = {
      burstiness: "sentence-length variation",
      sent_len_mean: "mean sentence length",
      emdash_per1k: "em dashes / 1000 words",
      citation_per1k: "citations / 1000 words",
      number_per1k: "numbers / 1000 words",
      hot_per1k: "LLM vocabulary / 1000",
      kobak_per1k: "excess-vocabulary / 1000",
      vague_per1k: "vague quantifiers / 1000",
    };
    // which direction counts as the AI side for each feature
    const AI_HIGH = { emdash_per1k: 1, hot_per1k: 1, kobak_per1k: 1, vague_per1k: 1 };
    const AI_LOW = { burstiness: 1, citation_per1k: 1, number_per1k: 1 };
    $("statsBody").innerHTML = rows.map(([k, v]) => {
      let off = false;
      if (AI_HIGH[k] && v.text > v.human_baseline * 1.5) off = true;
      if (AI_LOW[k] && v.text < v.human_baseline * 0.6) off = true;
      const fmt = (x) => (Math.abs(x) >= 10 ? x.toFixed(0) : x.toFixed(2));
      return "<tr><td>" + (LABEL[k] || k) + "</td><td class='num"
        + (off ? " off" : "") + "'>" + fmt(v.text) + "</td><td class='num'>"
        + fmt(v.human_baseline) + "</td></tr>";
    }).join("");
    $("statsCard").hidden = false;
  }

  // pattern families
  const fam = Object.entries(r.group_counts || {});
  if (fam.length) {
    $("famBody").innerHTML = fam.map(([g, c]) =>
      "<tr><td>" + esc(g.replace(/_/g, " ")) + "</td><td class='num'>" + c + "</td></tr>").join("");
    $("famCard").hidden = false;
  } else { $("famCard").hidden = true; }

  // sentences
  const items = r.flagged || [];
  $("sentHead").textContent = "Flagged sentences — " + items.length
    + " of " + r.n_sentences;
  if (!items.length) {
    $("sents").innerHTML = "<p class='empty'>No sentence crossed the threshold at this "
      + "sensitivity. Raise the sensitivity to see the next most suspect lines.</p>";
  } else {
    $("sents").innerHTML = items.map((s, i) => sentenceCard(s, i + 1)).join("");
  }
  $("sentCard").hidden = false;
  $("promptCard").hidden = !(r.deep_prompt && r.deep_prompt.length);

  document.querySelectorAll("button.copy").forEach((b) => {
    b.addEventListener("click", () => {
      navigator.clipboard.writeText(b.getAttribute("data-text") || "");
      b.textContent = "copied";
      setTimeout(() => { b.textContent = "copy rewrite"; }, 1200);
    });
  });
}

function highlight(text, hits) {
  if (!hits || !hits.length) return esc(text);
  const spans = hits.slice().sort((a, b) => a[0] - b[0]);
  const merged = [];
  spans.forEach((sp) => {
    const last = merged[merged.length - 1];
    if (last && sp[0] <= last[1]) { last[1] = Math.max(last[1], sp[1]); } else { merged.push([sp[0], sp[1]]); }
  });
  let out = "";
  let pos = 0;
  merged.forEach(([a, b]) => {
    if (a > pos) out += esc(text.slice(pos, a));
    out += "<mark>" + esc(text.slice(a, b)) + "</mark>";
    pos = b;
  });
  out += esc(text.slice(pos));
  return out;
}

function sentenceCard(s, n) {
  const sev = s.score >= 0.9 ? "" : s.score >= 0.7 ? " mid" : " low";
  const chips = (s.reasons || []).map((r) =>
    "<span class='chip' title='" + esc(r.why) + "'>" + esc(r.id)
    + (r.lift > 2 ? " ×" + r.lift.toFixed(0) : "") + "</span>").join("");
  const whys = (s.reasons || []).slice(0, 3).map((r) =>
    "<p class='why'>" + esc(r.why) + "</p>").join("");
  let rw = "";
  if (s.rewrite) {
    const w = s.rewrite;
    const needs = (w.manual_fixes || []).map((m) =>
      "<li class='need'>" + esc(m) + "</li>").join("");
    const edits = (w.edits || []).map((e) => "<li>" + esc(e.edit) + "</li>").join("");
    rw = "<div class='rw'><div class='lab'>suggested rewrite &mdash; "
      + w.patterns_removed.length + " of " + w.markers_before.length
      + " patterns removed</div>"
      + "<p class='after'>" + esc(w.after) + "</p>"
      + (edits ? "<ul>" + edits + "</ul>" : "")
      + (needs ? "<ul>" + needs + "</ul>" : "")
      + (w.content_words_dropped && w.content_words_dropped.length
        ? "<p class='why'>words dropped, check nothing needed went with them: "
          + esc(w.content_words_dropped.join(", ")) + "</p>" : "")
      + "<div class='rowbtns'><button class='mini copy' data-text='"
      + esc(w.after).replace(/'/g, "&#39;") + "'>copy rewrite</button></div>"
      + "</div>";
  }
  return "<div class='sent" + sev + "'>"
    + "<div class='head'><span class='n'>" + n + "</span>"
    + "<span>" + s.n_words + " words</span>"
    + "<span class='sc'>sentence score " + s.score.toFixed(2) + "</span></div>"
    + "<p class='text'>" + highlight(s.text, s.spans) + "</p>"
    + "<div class='chips'>" + chips + "</div>"
    + whys + rw + "</div>";
}

$("copyPrompt").addEventListener("click", () => {
  if (!LAST || !LAST.deep_prompt) return;
  navigator.clipboard.writeText(LAST.deep_prompt);
  $("copyPrompt").textContent = "copied";
  setTimeout(() => { $("copyPrompt").textContent = "copy deep-rewrite prompt"; }, 1400);
});
