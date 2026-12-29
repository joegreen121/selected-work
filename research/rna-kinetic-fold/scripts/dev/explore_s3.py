import RNA
from rnakf.kinetics.scenarios import Scenario, run, rc, helix_pairs
from rnakf.kinetics.cotrans import KineticConfig
def wob(x):  # partner using G-U wobbles opposite G
    return x[::-1].translate(str.maketrans("ACGU", "UGUA"))  # G->U pairs (wobble) for G; C->G; A->U; U->A
for core in ["GGUGGUGGUGGU", "GGAGGUGGAGGUGG", "GGGUGGGUGGGUGG"]:
    loc = wob(core)
    s = core + "GAAA" + loc + "A" * 30 + rc(core)
    n = len(core)
    sc = Scenario("S3", "", "", s, helix_pairs(1, 2 * n + 4, n), helix_pairs(1, len(s), n), post_s=60)
    r = run(sc)
    tr = r["trajectory"]
    print(core, "mfe", RNA.fold(s)[1], "end-of-tx alt", round(tr[-2]["alternative"], 3), "after60 alt", round(tr[-1]["alternative"], 3),
          "local", round(tr[-1]["local"], 3), "eq", {k: round(v, 2) for k, v in r["equilibrium_final_molecule"].items()})
