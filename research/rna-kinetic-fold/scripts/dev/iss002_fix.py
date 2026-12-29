import pandas as pd, RNA
d = pd.read_parquet("data/raw/hf_multimolecule_archiveii/test.parquet")
seq = d[d.id == "group_II_intron-a.I2.m.S.obliquus.B.LSU.2455"].sequence.iloc[0]
for mode in ("mfe", "G", "G_sfact"):
    md = RNA.md(); md.uniq_ML = 1
    if mode == "G_sfact": md.sfact = 1.02
    fc = RNA.fold_compound(seq, md)
    s, e = fc.mfe(); fc.exp_params_rescale(e)
    _, G = fc.pf()
    if mode.startswith("G"):
        fc.exp_params_rescale(G); _, G = fc.pf()
    RNA.init_rand(1)
    out = fc.pbacktrack(500)
    print(mode, len(out), round(G, 2))
