from __future__ import annotations
import argparse, json, sys, time, datetime as dt

import duckdb
import requests

import config as C
import schema_v3 as S

LABELS_V3_DB = C.OUTPUT_DIR / "biochar_labels_v3.duckdb"
SCREEN_FINAL_DB = C.OUTPUT_DIR / "screening_final.duckdb"

MODEL_REGISTRY = {
    "haiku":    "anthropic/claude-haiku-4.5",
    "sonnet":   "anthropic/claude-sonnet-4.6",
    "opus":     "anthropic/claude-opus-4.6",
    "gpt":      "openai/gpt-5-mini",
    "gpt-full": "openai/gpt-5",
    "gemini":   "google/gemini-2.5-pro",
}

def get_corpus(pilot: bool, n: int, filter_screened_include: bool = False):
    con = duckdb.connect(str(C.CORPUS_DB), read_only=True)
    retract_filter = """
            AND LOWER(p.title) NOT LIKE 'retracted%'
            AND LOWER(p.title) NOT LIKE 'withdrawn%'
            AND p.title NOT LIKE '%(RETRACTED%'
            AND LOWER(p.title) NOT LIKE '%retraction notice%'
            AND LOWER(COALESCE(p.document_type,'')) NOT LIKE '%retracted%'
            AND LOWER(COALESCE(p.document_type,'')) NOT LIKE '%retraction%'
    """
    if filter_screened_include:
        if not SCREEN_FINAL_DB.exists():
            sys.exit(f"ERROR: no screening_final.duckdb at {SCREEN_FINAL_DB}\n"
                     "Run screen_3tag.py + arbitrate.py first.")
        con.execute(f"ATTACH '{SCREEN_FINAL_DB}' AS screen_db (READ_ONLY)")
        base_q = f"""SELECT p.paper_id, p.title, p.abstract
                     FROM papers p
                     JOIN screen_db.final f ON p.paper_id = f.paper_id
                     WHERE p.has_abstract = TRUE AND p.abstract IS NOT NULL
                       AND f.final_decision = 'biochar_and_soil'
                       {retract_filter}"""
    else:
        base_q = f"""SELECT p.paper_id, p.title, p.abstract
                     FROM papers p
                     WHERE p.has_abstract = TRUE AND p.abstract IS NOT NULL
                       {retract_filter}"""
    q = base_q
    if pilot:
        q += f" USING SAMPLE {n} ROWS (reservoir, {C.SAMPLE_SEED})"
    rows = con.execute(q).fetchall()
    con.close()
    return rows

def open_labels_db():
    con = duckdb.connect(str(LABELS_V3_DB))
    con.execute("""CREATE TABLE IF NOT EXISTS labels (
        paper_id   VARCHAR PRIMARY KEY,
        model      VARCHAR,
        ts         VARCHAR,
        tokens_in  BIGINT,
        tokens_out BIGINT,
        raw_json   VARCHAR
    )""")
    return con

def done_ids(con):
    return {r[0] for r in con.execute("SELECT paper_id FROM labels").fetchall()}

def _extract_json(text):
    if not text:
        return None
    if isinstance(text, list):
        text = "".join(b.get("text", "") for b in text if isinstance(b, dict))
    s = text.strip()
    if s.startswith("```"):
        lines = s.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        s = "\n".join(lines).strip()
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        pass
    start = s.find("{")
    if start < 0:
        return None
    depth = 0
    for i in range(start, len(s)):
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(s[start:i + 1])
                except json.JSONDecodeError:
                    return None
    return None

def call_api(model_full, system_prompt, user_prompt):
    headers = {"Authorization": f"Bearer {C.API_KEY}", "Content-Type": "application/json"}
    headers.update(C.EXTRA_HEADERS)
    payload = {
        "model": model_full,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ],
        "temperature": C.TEMPERATURE,
        "stream": False,
    }
    if "anthropic" not in model_full.lower():
        payload["response_format"] = {"type": "json_object"}

    last = None
    for attempt in range(C.MAX_RETRIES):
        try:
            r = requests.post(f"{C.BASE_URL}/chat/completions",
                              headers=headers, json=payload, timeout=120)
            if r.status_code == 200:
                j = r.json()
                content = j["choices"][0]["message"].get("content", "")
                data = _extract_json(content)
                if data is None:
                    raise ValueError(f"could not extract JSON: {str(content)[:200]!r}")
                return data, j.get("usage", {})
            last = f"HTTP {r.status_code}: {r.text[:200]}"
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
        time.sleep(2 ** attempt)
    raise RuntimeError(f"API call failed after {C.MAX_RETRIES} tries: {last}")

