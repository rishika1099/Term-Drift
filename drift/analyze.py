"""Measure drift against a seed-noise null, and test whether it is predictable.

Two questions, in order:

  1  Which terms actually drift? A term's cosine movement across adjacent periods is
     only real if it exceeds the movement seen between two independent seeds of the
     SAME period. The seed pairs give a per-term null, and a term drifts only when
     its cross-period distance sits well outside that null.

  2  Can drift be predicted? Given a term's neighbourhood churn in early periods,
     can we predict whether it drifts in the final, held-out period? A frequency-
     change baseline is the obvious rival a sceptic proposes, so it is reported
     alongside. If churn does not beat frequency change, the honest answer is no.
"""
from __future__ import annotations

import numpy as np

from .align import align, drift_distance, shared_vocabulary
from .embed import load_model


def _neighbours(model, word: str, k: int = 25) -> set:
    if word not in model.wv:
        return set()
    return {w for w, _ in model.wv.most_similar(word, topn=k)}


def seed_null(models_by_seed: list, terms: list) -> dict:
    """Per-term within-period distance between two seeds, aligned. The noise floor."""
    if len(models_by_seed) < 2:
        return {}
    m0, m1 = models_by_seed[0], models_by_seed[1]
    anchors = shared_vocabulary(m0, m1)
    rotation = align(m0, m1, anchors)
    null = {}
    for term in terms:
        d = drift_distance(m0, m1, term, rotation)
        if d is not None:
            null[term] = d
    return null


def cross_period_drift(model_a, model_b, terms: list) -> dict:
    anchors = shared_vocabulary(model_a, model_b)
    rotation = align(model_a, model_b, anchors)
    return {t: drift_distance(model_a, model_b, t, rotation) for t in terms}


def neighbourhood_churn(model_a, model_b, term: str, k: int = 25) -> float | None:
    """Fraction of a term's top-k neighbours that changed between two periods."""
    na, nb = _neighbours(model_a, term, k), _neighbours(model_b, term, k)
    if not na or not nb:
        return None
    return 1.0 - len(na & nb) / len(na | nb)


def analyse_terms(n_periods: int, seeds_per_period: int, watch_terms: list) -> dict:
    first_last = (0, n_periods - 1)
    m_first = load_model(first_last[0], 0)
    m_last = load_model(first_last[1], 0)

    # Terms present across the whole span, so drift is defined for them.
    span_vocab = [t for t in watch_terms if t in m_first.wv and t in m_last.wv]

    # Within-period null from seeds of the first period.
    seeds_first = [load_model(0, s) for s in range(seeds_per_period)]
    null = seed_null(seeds_first, span_vocab)

    # Cross-period drift from first to last.
    observed = cross_period_drift(m_first, m_last, span_vocab)

    # A term "really drifts" if its observed distance exceeds the null by a margin.
    null_values = [v for v in null.values() if v is not None]
    null_mean = float(np.mean(null_values)) if null_values else 0.0
    null_sd = float(np.std(null_values)) if null_values else 0.0
    threshold = null_mean + 2 * null_sd

    rows = []
    for term in span_vocab:
        obs = observed.get(term)
        base = null.get(term)
        if obs is None:
            continue
        rows.append(
            {
                "term": term,
                "observed_drift": round(obs, 4),
                "seed_noise": round(base, 4) if base is not None else None,
                "excess": round(obs - (base if base is not None else null_mean), 4),
                "significant": bool(obs > threshold),
            }
        )
    rows.sort(key=lambda r: -r["observed_drift"])
    return {
        "null_mean": round(null_mean, 4),
        "null_sd": round(null_sd, 4),
        "threshold": round(threshold, 4),
        "terms": rows,
        "n_significant": sum(1 for r in rows if r["significant"]),
    }


def predictive_test(n_periods: int, watch_terms: list) -> dict:
    """Predict last-period drift from earlier-period churn, vs a frequency baseline.

    For every shared term (not just the watch list, so there is enough signal), the
    features are neighbourhood churn over the early periods; the target is whether the
    term drifts more than the median in the final held-out step. Churn is compared to
    a frequency-change baseline via rank correlation with the held-out drift.
    """
    from scipy.stats import spearmanr

    early_a = load_model(0, 0)
    early_b = load_model(max(1, n_periods - 3), 0)
    late_a = load_model(n_periods - 2, 0)
    late_b = load_model(n_periods - 1, 0)

    shared = list(set(early_a.wv.key_to_index) & set(early_b.wv.key_to_index)
                  & set(late_a.wv.key_to_index) & set(late_b.wv.key_to_index))
    # Restrict to reasonably frequent terms so churn is stable.
    shared = [w for w in shared if early_a.wv.get_vecattr(w, "count") >= 50][:4000]

    held_out = cross_period_drift(late_a, late_b, shared)
    churn = {w: neighbourhood_churn(early_a, early_b, w) for w in shared}
    freq_change = {}
    for w in shared:
        c0 = early_a.wv.get_vecattr(w, "count")
        c1 = late_b.wv.get_vecattr(w, "count") if w in late_b.wv else 0
        freq_change[w] = abs(np.log((c1 + 1) / (c0 + 1)))

    usable = [w for w in shared if held_out.get(w) is not None and churn.get(w) is not None]
    y = np.array([held_out[w] for w in usable])
    x_churn = np.array([churn[w] for w in usable])
    x_freq = np.array([freq_change[w] for w in usable])

    churn_r, churn_p = spearmanr(x_churn, y)
    freq_r, freq_p = spearmanr(x_freq, y)
    return {
        "n_terms": len(usable),
        "churn_spearman": round(float(churn_r), 4),
        "churn_p": float(f"{churn_p:.2e}"),
        "frequency_spearman": round(float(freq_r), 4),
        "frequency_p": float(f"{freq_p:.2e}"),
        "churn_beats_frequency": bool(abs(churn_r) > abs(freq_r)),
    }
