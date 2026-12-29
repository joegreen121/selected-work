import time, numpy as np
from rnakf.kinetics.cotrans import simulate, KineticConfig, paired_probability
from rnakf.kinetics.timing import TranscriptionScenario
from rnakf.splicing.kinetics import SplicingScenario, IntronKinetics
seq = ("GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACCACUUCGGUCUCGGGACCAAGAAAUCCCGGCUC"*2)
n=len(seq)
tsc = TranscriptionScenario(rate_sigma_ln=0)
ssc = SplicingScenario(introns=[IntronKinetics(60, 130, t_half_min=0.05)])
for label, s in [("no splicing", None), ("splicing", ssc)]:
    t=time.time(); tr = simulate(seq, tsc, s, KineticConfig()); dt=time.time()-t
    last=tr.snapshots[-1]
    print(label, f"{dt:.1f}s", len(tr.snapshots), "snaps; final len", last.length, "states", len(last.states), "splice", tr.splice_times)
    for st,e,w in sorted(last.states, key=lambda x:-x[2])[:3]: print(f"  {w:.3f} {e:7.2f} {st}")
    print("  events:", [x.event for x in tr.snapshots if x.event.startswith("splice")], "max pruned", max(x.pruned_mass for x in tr.snapshots))
