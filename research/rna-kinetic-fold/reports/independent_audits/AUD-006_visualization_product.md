# AUD-006 — Independent visualization and product audit (Agent 13)

Date: 2026-10-16. Auditor: Agent 13 (visualization and product). Scope: web UI at http://127.0.0.1:8765
(rnakf 0.2.0, model thermo-baseline-0.1, ViennaRNA 2.7.2), checked against DIRECTIVE.md section 8 and 5.9.
No project files were changed. Screenshots: `agents/13_visualization_and_product/screens/`.

## Method
- Headless Edge screenshots of `?demo=1&introns=21-40&tab=structure|alternatives|mountain|dotplot|nts|run`,
  the kinetic explorer (`?kresult=/static/demo/kinetic_demo.json`), 400 px width, and dark mode.
- I sent the same input to `POST /api/predict` (94 nt demo sequence, introns 21-40; and a second run with
  `polymerase_footprint_nt=10`) and checked the JSON independently with a script: mountain values recomputed
  from dot-brackets, ensemble-expected mountain recomputed from `bpp`, layout pair/backbone geometry,
  loop-loop helices compared with every displayed structure, footprint handling, and export text.
- Code read: `app/frontend/{index.html,app.js,kinetic.js,style.css}`, `src/rnakf/api/server.py`,
  `src/rnakf/export/formats.py`, `src/rnakf/prediction/pipeline.py:40-45`,
  `src/rnakf/prediction/kinetic_mode.py:55`, `src/rnakf/splicing/kinetics.py:45`.

## What checks out against the JSON
| Check | Result |
|---|---|
| MFE/MEA/alt mountain vs dot-bracket (height = enclosing pairs) | exact match (max diff 0) |
| Ensemble-expected mountain vs sum of `bpp` | max diff 2.7e-5 |
| paired + unpaired = 1; paired vs bpp row sums | exact; ≤0.006 (bpp cutoff 0.001) |
| Drawn pairs vs dot-bracket | drawn from the same dot-bracket string; all layouts (MFE, MEA, centroid, alt 1-4) have pair length 15.0 ± 0.01, so each layout belongs to its structure |
| Alternatives table (52.6 / 31.2 / 12.4 / 2.9 %, CIs, ΔG, bp distance) | matches JSON |
| Splice-site markers (5'SS @21, 3'SS @40) and windows ([-3,+6], [-20,+1]) | match JSON and `pipeline.py:41` |
| Ensemble diversity 26.059 | matches ViennaRNA `mean_bp_distance` |
| Evidence class / ensemble type banners | shown on both the equilibrium and kinetic views |

## Issues, ranked by severity

### High
1. **Any kinetic value the user types is labelled "measured".** `kinetic_mode.py:55` and `splicing/kinetics.py:45`
   label every user-entered rate or half-life as "measured (user supplied)". The UI says the multiplier is a "scenario"
   and invites hypothetical values. The kinetic demo, which uses a synthetic sequence and illustrative values, shows
   "Elongation 1 kb/min × 1 (measured (user supplied))". This breaks the section 8 rule "never imply measured kinetics".
   *Fix:* label these values "user-specified (provenance not stated)". Add an explicit "these values were measured"
   checkbox and a source/accession field, and keep "measured" only when both are filled in.
2. **Loop-loop helices ignore the polymerase footprint.** With `polymerase_footprint_nt=10`, `bpp`, MFE and the alternatives
   correctly leave positions 85-94 unpaired. But `loop_loop.top_crossing_helices` still contains 30-34:90-94 at
   P=0.397, and `unpaired_probability_with_loop_loop` gives about 0.59 for nt 90-94. The UI greys these nucleotides
   as "inside RNA polymerase" and still draws dashed pairs to them. The "incl. loop-loop" colouring also shows them about
   40 % paired. *Fix (backend):* apply the footprint hard constraint inside the loop-loop scorer. *Fix (UI):* do not draw
   helices that touch footprint positions.
