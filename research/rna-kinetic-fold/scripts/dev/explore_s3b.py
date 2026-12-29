import RNA
from rnakf.kinetics.scenarios import Scenario, run, rc, helix_pairs
for core, k in [("GGCGGCGGCGGC", 3), ("GGCGGCGGCGGC", 4), ("GCGGCGGCGGCGGC", 4), ("GGGCGGGCGGGCGG", 5)]:
    gs = [i for i, c in enumerate(core) if c == "G"]; wob_idx = gs[::max(1, len(gs) // k)][:k]
    p = list(rc(core))  # partner, 5'->3'; position k in partner pairs with core[n-1-k]
    n = len(core)
    for i in wob_idx:  # core index i (a G) gets a U partner instead of C
        assert core[i] == "G"; p[n - 1 - i] = "U"
    loc = "".join(p)
    s = core + "GAAA" + loc + "A" * 30 + rc(core)
    sc = Scenario("S3", "", "", s, helix_pairs(1, 2 * n + 4, n), helix_pairs(1, len(s), n), post_s=60)
    r = run(sc); tr = r["trajectory"]
    print(core, wob_idx, "end-tx loc/alt", round(tr[-2]["local"], 2), round(tr[-2]["alternative"], 2),
          "after60 loc/alt", round(tr[-1]["local"], 2), round(tr[-1]["alternative"], 2), "eq", {k: round(v, 2) for k, v in r["equilibrium_final_molecule"].items()})
