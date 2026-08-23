import hashlib, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache")
RESULTS = os.path.join(ROOT, "results")
DASHBOARD = os.path.join(ROOT, "dashboard")
RAW_GLOB = os.path.join(CACHE, "raw", "data", "*.parquet")

CATEGORIES = ("cs.CL", "cs.LG")
N_PERIODS = 8            # equal-size periods
EMBED_DIM = 100
EMBED_WINDOW = 5
EMBED_MIN_COUNT = 30    # a term must appear this often in a period to get a vector
EMBED_EPOCHS = 5
SEED_LABEL = "term-drift/v1"

# Terms whose meaning we expect to have moved in ML over this window.
WATCH_TERMS = ["transformer", "attention", "prompt", "agent", "alignment",
               "hallucination", "diffusion", "embedding", "token", "generative",
               "bert", "scaling", "foundation", "reward", "inference"]

def seed(label: str) -> int:
    return int(hashlib.md5(f"{SEED_LABEL}:{label}".encode()).hexdigest()[:8], 16)
