"""AUD-004: measured elongation rates outside the prior truncation bounds (0.3-6 kb/min)."""
import sys, numpy as np
from rnakf.kinetics.timing import TranscriptionScenario, sample_rates
med = float(sys.argv[1])
sc = TranscriptionScenario(rate_median_kb_min=med, rate_sigma_ln=0.1, rate_source="measured")
r = sample_rates(sc, 2000, np.random.default_rng(1)) * 60 / 1000
print(f"requested median {med} kb/min -> sampled median {np.median(r):.3f}, min {r.min():.3f}, max {r.max():.3f}")
