"""Orthogonal Procrustes alignment between period embedding spaces.

Two word2vec spaces trained independently are only comparable up to rotation, so a
term's raw cosine movement between periods is meaningless until the spaces are
aligned. Procrustes finds the orthogonal rotation that best maps one space onto
another over a shared anchor vocabulary, without distorting distances within either
(Hamilton, Leskovec and Jurafsky, 2016). The anchor set is deliberately the most
frequent shared terms, on the assumption that the bulk of the vocabulary is stable
and only a minority drifts.
"""
from __future__ import annotations

import numpy as np


def shared_vocabulary(model_a, model_b, top: int = 8000) -> list:
    """Frequent terms present in both spaces, ranked by summed corpus frequency."""
    common = set(model_a.wv.key_to_index) & set(model_b.wv.key_to_index)
    scored = [(model_a.wv.get_vecattr(w, "count") + model_b.wv.get_vecattr(w, "count"), w) for w in common]
    scored.sort(reverse=True)
    return [w for _, w in scored[:top]]


def procrustes(source_vectors: np.ndarray, target_vectors: np.ndarray) -> np.ndarray:
    """Orthogonal matrix R minimising ||source R - target||, via SVD."""
    product = source_vectors.T @ target_vectors
    u, _, vt = np.linalg.svd(product)
    return u @ vt


def align(model_source, model_target, anchors: list) -> np.ndarray:
    """Return the rotation that maps the source space onto the target space."""
    src = np.array([model_source.wv[w] for w in anchors])
    tgt = np.array([model_target.wv[w] for w in anchors])
    return procrustes(src, tgt)


def rotated_vector(model, word: str, rotation: np.ndarray) -> np.ndarray:
    return model.wv[word] @ rotation


def drift_distance(model_source, model_target, word: str, rotation: np.ndarray) -> float | None:
    """Cosine distance of a term between two aligned periods."""
    if word not in model_source.wv or word not in model_target.wv:
        return None
    a = rotated_vector(model_source, word, rotation)
    b = model_target.wv[word]
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return None
    return float(1.0 - (a @ b) / denom)
