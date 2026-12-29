# Agent 04 — findings

Subagent sandbox blocked this file; full findings are in `reports/literature/rna_structure_tools_assessment.md`. Verified API snippets: `vienna_api_notes.md`; CoFold-like reimplementation: `scripts/cofold_like.py` (from CoFold lib/fold.c: s = a*exp(-d/tau) + 1 - a, a=0.5, tau=640; stabilising loop energies x s, destabilising x (2 - s)); DrTransformer 1.0 code-reviewed (no network/subprocess) and validated on its README example.
