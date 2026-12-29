import RNA, time
seq="GGGGCCCCAAAAGGGGAAAACCCC"
fc=RNA.fold_compound(seq)
a="((((....))))............"; b="............((((....))))"
print("E", fc.eval_structure(a), fc.eval_structure(b))
s=fc.path_findpath_saddle(a,b,4); print("saddle", s, type(s))
p=fc.path_findpath(a,b,4); print([ (x.s, x.en) for x in p][:3], len(p))
# constraint enforcing existing pairs
md=RNA.md(); fc2=RNA.fold_compound("GGGGCCCCAAAAGGGGAAAACCCCAAAGGGAAACCC",md)
fc2.hc_add_from_db("((((....))))........................", RNA.CONSTRAINT_DB_DEFAULT|RNA.CONSTRAINT_DB_ENFORCE_BP)
print(fc2.mfe())
L=300; import random; random.seed(1); sq="".join(random.choice("ACGU") for _ in range(L))
md3=RNA.md(); md3.uniq_ML=1; f=RNA.fold_compound(sq,md3); m,_=f.mfe(); f.exp_params_rescale(_); f.pf(); x=f.pbacktrack(2)
t=time.time()
for _ in range(20): f.path_findpath_saddle(m,x[0],4)
print("findpath 300nt ms", (time.time()-t)/20*1000, RNA.bp_distance(m,x[0]))
t=time.time(); RNA.fold(sq); print("fold ms",(time.time()-t)*1000)
