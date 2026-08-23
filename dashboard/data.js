window.DRIFT = {
  "generated": "2026-08-23T09:12:51Z",
  "runtime_seconds": 694.4,
  "corpus": {
    "total_abstracts": 367814,
    "categories": [
      "cs.CL",
      "cs.LG"
    ],
    "n_periods": 8,
    "periods": [
      {
        "period": 0,
        "abstracts": 45976,
        "start": "1994-04",
        "end": "2019-06",
        "span_months": 302
      },
      {
        "period": 1,
        "abstracts": 45976,
        "start": "2019-06",
        "end": "2021-01",
        "span_months": 19
      },
      {
        "period": 2,
        "abstracts": 45976,
        "start": "2021-01",
        "end": "2022-06",
        "span_months": 17
      },
      {
        "period": 3,
        "abstracts": 45976,
        "start": "2022-06",
        "end": "2023-08",
        "span_months": 14
      },
      {
        "period": 4,
        "abstracts": 45976,
        "start": "2023-08",
        "end": "2024-07",
        "span_months": 11
      },
      {
        "period": 5,
        "abstracts": 45976,
        "start": "2024-07",
        "end": "2025-04",
        "span_months": 9
      },
      {
        "period": 6,
        "abstracts": 45976,
        "start": "2025-04",
        "end": "2026-01",
        "span_months": 9
      },
      {
        "period": 7,
        "abstracts": 45982,
        "start": "2026-01",
        "end": "2026-08",
        "span_months": 7
      }
    ],
    "yearly_counts": {
      "1994": 222,
      "1995": 224,
      "1996": 202,
      "1997": 165,
      "1998": 115,
      "1999": 74,
      "2000": 154,
      "2001": 95,
      "2002": 101,
      "2003": 76,
      "2004": 89,
      "2005": 86,
      "2006": 124,
      "2007": 147,
      "2008": 196,
      "2009": 306,
      "2010": 414,
      "2011": 588,
      "2012": 1540,
      "2013": 1695,
      "2014": 2171,
      "2015": 3086,
      "2016": 4939,
      "2017": 7266,
      "2018": 13449,
      "2019": 22800,
      "2020": 30659,
      "2021": 32493,
      "2022": 35348,
      "2023": 43064,
      "2024": 54768,
      "2025": 64113,
      "2026": 47045
    }
  },
  "seeds_per_period": 3,
  "drift": {
    "null_mean": 0.052,
    "null_sd": 0.0155,
    "threshold": 0.0829,
    "terms": [
      {
        "term": "diffusion",
        "observed_drift": 0.6535,
        "seed_noise": 0.0932,
        "excess": 0.5603,
        "significant": true
      },
      {
        "term": "foundation",
        "observed_drift": 0.437,
        "seed_noise": 0.0581,
        "excess": 0.3788,
        "significant": true
      },
      {
        "term": "scaling",
        "observed_drift": 0.3599,
        "seed_noise": 0.0616,
        "excess": 0.2983,
        "significant": true
      },
      {
        "term": "bert",
        "observed_drift": 0.3536,
        "seed_noise": 0.0528,
        "excess": 0.3008,
        "significant": true
      },
      {
        "term": "alignment",
        "observed_drift": 0.343,
        "seed_noise": 0.0659,
        "excess": 0.2771,
        "significant": true
      },
      {
        "term": "transformer",
        "observed_drift": 0.3017,
        "seed_noise": 0.0499,
        "excess": 0.2518,
        "significant": true
      },
      {
        "term": "attention",
        "observed_drift": 0.2991,
        "seed_noise": 0.0485,
        "excess": 0.2506,
        "significant": true
      },
      {
        "term": "token",
        "observed_drift": 0.2907,
        "seed_noise": 0.0367,
        "excess": 0.2539,
        "significant": true
      },
      {
        "term": "reward",
        "observed_drift": 0.2824,
        "seed_noise": 0.0547,
        "excess": 0.2277,
        "significant": true
      },
      {
        "term": "agent",
        "observed_drift": 0.2573,
        "seed_noise": 0.0339,
        "excess": 0.2234,
        "significant": true
      },
      {
        "term": "generative",
        "observed_drift": 0.2091,
        "seed_noise": 0.0336,
        "excess": 0.1755,
        "significant": true
      },
      {
        "term": "embedding",
        "observed_drift": 0.2047,
        "seed_noise": 0.0404,
        "excess": 0.1643,
        "significant": true
      },
      {
        "term": "inference",
        "observed_drift": 0.1882,
        "seed_noise": 0.0469,
        "excess": 0.1413,
        "significant": true
      }
    ],
    "n_significant": 13
  },
  "prediction": {
    "n_terms": 4000,
    "churn_spearman": 0.4687,
    "churn_p": 1.16e-217,
    "frequency_spearman": -0.1091,
    "frequency_p": 4.47e-12,
    "churn_beats_frequency": true
  }
};
