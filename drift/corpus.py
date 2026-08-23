"""Slice the arXiv corpus into equal-SIZE periods. This is the decision that matters.

arXiv volume in cs.CL and cs.LG grows exponentially: 17 papers in 2010, tens of
thousands a year now. Slicing by equal calendar spans would put a few hundred
abstracts in an early bin and tens of thousands in a recent one, and the resulting
embeddings would differ mostly because one was estimated from far less text. That
manufactures "drift" out of sample size. So the corpus is instead cut into periods
holding an equal number of abstracts, and each period's calendar span is recorded
and reported. Early periods span many years; recent ones span months. That is the
honest shape of this data.
"""
from __future__ import annotations

import glob
import json
import os
import re
from collections import Counter

import pyarrow.parquet as pq

from .config import CACHE, CATEGORIES, N_PERIODS, RAW_GLOB

_TOKEN = re.compile(r"[a-z][a-z0-9\-]+")
_YEAR = re.compile(r"\b(19|20)\d{2}\b")
_MATH = re.compile(r"\$[^$]*\$")


def _first_date(versions) -> str | None:
    try:
        return str(versions[0]["created"])
    except Exception:
        return None


def _sort_key(created: str) -> str:
    """A sortable YYYYMM key from an arXiv 'created' string."""
    months = {m: f"{i:02d}" for i, m in enumerate(
        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
    year = _YEAR.search(created)
    month = next((months[m] for m in months if m in created), "00")
    return f"{year.group(0) if year else '0000'}{month}"


def tokenize(abstract: str) -> list:
    """Lowercase word tokens, with LaTeX math stripped so $x$ does not become vocabulary."""
    text = _MATH.sub(" ", abstract.lower())
    return _TOKEN.findall(text)


def _wanted(categories) -> bool:
    return isinstance(categories, str) and any(c in categories for c in CATEGORIES)


def build_periods(verbose: bool = True) -> dict:
    """Stream every shard, keep in-scope abstracts, and cut into equal-size periods."""
    records = []  # (sort_key, tokens)
    files = sorted(glob.glob(RAW_GLOB))
    for fi, path in enumerate(files):
        table = pq.read_table(path, columns=["categories", "versions", "abstract"]).to_pydict()
        for cat, ver, abstract in zip(table["categories"], table["versions"], table["abstract"]):
            if not _wanted(cat) or not isinstance(abstract, str):
                continue
            created = _first_date(ver)
            if not created:
                continue
            tokens = tokenize(abstract)
            if len(tokens) >= 20:
                records.append((_sort_key(created), tokens))
        if verbose:
            print(f"  shard {fi + 1}/{len(files)}: {len(records)} abstracts so far", flush=True)

    records.sort(key=lambda r: r[0])
    n = len(records)
    per = n // N_PERIODS
    os.makedirs(os.path.join(CACHE, "periods"), exist_ok=True)

    manifest = []
    for p in range(N_PERIODS):
        lo = p * per
        hi = n if p == N_PERIODS - 1 else (p + 1) * per
        chunk = records[lo:hi]
        keys = [k for k, _ in chunk]
        out_path = os.path.join(CACHE, "periods", f"period_{p:02d}.txt")
        with open(out_path, "w") as sink:
            for _, tokens in chunk:
                sink.write(" ".join(tokens) + "\n")
        manifest.append(
            {
                "period": p,
                "abstracts": len(chunk),
                "start": _human(keys[0]),
                "end": _human(keys[-1]),
                "span_months": _span_months(keys[0], keys[-1]),
            }
        )
        if verbose:
            m = manifest[-1]
            print(f"  period {p}: {m['abstracts']} abstracts, {m['start']} to {m['end']} ({m['span_months']} months)", flush=True)

    yearly = Counter(k[:4] for k, _ in records)
    summary = {
        "total_abstracts": n,
        "categories": CATEGORIES,
        "n_periods": N_PERIODS,
        "periods": manifest,
        "yearly_counts": dict(sorted(yearly.items())),
    }
    with open(os.path.join(CACHE, "corpus_manifest.json"), "w") as handle:
        json.dump(summary, handle, indent=2)
    return summary


def _human(key: str) -> str:
    return f"{key[:4]}-{key[4:6]}" if len(key) >= 6 else key


def _span_months(a: str, b: str) -> int:
    ya, ma = int(a[:4]), int(a[4:6] or 0)
    yb, mb = int(b[:4]), int(b[4:6] or 0)
    return (yb - ya) * 12 + (mb - ma)


if __name__ == "__main__":
    build_periods()