3. **Dashed loop-loop helices are drawn on top of structures they contradict.** No check is made against the displayed structure.
   On the MFE, helix 31-34:76-79 uses nt 76-77, which the MFE already pairs. Helix 30-34:90-94 uses 90-91, which are also
   paired. So some nucleotides appear to have two partners. Helix 24-28:37-41 (labelled "H-type pseudoknot", P=0.17)
   repeats 5 nested pairs that are already in the MFE stem 24-41 and in alts 1-3. That makes it a solid line plus a dashed
   line for the same pair, and the reader cannot tell it is a pseudoknot. The same helices appear on every alternative
   (conflicts in 6/7 structures for most helices). *Fix:* draw a crossing helix only when it fits the shown structure
   (its nucleotides unpaired there), or show it with the nested context structure it was scored with. List the
   conflicting helices in the table with a "conflicts with shown structure" note. Report one pseudoknot once, as a
   stem + loop-partner pair, not as two separate "H-type" helices.
4. **P(any crossing helix) = 0.9776 for a simple hairpin demo, shown to 4 decimals.** The approximate model adds
   at most one ≥4-bp crossing helix to nested samples (pKiss penalties). A near-certain pseudoknot on a toy
   multi-hairpin RNA needs checking against pKiss/IPknot/HotKnots before it is shown as a probability.
   Until then, show it as a qualitative flag ("crossing helices possible under approximate model; not
   benchmarked") with 1-2 significant figures. I am unsure whether this comes from the reweighting
   (it may sum over many candidate helices per sample). This needs the modelling agent.

### Medium
5. **Kinetic view contradicts itself.** When a kinetic result is shown, `render()` switches the mode selector to
   "Kinetic scenario explorer" without calling `modeHint()`. The hint underneath still reads "Equilibrium ensemble
   ... No kinetic or experimental information is used" (screen `kinetic.png`). The sequence box also stays empty
   while a 188-nt result is shown, so "Run comparison scenario B" would submit an empty sequence. *Fix:* call `modeHint()`,
   fill the input fields from `K.input`/`K.run`, and disable B until the inputs match.
6. **Mobile (400 px) overflows sideways.** The header, the input buttons ("Load example" is cut off), the tabs, the summary
   chips and the structure viewer run past the right edge (`mobile_structure.png`). This breaks the 16 px gutter /
   no-horizontal-scroll goal. Likely causes: the `.top` flex row (no wrap), the `.row` file input, and fixed-width canvases
   (`#dot` 640, `#kheat` 900 with inline `width:100%`, but the grid child is not constrained). *Fix:* `flex-wrap` on `.top`,
   `grid-template-columns: minmax(0,1fr)` at ≤900 px, and `max-width:100%` on all canvases and SVGs.
7. **Plots are missing axes.** The per-nucleotide plot has no x-axis ticks or position labels. The kinetic heatmap has
   no time axis, no position axis and no colour bar; its rows are snapshots and are not evenly spaced in time. The
   kinetic comparison plot has no x ticks. The dot plot has no legend for black vs teal and no hover read-out.
   *Fix:* add tick axes, a viridis colour bar with a "simulated paired probability" title, and
   snapshot time labels on the heatmap rows.
8. **Contrast and colour-only encodings.**
   - White nucleotide letters on viridis-yellow circles are about 1.1:1 and unreadable. *Fix:* pick black or white text
     from the luminance of the fill.
   - The dashed loop-loop colour `#6b4fa3` is hard-coded and nearly invisible in dark mode (`dark_structure.png`).
   - The dot plot canvas, the PNG export background and the footprint grey are hard-coded light colours.
   - Exon/intron (blue/orange) and kinetic junctions use colour only. Add a pattern or dash, or a text track.
9. **Keyboard and screen-reader access is weak.**
   - Tabs lack `role="tab"`/`aria-selected`.
   - Alternative-table rows, nucleotide circles and sequence-navigation letters are click-only and cannot be focused.
   - Zoom/pan works only with the mouse wheel and drag; there are no +/- buttons and no keyboard handling.
   - The kinetic stage slider has no visible label for its value (only the adjacent text).
   *Fix:* add buttons or `tabindex` with key handlers, zoom buttons, and ARIA roles.
10. **The Vienna export has a placeholder ensemble line.** The second structure line is all dots `[-33.88]`, where RNAfold
   writes the pseudo-bracket ensemble string. A parser would read it as "all unpaired". *Fix:* emit
   `fc.pf()`'s pseudo-bracket structure, or drop the line and say so in a comment.

### Low
11. The splice-site window definitions (5'SS −3..+6, 3'SS −20..+1) appear only in code. Show them in the per-nt tab. Also warn
    when the annotated intron is not GU…AG: the demo intron 21-40 is CU…GA and gets no warning.
12. The cluster "Centroid ΔG" sits next to "fraction of samples". The centroid of the 52.6 % cluster has a Boltzmann probability
    of 7e-4 (alternatives CSV). Add a tooltip saying the centroid is a representative structure, not the population's dominant
    structure.
13. The dot plot is fixed at 640 px with no zoom. At the 3000-nt limit each nucleotide gets about 0.2 px, which makes it unusable.
14. Some layouts have backbone spacing down to 5.6 units (alt 3), below the 10.4 units needed for r = 5.2 circles not to overlap.

## Honesty and labelling (predicted vs measured vs simulated)
Good overall:
- Every result has evidence-class and ensemble-type banners.
- The alternatives method text says fractions are "equilibrium (thermodynamic-model) probability, not measured populations".
- Kinetic outputs say "SIMULATED", and the validation note says kinetic predictors "did not outperform equilibrium folding".
- The scenario A−B difference is called "simulated scenario difference, not an observed effect".
- Reactivities are labelled MEASURED (user supplied).
- The calibrated colouring is opt-in, with its caveat shown.

Exceptions: issue 1 (false "measured" label), issues 3-4 (loop-loop overlay overstates and contradicts), and issue 5
(equilibrium hint on the kinetic page). The cluster table could still be read as conformer populations. I suggest
renaming the column "Model probability mass (from samples)".

## Section 8 checklist
| Requirement | Status |
|---|---|
| Input: sequence, FASTA, multiple sequences | Met (record selector) |
| Input: transcript IDs, genomic coordinates, context | **Not met** |
| Input: intron/exon annotations, probing constraints | Met |
| Input: measured kinetics | Partial: accepted, but *any* value becomes "measured" (issue 1) |
| Required vs optional marked; defaults disclosed | Mostly met (required tag, "optional" sections, prior defaults in labels) |
| Modes listed only if implemented | Met. The constrained mode is shown as "not benchmarked" |
| Comparative kinetic scenarios | Partial: A vs B on one plot, B button fragile (issue 5) |
| 2D view: labels, pairs, stems, highlight, intron/exon, splice sites, probability overlay, legend, SVG/PNG, zoom/pan, region selection, sequence navigation | Met. Zoom is mouse-only. "Region selection" is a highlight text box only |
| Genuine mountain plot + ensemble-aware variant | Met and verified |
| Outputs: dot-bracket, Vienna, bpp table, CT, JSON, per-nt CSV | Met (Vienna ensemble line is a placeholder, issue 10) |
| Output: FASTA | Partial: the API supports `fasta` and the bundle, but there is no UI button |
| Alternatives ranked, scored, differences, per-nt prob, uncertain regions, summaries | Mostly met: ranking, CI, ΔG, bp distance, diff highlighting, entropy colouring |
| Competing helices listed explicitly; per-cluster per-nt probabilities | **Not met**: competition is visible only as bold characters |
| Label sampling vs kinetic vs experimental vs model alternatives | Met for sampling, model and kinetic |
| Transcription/splicing trajectory labelled simulated | Met |
| Provenance: input, version, config, kinetic assumptions, constraints, seed, run id, timestamp, warnings; bundle | Met (Run & export tab, bundle, SVG `<desc>`) |
| 5.9: time-dependent ensemble, transitions, uncertainty | Partial: shows a heatmap, snapshot states and timing realisations, but no transition/pathway view and no spread across realisations |

## Recommended fix order
Issue 1, then 2+3 (one UI-side filter plus a backend constraint), then 5, then 4 (modelling review), then 6, then 7-9, then the rest.
