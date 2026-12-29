import time, json
from rnakf.prediction.pipeline import predict, PredictionRequest
from rnakf.export.formats import bundle_zip
seq = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACCACUUCGGUCUCGGGACCAAGAAAUCCCGGCUC" * 3
t = time.time(); r = predict(PredictionRequest(sequence=seq, n_samples=1000)); print("t", round(time.time() - t, 2))
print(r["mfe"], r["ensemble"])
for a in r["alternatives"]["clusters"]:
    print(a["rank"], a["cluster_fraction"], a["cluster_fraction_ci95"], a["energy"], a["bp_distance_to_mfe"])
print(len(json.dumps(r)), len(bundle_zip(r)))
