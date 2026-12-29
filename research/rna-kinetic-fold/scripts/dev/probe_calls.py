import sys, RNA
seq = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACC"
md = RNA.md(); md.uniq_ML = 1
fc = RNA.fold_compound(seq, md)
s, e = fc.mfe(); fc.exp_params_rescale(e); fc.pf()
step = sys.argv[1]
if step == "bpp": print(len(fc.bpp()))
if step == "mea": print(fc.MEA())
if step == "cent": print(fc.centroid())
if step == "prs": print(fc.pr_structure(s))
if step == "mbd": print(fc.mean_bp_distance())
if step == "pb": RNA.init_rand(1); print(len(fc.pbacktrack(100)))
if step == "nav": print(len(RNA.naview_xy_coordinates(s)))
if step == "simple": print(len(RNA.simple_xy_coordinates(s)))
if step == "eval": print(fc.eval_structure(s))