def print_stats():
    if not LABELS_V3_DB.exists():
        print(f"No v3 labels DB yet at {LABELS_V3_DB}")
        return
    con = duckdb.connect(str(LABELS_V3_DB), read_only=True)
    total = con.execute("SELECT COUNT(*) FROM labels").fetchone()[0]
    print(f"\n=== v3 extraction stats (n={total}) ===")
    if total == 0:
        return
    models = con.execute(
        "SELECT model, COUNT(*) FROM labels GROUP BY model ORDER BY COUNT(*) DESC"
    ).fetchall()
    print("Models used:")
    for m, n in models:
        print(f"  {m:35s} {n:>5}")
    con.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=list(MODEL_REGISTRY.keys()), default="haiku")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--filter-screened-include", action="store_true",
                    help="only extract papers confirmed as biochar_and_soil by screening")
    ap.add_argument("--n", type=int, default=50)
    args = ap.parse_args()

    if args.stats:
        print_stats()
        return

    if not (args.dry_run or args.pilot or args.full):
        ap.error("choose --dry-run / --pilot / --full / --stats")

    model_full = MODEL_REGISTRY[args.model]
    rows = get_corpus(pilot=args.pilot or args.dry_run, n=args.n,
                      filter_screened_include=args.filter_screened_include)
    sys_prompt = S.build_system_prompt()

    print(f"Schema:           v3 (17 fields → 31 keys → ~223 tags)")
    print(f"Model:            {args.model} → {model_full}")
    print(f"Corpus DB:        {C.CORPUS_DB}")
    print(f"Labels DB:        {LABELS_V3_DB}")
    print(f"Screen filter:    {'ON (biochar_and_soil only)' if args.filter_screened_include else 'OFF'}")
    print(f"Papers fetched:   {len(rows)}  ({'pilot' if args.pilot or args.dry_run else 'FULL'})")

    if args.dry_run:
        if rows:
            pid, title, abstract = rows[0]
            print("\n--- SYSTEM PROMPT (first 1200 chars) ---")
            print(sys_prompt[:1200], "…")
            print("\n--- EXAMPLE USER PROMPT ---")
            print(S.build_user_prompt(title, abstract)[:600], "…")
        print(f"\nSchema fields: {len(S.FIELD_NAMES)}")
        print(f"Tier 1 outcomes: {S.TIER_1_OUTCOMES}")
        print(f"Tier 2 outcomes: {S.TIER_2_OUTCOMES}")
        print(f"\nDry run OK — model is {model_full}.")
        return

    if not C.API_KEY:
        sys.exit("ERROR: no API key. Put OPENROUTER_API_KEY in .env.")

    con = open_labels_db()
    already = done_ids(con)
    todo = [r for r in rows if r[0] not in already]
    print(f"Already labelled: {len(already)}   To do now: {len(todo)}\n")

    tin = tout = 0
    delay = 1.0 / C.RATE_LIMIT_RPS
    for i, (pid, title, abstract) in enumerate(todo, 1):
        try:
            data, usage = call_api(model_full, sys_prompt, S.build_user_prompt(title, abstract))
            clean = S.coerce(data)
            con.execute(
                "INSERT OR REPLACE INTO labels VALUES (?,?,?,?,?,?)",
                [pid, model_full, dt.datetime.now(dt.UTC).isoformat(),
                 usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0),
                 json.dumps(clean)])
            tin += usage.get("prompt_tokens", 0)
            tout += usage.get("completion_tokens", 0)
        except Exception as e:
            print(f"  ! {pid[:12]} failed: {e}")
        if i % 25 == 0 or i == len(todo):
            p_in, p_out = C.price_for(model_full)
            cost = tin / 1e6 * p_in + tout / 1e6 * p_out
            print(f"  {i}/{len(todo)}  tokens in={tin:,} out={tout:,}  ~${cost:.4f} ({args.model})")
        time.sleep(delay)

    p_in, p_out = C.price_for(model_full)
    cost = tin / 1e6 * p_in + tout / 1e6 * p_out
    print(f"\nDone. New labels this run: {len(todo)}")
    print(f"Tokens: in={tin:,} out={tout:,}  ~${cost:.4f} ({args.model} @ ${p_in:.2f}/${p_out:.2f} per 1M)")
    print(f"Labels DB: {LABELS_V3_DB}")
    con.close()

if __name__ == "__main__":
    main()
