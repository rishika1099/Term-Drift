# Diachronic Term Drift

Catching a technical term in the act of changing meaning, established against a
proper noise null and tested on a held-out future period. Plotting word2vec
neighbours across time has been done since 2016; the two things that make a drift
claim credible, and that are usually skipped, are here: a null that says how much
"drift" is just estimation noise, and a predictive test on data the model never saw.

## The decision the project turns on

arXiv volume in cs.CL and cs.LG grew exponentially, from a few papers a year to tens
of thousands. Slicing the corpus by equal calendar spans would estimate the early
periods from far less text, and the resulting embeddings would differ mostly because
one was fit on less data, manufacturing drift out of sample size. So the 8 periods
each hold an equal 45,976 abstracts, and their spans shrink accordingly:

| Period | Span | Calendar |
|---|---|---|
| 0 | 302 months | 1994-04 to 2019-06 |
| 1 | 19 months | 2019-06 to 2021-01 |
| 2 | 17 months | 2021-01 to 2022-06 |
| 3 | 14 months | 2022-06 to 2023-08 |
| 4 | 11 months | 2023-08 to 2024-07 |
| 5 | 9 months | 2024-07 to 2025-04 |
| 6 | 9 months | 2025-04 to 2026-01 |
| 7 | 7 months | 2026-01 to 2026-08 |

The first period spans 302 months to gather the same abstract count the last gathers in 7.
Equal-year slicing would have been indefensible.

## Which terms drifted, and are they real?

Cosine movement from the first period to the last, after Procrustes alignment on the
frequent shared vocabulary. A term counts as drifting only if it exceeds the
seed-noise null: the movement between two independently seeded embeddings of the
*same* period, which is drift that is really just estimation noise. The null here is
0.052 +/- 0.015, and **all 13 of the 13 watched terms clear it.**

| Term | Observed drift | Seed noise | Significant |
|---|---|---|---|
| diffusion | 0.653 | 0.093 | yes |
| foundation | 0.437 | 0.058 | yes |
| scaling | 0.360 | 0.062 | yes |
| bert | 0.354 | 0.053 | yes |
| alignment | 0.343 | 0.066 | yes |
| transformer | 0.302 | 0.050 | yes |
| attention | 0.299 | 0.049 | yes |
| token | 0.291 | 0.037 | yes |

The movers make sense: *diffusion* (from a physical/mathematical process to image
generation) tops the list, followed by *foundation*, *scaling*, *bert*, *alignment*
(from sequence alignment to the AI sense), *transformer*, and *attention*.

## Is drift predictable?

The real test, on the held-out final period. For every sufficiently frequent term,
the feature is its neighbourhood churn over the earlier periods and the target is
whether it drifts in the last step. A frequency-change baseline is the obvious rival.

- **neighbourhood churn: Spearman ρ = 0.469** (p < 1e-200)
- frequency change: Spearman ρ = -0.109

Over 4,000 terms, churn predicts future drift decisively better than frequency
change. **Drift is forecastable, and not merely a reflection of how often a word is
used.** That is the result the "plot the neighbours" version never reaches, because it
never holds out a future to predict.

## Running it

```bash
pip install -r requirements.txt
python3 cache/fetch.py          # download the arXiv metadata shards (~3 GB, once)
python3 run_drift.py --seeds 3  # slice, train 8x3 embeddings, analyse
python3 -m http.server 8939 --directory dashboard
```

## Layout

```
run_drift.py              slice, embed, analyse, one command
drift/
  corpus.py               equal-size period slicing (the decision that matters)
  embed.py                per-period skip-gram, several seeds each for the null
  align.py                orthogonal Procrustes alignment
  analyze.py              drift vs the seed-noise null, and the predictive test
  config.py               categories, periods, watched terms, seeding
dashboard/                self-contained, no build step, no CDN
```
