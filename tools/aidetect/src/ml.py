"""Minimal sparse logistic regression and evaluation, standard library only.

Samples are dicts {feature_name: value}. Missing keys are zero, so marker
features cost nothing when they do not fire.
"""
import math
import random


def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def fit_scaler(samples, names):
    """Mean and standard deviation per feature, for standardisation."""
    n = len(samples)
    mean = {k: 0.0 for k in names}
    for s in samples:
        for k, v in s.items():
            if k in mean:
                mean[k] += v
    for k in mean:
        mean[k] /= max(n, 1)
    var = {k: 0.0 for k in names}
    for s in samples:
        for k in names:
            d = s.get(k, 0.0) - mean[k]
            var[k] += d * d
    sd = {}
    for k in names:
        sd[k] = math.sqrt(var[k] / max(n - 1, 1)) or 1.0
    return {"mean": mean, "sd": sd}


def scale(sample, scaler, names):
    mean, sd = scaler["mean"], scaler["sd"]
    out = {}
    for k in names:
        v = sample.get(k, 0.0)
        z = (v - mean[k]) / sd[k]
        if z:
            out[k] = z
    return out


def train_logreg(X, y, names, l2=1.0, epochs=120, lr=0.3, seed=7, verbose=False):
    """AdaGrad on the logistic loss. X: list of scaled sparse dicts."""
    rng = random.Random(seed)
    w = {k: 0.0 for k in names}
    b = 0.0
    g2 = {k: 1e-8 for k in names}
    gb2 = 1e-8
    n = len(X)
    idx = list(range(n))
    for ep in range(epochs):
        rng.shuffle(idx)
        loss = 0.0
        for i in idx:
            x = X[i]
            z = b
            for k, v in x.items():
                z += w[k] * v
            p = sigmoid(z)
            err = p - y[i]
            loss += -(y[i] * math.log(max(p, 1e-12)) + (1 - y[i]) * math.log(max(1 - p, 1e-12)))
            for k, v in x.items():
                g = err * v + (l2 / n) * w[k]
                g2[k] += g * g
                w[k] -= lr * g / math.sqrt(g2[k])
            gb2 += err * err
            b -= lr * err / math.sqrt(gb2)
        if verbose and (ep + 1) % 20 == 0:
            print("    epoch {:3d}  loss {:.4f}".format(ep + 1, loss / n))
    return w, b


def predict(sample_scaled, w, b):
    z = b
    for k, v in sample_scaled.items():
        z += w.get(k, 0.0) * v
    return sigmoid(z), z


def auc(scores, labels):
    pairs = sorted(zip(scores, labels))
    pos = sum(labels)
    neg = len(labels) - pos
    if pos == 0 or neg == 0:
        return float("nan")
    # rank-based (handles ties by average rank)
    ranks = {}
    i = 0
    rank_sum_pos = 0.0
    while i < len(pairs):
        j = i
        while j + 1 < len(pairs) and pairs[j + 1][0] == pairs[i][0]:
            j += 1
        avg_rank = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            if pairs[k][1] == 1:
                rank_sum_pos += avg_rank
        i = j + 1
    return (rank_sum_pos - pos * (pos + 1) / 2.0) / (pos * neg)


def metrics_at(scores, labels, thr):
    tp = fp = tn = fn = 0
    for s, y in zip(scores, labels):
        if s >= thr:
            if y == 1:
                tp += 1
            else:
                fp += 1
        else:
            if y == 1:
                fn += 1
            else:
                tn += 1
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    fpr = fp / (fp + tn) if fp + tn else 0.0
    acc = (tp + tn) / max(len(labels), 1)
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return {"tp": tp, "fp": fp, "tn": tn, "fn": fn, "precision": prec,
            "recall": rec, "fpr": fpr, "accuracy": acc, "f1": f1}


def threshold_for_fpr(scores, labels, target_fpr):
    """Lowest threshold whose false-positive rate on label 0 is <= target."""
    neg = sorted((s for s, y in zip(scores, labels) if y == 0), reverse=True)
    if not neg:
        return 0.5
    k = int(len(neg) * target_fpr)
    k = min(max(k, 0), len(neg) - 1)
    return neg[k]
