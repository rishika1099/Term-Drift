#!/usr/bin/env python3
"""Slice, embed, and analyse arXiv term drift against a seed-noise null.

    python3 run_drift.py                 # full pipeline (assumes shards downloaded)
    python3 run_drift.py --seeds 3       # seeds per period for the null

Stages:
  1  slice the corpus into equal-size periods (skipped if already done)
  2  train per-period word2vec, several seeds each, for the null
  3  measure drift vs the null, and test whether drift is predictable
"""
from __future__ import annotations

import argparse
import json
import os
import time

from drift.analyze import analyse_terms, predictive_test
from drift.config import CACHE, DASHBOARD, N_PERIODS, RESULTS, WATCH_TERMS
from drift.corpus import build_periods
from drift.embed import train_all


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seeds", type=int, default=3, help="seeds per period (>=2 for the null)")
    args = ap.parse_args()

    began = time.time()
    manifest_path = os.path.join(CACHE, "corpus_manifest.json")
    if not os.path.exists(manifest_path):
        print("[1/3] slicing corpus into equal-size periods", flush=True)
        manifest = build_periods()
    else:
        manifest = json.load(open(manifest_path))
        print(f"[1/3] using cached corpus: {manifest['total_abstracts']} abstracts", flush=True)

    print(f"[2/3] training word2vec: {N_PERIODS} periods x {args.seeds} seeds", flush=True)
    train_all(N_PERIODS, args.seeds)

    print("[3/3] measuring drift against the seed-noise null", flush=True)
    drift = analyse_terms(N_PERIODS, args.seeds, WATCH_TERMS)
    print(
        f"  null {drift['null_mean']:.3f} +/- {drift['null_sd']:.3f}; "
        f"{drift['n_significant']}/{len(drift['terms'])} watch terms drift beyond it",
        flush=True,
    )
    for row in drift["terms"][:8]:
        mark = "*" if row["significant"] else " "
        print(f"   {mark} {row['term']:<14} drift {row['observed_drift']:.3f}  noise {row['seed_noise']}", flush=True)

    print("  predictive test: does neighbourhood churn forecast drift?", flush=True)
    prediction = predictive_test(N_PERIODS, WATCH_TERMS)
    print(
        f"   churn rho {prediction['churn_spearman']:+.3f} vs frequency rho "
        f"{prediction['frequency_spearman']:+.3f} over {prediction['n_terms']} terms "
        f"({'churn wins' if prediction['churn_beats_frequency'] else 'frequency wins'})",
        flush=True,
    )

    payload = {
        "generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "runtime_seconds": round(time.time() - began, 1),
        "corpus": manifest,
        "seeds_per_period": args.seeds,
        "drift": drift,
        "prediction": prediction,
    }
    os.makedirs(RESULTS, exist_ok=True)
    os.makedirs(DASHBOARD, exist_ok=True)
    with open(os.path.join(RESULTS, "drift.json"), "w") as handle:
        json.dump(payload, handle, indent=2)
    with open(os.path.join(DASHBOARD, "data.js"), "w") as handle:
        handle.write("window.DRIFT = ")
        json.dump(payload, handle, indent=2)
        handle.write(";\n")
    print(f"\ndone in {time.time() - began:.1f}s -> results/drift.json", flush=True)


if __name__ == "__main__":
    main()
