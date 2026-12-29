import time, json
from rnakf.prediction.kinetic_mode import KineticRequest, predict_kinetic
seq = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACCACUUCGGUCUCGGGACCAAGAAAUCCCGGCUC" * 2
t = time.time()
r = predict_kinetic(KineticRequest(sequence=seq, introns=[(60, 130)], intron_half_lives_min=[0.2], n_draws=2))
print(round(time.time() - t, 1), "s", len(json.dumps(r)) // 1024, "KB")
for d in r["draws"]:
    print(d["draw"], d["splice_times_s"], len(d["snapshots"]), d["snapshots"][-1]["event"], d["snapshots"][-1]["length"])
print(r["run"]["warnings"])
