"""Fit lognormal / gamma distributions to published gene-level Pol II elongation-rate tables.

Agent 02 (transcription kinetics), 2026-10-16. Reproducibility script for the
parameter recommendation in reports/literature/kinetic_measurements_review.md.

Inputs (downloaded from NCBI GEO FTP, untrusted data; parse only, never execute):
  GSE57116_velocity.xlsx.gz                       Fuchs et al. 2014 (HeLa, 4sUDRB-seq), col 'Velocity' kb/min
  GSE41324_MCF7.10-40m.regressionRate.tsv.gz      Danko et al. 2013 (MCF-7, E2 GRO-seq), col 'rate' kb/min
  GSE41323_AC16.regressionRate.tsv.gz             Danko et al. 2013 (AC16, TNFa GRO-seq), col 'rate' kb/min
  GSM13387xx_*DRB10m1_elongation_rates.txt.gz     Veloso et al. 2014 (BruDRB-seq, 5 lines), col index 9
      (no header; col 9 medians reproduce the paper's reported medians 1.25-1.75 kb/min when /1000,
       so col 9 is interpreted as bp/min - an inference, flagged in findings.md)

Usage:  python -I fit_rate_distributions.py data/raw/pol2_elongation_rates_geo
        (run 2026-10-16 with system Python 3.9.8, numpy 2.0.2, scipy 1.13.1, openpyxl 3.1.5;
         the project .env lacks openpyxl)
Output: one line per dataset; JSON to stdout at the end.
"""
import glob
import gzip
import io
import json
import os
import sys

import numpy as np
from scipy import stats


def load(d):
    out = {}
    import openpyxl  # only needed for the Fuchs table

    f = os.path.join(d, "GSE57116_velocity.xlsx.gz")
    if os.path.exists(f):
        wb = openpyxl.load_workbook(io.BytesIO(gzip.open(f).read()), read_only=True, data_only=True)
        rows = list(wb.worksheets[0].iter_rows(values_only=True))
        h = rows[0]
        iv = h.index("Velocity")
        out["Fuchs2014_HeLa_4sUDRB"] = [float(r[iv]) for r in rows[1:] if r[iv] is not None]
    for name, fn in [("Danko2013_MCF7_GROseq", "GSE41324_MCF7.10-40m.regressionRate.tsv.gz"),
                     ("Danko2013_AC16_GROseq", "GSE41323_AC16.regressionRate.tsv.gz")]:
        f = os.path.join(d, fn)
        if os.path.exists(f):
            lines = gzip.open(f, "rt").read().strip().split("\n")
            h = lines[0].split("\t")
            i = h.index("rate")
            out[name] = [float(l.split("\t")[i]) for l in lines[1:]]
    labels = {"nf": "HF1", "csb": "CS-B", "tmempty": "TM", "K562": "K562", "mcf7": "MCF-7"}
    for f in sorted(glob.glob(os.path.join(d, "GSM*_elongation_rates.txt.gz"))):
        tag = os.path.basename(f).split("_")[1].replace("DRB10m1", "")
        vals = [float(l.split("\t")[9]) / 1000.0 for l in gzip.open(f, "rt") if l.strip()]
        out["Veloso2014_%s_BruDRB" % labels.get(tag, tag)] = vals
    return out


def summarize(x):
    x = np.asarray(x, float)
    n_all = len(x)
    x = x[np.isfinite(x) & (x > 0)]
    lx = np.log(x)
    mu, sg = lx.mean(), lx.std(ddof=1)
    ks_ln = stats.kstest(lx, "norm", args=(mu, sg)).pvalue
    a, loc, sc = stats.gamma.fit(x, floc=0)
    ks_g = stats.kstest(x, "gamma", args=(a, 0, sc)).pvalue
    return dict(n=int(len(x)), n_dropped_nonpositive=int(n_all - len(x)),
                median=float(np.median(x)), mean=float(x.mean()), sd=float(x.std(ddof=1)),
                cv=float(x.std(ddof=1) / x.mean()), p05=float(np.percentile(x, 5)), p95=float(np.percentile(x, 95)),
                lognorm_mu=float(mu), lognorm_sigma=float(sg), lognorm_median=float(np.exp(mu)),
                ks_p_lognorm=float(ks_ln), gamma_shape=float(a), gamma_scale=float(sc), ks_p_gamma=float(ks_g))


def main():
    d = sys.argv[1]
    res = {k: summarize(v) for k, v in load(d).items()}
    for k, r in res.items():
        print("%-32s n=%5d median=%.2f mean=%.2f sd=%.2f cv=%.2f p05=%.2f p95=%.2f | LN mu=%.3f sigma=%.3f KSp=%.2g | "
              "gamma k=%.2f KSp=%.2g" % (k, r["n"], r["median"], r["mean"], r["sd"], r["cv"], r["p05"], r["p95"],
                                          r["lognorm_mu"], r["lognorm_sigma"], r["ks_p_lognorm"], r["gamma_shape"],
                                          r["ks_p_gamma"]))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
