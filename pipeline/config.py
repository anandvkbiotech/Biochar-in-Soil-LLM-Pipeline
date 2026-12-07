from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent

def load_env():
    envp = ROOT / ".env"
    if envp.exists():
        for line in envp.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

load_env()

CORPUS_DB = Path(os.environ.get(
    "CORPUS_DB",
    ROOT.parent / "canonical_corpus_exports" / "biochar_canonical_final.duckdb",
))
OUTPUT_DIR = ROOT / "outputs"
LABELS_DB = Path(os.environ.get("LABELS_DB", OUTPUT_DIR / "biochar_labels.duckdb"))
OUTPUT_DIR.mkdir(exist_ok=True)

if os.environ.get("OPENROUTER_API_KEY"):
    PROVIDER = "openrouter"
    BASE_URL = "https://openrouter.ai/api/v1"
    API_KEY  = os.environ["OPENROUTER_API_KEY"]
    MODEL    = os.environ.get("MODEL", "anthropic/claude-haiku-4.5")
    EXTRA_HEADERS = {
        "HTTP-Referer": "https://localhost/biochar-slr",
        "X-Title": "Biochar-in-Soil SLR",
    }
else:
    PROVIDER = "deepseek-direct"
    BASE_URL = "https://api.deepseek.com"
    API_KEY  = os.environ.get("DEEPSEEK_API_KEY", "")
    MODEL    = os.environ.get("MODEL", "deepseek-chat")
    EXTRA_HEADERS = {}

PILOT_SIZE = int(os.environ.get("PILOT_SIZE", "150"))
RATE_LIMIT_RPS = float(os.environ.get("RATE_LIMIT_RPS", "4"))
MAX_RETRIES = int(os.environ.get("MAX_RETRIES", "4"))
TEMPERATURE = float(os.environ.get("TEMPERATURE", "0"))
SAMPLE_SEED = 42

PRICE_IN_CACHE_MISS = 0.14
PRICE_IN_CACHE_HIT  = 0.0028
PRICE_OUT           = 0.28

MODEL_PRICING = {
    "anthropic/claude-haiku-4.5":   {"in": 1.00,  "out": 5.00},
    "anthropic/claude-sonnet-4.6":  {"in": 3.00,  "out": 15.00},
    "anthropic/claude-opus-4.6":    {"in": 15.00, "out": 75.00},
    "openai/gpt-5-mini":            {"in": 0.30,  "out": 2.40},
    "openai/gpt-5":                 {"in": 5.00,  "out": 15.00},
    "google/gemini-2.5-pro":        {"in": 1.25,  "out": 10.00},
    "deepseek/deepseek-chat":       {"in": 0.14,  "out": 0.28},
}

def price_for(model_full_name):
    return (
        MODEL_PRICING.get(model_full_name, {}).get("in",  PRICE_IN_CACHE_MISS),
        MODEL_PRICING.get(model_full_name, {}).get("out", PRICE_OUT),
    )
