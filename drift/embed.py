"""Per-period word2vec, trained several times per period for the null.

Each period gets its own embedding space. The multiple seeds per period are not a
luxury: they are the null distribution. Re-training the same period's abstracts
under a different random seed produces a slightly different space, and the apparent
"drift" of a term between two seeds of the SAME period is drift that is really just
estimation noise. Alignment and significance testing both lean on these seeds, so
they are computed here and cached.
"""
from __future__ import annotations

import os

from gensim.models import Word2Vec

from .config import (
    CACHE,
    EMBED_DIM,
    EMBED_EPOCHS,
    EMBED_MIN_COUNT,
    EMBED_WINDOW,
    seed,
)


class PeriodCorpus:
    """Streams one period's tokenised abstracts from disk, so nothing is held in RAM twice."""

    def __init__(self, path: str):
        self.path = path

    def __iter__(self):
        with open(self.path) as handle:
            for line in handle:
                yield line.split()


def train_period(period: int, seed_index: int) -> Word2Vec:
    path = os.path.join(CACHE, "periods", f"period_{period:02d}.txt")
    return Word2Vec(
        sentences=PeriodCorpus(path),
        vector_size=EMBED_DIM,
        window=EMBED_WINDOW,
        min_count=EMBED_MIN_COUNT,
        workers=4,
        sg=1,  # skip-gram, better for the rarer technical terms we care about
        epochs=EMBED_EPOCHS,
        seed=seed(f"period/{period}/seed/{seed_index}"),
    )


def model_path(period: int, seed_index: int) -> str:
    return os.path.join(CACHE, "models", f"period_{period:02d}_seed_{seed_index}.model")


def train_all(n_periods: int, seeds_per_period: int, verbose: bool = True) -> None:
    os.makedirs(os.path.join(CACHE, "models"), exist_ok=True)
    for period in range(n_periods):
        for s in range(seeds_per_period):
            out = model_path(period, s)
            if os.path.exists(out):
                continue
            model = train_period(period, s)
            model.save(out)
            if verbose:
                print(f"  period {period} seed {s}: {len(model.wv)} terms", flush=True)


def load_model(period: int, seed_index: int) -> Word2Vec:
    return Word2Vec.load(model_path(period, seed_index))
