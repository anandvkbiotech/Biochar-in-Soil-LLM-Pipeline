from __future__ import annotations
import argparse, json, sys, time, datetime as dt, csv

import duckdb
import requests

import config as C

MODEL_REGISTRY = {
    "haiku":    "anthropic/claude-haiku-4.5",
    "sonnet":   "anthropic/claude-sonnet-4.6",
    "opus":     "anthropic/claude-opus-4.6",
    "gpt":      "openai/gpt-5-mini",
    "gpt-full": "openai/gpt-5",
    "gemini":   "google/gemini-2.5-pro",
}

def db_paths(model_alias: str):
    return (
        C.OUTPUT_DIR / f"screening_3tag_{model_alias}.duckdb",
        C.OUTPUT_DIR / f"screening_3tag_{model_alias}.csv",
    )

TAGS = ["biochar_and_soil", "biochar_only", "soil_only", "neither"]
CONFIDENCE = ["high", "medium", "low"]

def build_prompt() -> str:
    return (
        "You are screening titles and abstracts for a systematic literature review on "
        "BIOCHAR APPLIED TO SOIL.\n\n"
        "Read the TITLE and ABSTRACT, then place the paper into EXACTLY ONE of these "
        "FOUR categories.\n"
        "\n"
        "ABBREVIATIONS — TREAT THESE AS BIOCHAR\n"
        "Papers commonly abbreviate biochar. ALL of the following refer to biochar:\n"
        "  BC, BCs, B-C, BCh, B, char, charcoal (in agricultural/soil context),\n"
        "  hydrochar, HC, HTC product, pyrochar, pyrogenic carbon, PyC, PyOC,\n"
        "  biochar-X (e.g. biochar-Fe, biochar-clay), X-biochar, modified biochar,\n"
        "  activated biochar, magnetic biochar, engineered biochar, aged biochar.\n"
        "Once an abstract defines 'biochar (BC)', treat every later 'BC' as biochar.\n"
        "\n"
        "CATEGORY DEFINITIONS\n"
        "\n"
        "1. biochar_and_soil  (KEEP — the paper meets inclusion criteria)\n"
        "   • Biochar (or any abbreviation above) IS a focal material, AND\n"
        "   • The biochar IS applied to, evaluated in, or studied in a soil context\n"
        "     (agricultural, forest, contaminated, peat, paddy, degraded, urban-substrate, etc.)\n"
        "   • Empirical, review, or modelling/ML studies all qualify.\n"
        "   • IMPORTANT: a paper still belongs here if biochar is one of several treatments\n"
        "     compared in a soil experiment (e.g. 'fertilization regimes: mineral, compost, biochar, control').\n"
        "\n"
        "2. biochar_only  (EXCLUDE — biochar paper but no soil application)\n"
        "   • Biochar production, pyrolysis chemistry, characterization, properties, or laboratory\n"
        "     sorption/adsorption studies WITHOUT soil application.\n"
        "   • Biochar used in water treatment, energy storage, supercapacitor electrodes,\n"
        "     biomedical, food packaging, structural composites, or other NON-SOIL uses.\n"
        "   • Composting studies that focus on the composting process itself with no soil application.\n"
        "\n"
        "3. soil_only  (EXCLUDE — soil paper, biochar tangential)\n"
        "   • The paper is about soil, agriculture, plant growth, or remediation — but biochar\n"
        "     is mentioned only in passing (e.g. in the introduction, citation list, or single sentence)\n"
        "     AND the experimental work did NOT actually apply biochar.\n"
        "   • Soil amendments other than biochar are the actual focus (compost-only, lime-only,\n"
        "     fertilizer-only, polymer-only studies).\n"
        "\n"
        "4. neither  (EXCLUDE — keyword false positive)\n"
        "   • The paper is about neither biochar nor soil in any meaningful way.\n"
        "   • Likely retrieved because of incidental keyword matches.\n"
        "\n"
        "PRIORITY RULE — METHODOLOGY EVIDENCE OVERRIDES THEME\n"
        "If ANY sentence in the abstract describes the AUTHORS' OWN EXPERIMENT including biochar\n"
        "being added to / mixed with / amended to / incubated with / applied to soil, classify as\n"
        "biochar_and_soil — EVEN IF the rest of the abstract is mostly characterization, mechanism,\n"
        "or theory. Phrases that trigger this rule include:\n"
        "  • 'in this study, biochar (BC) was added to / mixed with / applied to soil'\n"
        "  • 'soil was amended with X% biochar'\n"
        "  • 'a pot/field/incubation experiment with biochar and soil'\n"
        "  • 'biochar was tested as a soil amendment'\n"
        "  • 'biochar was used as one of the treatments / amendments / fertilization regimes'\n"
        "  • 'BC was applied at N t/ha' or 'BC was incorporated into the soil'\n"
        "  • 'biochar-amended soil', 'BC-amended soil', 'soil + biochar'\n"
        "These methodology sentences are the STRONGEST evidence. They outweigh any\n"
        "characterization-heavy framing earlier in the abstract.\n"
        "\n"
        "INCLUSION-CONTEXT RULE — SOIL-RELEVANCE TRUMPS ABSENCE OF DIRECT SOIL EXPERIMENT\n"
        "Many papers don't run a direct soil experiment but are CLEARLY about biochar-in-soil\n"
        "because their entire purpose, framing, or intended application is soil-relevant.\n"
        "Classify these as biochar_and_soil:\n"
        "  • Biochar CHARACTERIZATION studies framed for soil application — e.g. measuring\n"
        "    biochar properties (DOC, surface area, ash, functional groups) because they\n"
        "    'are critical to X IN SOILS' or 'affect soil Y'.\n"
        "  • Biochar PRODUCTION / pyrolysis papers explicitly framed for soil amendment —\n"
        "    e.g. title/abstract says biochar is produced 'AS AN ALTERNATIVE NUTRIENT IN SOIL'\n"
        "    or 'FOR SOIL AMENDMENT' or 'FOR SUSTAINABLE AGRICULTURE'.\n"
        "  • Lab studies in PROXY MEDIA (quartz sand, columns) explicitly modelling\n"
        "    soil-relevant phenomena — e.g. 'biochar colloid transport in quartz sand'\n"
        "    framed as 'understanding biochar fate after entering the soil'.\n"
        "  • REVIEWS of biochar-soil interactions, biochar in agriculture, remediation,\n"
        "    or composting for land application.\n"
        "  • Biochar-amended COMPOSTING studies where the compost is intended for land /\n"
        "    soil application — e.g. 'prior to land application' or 'as a soil amendment'.\n"
        "\n"
        "ONLY classify as biochar_only when the abstract gives NO soil-application framing\n"
        "anywhere, AND the biochar use is unambiguously non-soil (water treatment,\n"
        "supercapacitor, electrode, biomedical, food packaging, structural composite, fuel).\n"
        "\n"
        "DECISION RULES\n"
        "• Be liberal toward 'biochar_and_soil' when biochar is one of several treatments tested in soil.\n"
        "• If the abstract mentions biochar (or BC) even once as an actual material being applied to soil → biochar_and_soil.\n"
        "• If 'biochar' appears in the abstract but the EXPERIMENT was in water / sand / membrane / electrode → biochar_only.\n"
        "• If biochar is just cited in the introduction with no actual use → soil_only.\n"
        "• Reserve 'neither' for cases where the paper is genuinely about an unrelated topic\n"
        "  (e.g. PFAS treatment in stormwater filters using polymers).\n"
        "\n"
        "OUTPUT — a single JSON object, no surrounding text:\n"
        "{\n"
        '  "decision":   "biochar_and_soil" | "biochar_only" | "soil_only" | "neither",\n'
        '  "confidence": "high" | "medium" | "low",\n'
        '  "reasoning":  "<one short sentence, <= 25 words, quoting the specific cue from the abstract>"\n'
        "}\n"
    )

def build_user_prompt(title: str, abstract: str) -> str:
    return f"TITLE: {title or ''}\n\nABSTRACT: {abstract or ''}"

def coerce(d: dict) -> dict:
    if not isinstance(d, dict):
        return {"decision": "neither", "confidence": "low", "reasoning": "malformed output"}
    dec = (d.get("decision") or "").strip().lower()
    if dec not in TAGS:
        dec = "neither"
    conf = (d.get("confidence") or "").strip().lower()
    if conf not in CONFIDENCE:
        conf = "medium"
    reasoning = (d.get("reasoning") or "").strip()
    if len(reasoning) > 400:
        reasoning = reasoning[:400] + "…"
    return {"decision": dec, "confidence": conf, "reasoning": reasoning or None}

def get_corpus(pilot, n):
    con = duckdb.connect(str(C.CORPUS_DB), read_only=True)
    q = """SELECT paper_id, title, abstract FROM papers
           WHERE has_abstract = TRUE
             AND abstract IS NOT NULL
             AND LOWER(title) NOT LIKE 'retracted%'
             AND LOWER(title) NOT LIKE 'withdrawn%'
             AND title NOT LIKE '%(RETRACTED%'
             AND LOWER(title) NOT LIKE '%retraction notice%'
             AND LOWER(COALESCE(document_type,'')) NOT LIKE '%retracted%'
             AND LOWER(COALESCE(document_type,'')) NOT LIKE '%retraction%'"""
    if pilot:
        q += f" USING SAMPLE {n} ROWS (reservoir, {C.SAMPLE_SEED})"
    rows = con.execute(q).fetchall()
    con.close()
    return rows

def open_db(db_path):
    con = duckdb.connect(str(db_path))
    con.execute("""CREATE TABLE IF NOT EXISTS screening (
        paper_id    VARCHAR PRIMARY KEY,
        model       VARCHAR,
        ts          VARCHAR,
        tokens_in   BIGINT,
        tokens_out  BIGINT,
        decision    VARCHAR,
        confidence  VARCHAR,
        reasoning   VARCHAR,
        raw_json    VARCHAR
    )""")
    return con

def done_ids(con):
    return {r[0] for r in con.execute("SELECT paper_id FROM screening").fetchall()}

def _extract_json(text):
    if not text: return None
    if isinstance(text, list):
        text = "".join(b.get("text","") for b in text if isinstance(b, dict))
    s = text.strip()
    if s.startswith("```"):
        lines = s.split("\n")
        if lines[0].startswith("```"): lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"): lines = lines[:-1]
        s = "\n".join(lines).strip()
    try: return json.loads(s)
    except json.JSONDecodeError: pass
    start = s.find("{")
    if start < 0: return None
    depth = 0
    for i in range(start, len(s)):
        if s[i] == "{": depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                try: return json.loads(s[start:i+1])
                except json.JSONDecodeError: return None
    return None

def call_api(model_full_name, system_prompt, user_prompt):
    headers = {"Authorization": f"Bearer {C.API_KEY}", "Content-Type": "application/json"}
    headers.update(C.EXTRA_HEADERS)
    payload = {
        "model": model_full_name,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ],
        "temperature": C.TEMPERATURE,
        "stream": False,
    }
    if "anthropic" not in model_full_name.lower():
        payload["response_format"] = {"type": "json_object"}
    last = None
    for attempt in range(C.MAX_RETRIES):
        try:
            r = requests.post(f"{C.BASE_URL}/chat/completions",
                              headers=headers, json=payload, timeout=120)
            if r.status_code == 200:
                j = r.json()
                content = j["choices"][0]["message"].get("content","")
                data = _extract_json(content)
                if data is None:
                    raise ValueError(f"could not extract JSON: {str(content)[:200]!r}")
                return data, j.get("usage", {})
            last = f"HTTP {r.status_code}: {r.text[:200]}"
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
        time.sleep(2 ** attempt)
    raise RuntimeError(f"API call failed after {C.MAX_RETRIES} tries: {last}")

def print_stats(con, model_alias):
    total = con.execute("SELECT COUNT(*) FROM screening").fetchone()[0]
    print(f"\n=== {model_alias} 3-tag screening stats (n={total}) ===")
    if total == 0:
        return
    for dec, n in con.execute(
        "SELECT decision, COUNT(*) FROM screening GROUP BY decision ORDER BY COUNT(*) DESC"
    ).fetchall():
        print(f"  {dec:20s} {n:>4}  ({100*n/total:5.1f}%)")
    print("\nConfidence:")
    for conf, n in con.execute(
        "SELECT confidence, COUNT(*) FROM screening GROUP BY confidence ORDER BY COUNT(*) DESC"
    ).fetchall():
        print(f"  {conf:10s} {n:>4}")

def export_csv(con, path, model_alias):
    rows = con.execute("""SELECT paper_id, decision, confidence, reasoning, model, ts
                          FROM screening ORDER BY paper_id""").fetchall()
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["paper_id", f"{model_alias}_decision",
                    f"{model_alias}_confidence", f"{model_alias}_reasoning",
                    "model", "ts"])
        w.writerows(rows)
    print(f"Wrote: {path}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=list(MODEL_REGISTRY.keys()), default="haiku",
                    help="model alias (haiku/sonnet/opus/gpt/gpt-full/gemini)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--export", choices=["csv"])
    ap.add_argument("--n", type=int, default=50)
    args = ap.parse_args()

    model_alias = args.model
    model_full = MODEL_REGISTRY[model_alias]
    db_path, csv_path = db_paths(model_alias)

    if args.stats:
        con = open_db(db_path); print_stats(con, model_alias); con.close(); return

    if args.export == "csv":
        con = open_db(db_path); export_csv(con, csv_path, model_alias); con.close(); return

    if not (args.dry_run or args.pilot or args.full):
        ap.error("choose --dry-run / --pilot / --full / --stats / --export csv")

    rows = get_corpus(pilot=args.pilot or args.dry_run, n=args.n)
    sys_prompt = build_prompt()

    print(f"Model alias: {model_alias}")
    print(f"Model name:  {model_full}")
    print(f"Screening DB: {db_path}")
    print(f"Papers fetched: {len(rows)}  ({'pilot' if args.pilot or args.dry_run else 'FULL'})")

    if args.dry_run:
        pid, title, abstract = rows[0]
        print("\n--- SYSTEM PROMPT (first 1000 chars) ---")
        print(sys_prompt[:1000], "…")
        print("\n--- EXAMPLE USER PROMPT ---")
        print(build_user_prompt(title, abstract)[:600], "…")
        print(f"\nDry run OK — model is {model_full}.")
        return

    if not C.API_KEY:
        sys.exit("ERROR: no API key. Put OPENROUTER_API_KEY in .env.")

    con = open_db(db_path)
    already = done_ids(con)
    todo = [r for r in rows if r[0] not in already]
    print(f"Already screened: {len(already)}   To do now: {len(todo)}\n")

    tin = tout = 0
    delay = 1.0 / C.RATE_LIMIT_RPS
    for i, (pid, title, abstract) in enumerate(todo, 1):
        try:
            data, usage = call_api(model_full, sys_prompt, build_user_prompt(title, abstract))
            clean = coerce(data)
            con.execute("INSERT OR REPLACE INTO screening VALUES (?,?,?,?,?,?,?,?,?)",
                        [pid, model_full, dt.datetime.now(dt.UTC).isoformat(),
                         usage.get("prompt_tokens",0), usage.get("completion_tokens",0),
                         clean["decision"], clean["confidence"], clean["reasoning"],
                         json.dumps(clean)])
            tin  += usage.get("prompt_tokens", 0)
            tout += usage.get("completion_tokens", 0)
        except Exception as e:
            print(f"  ! {pid[:12]} failed: {e}")
        if i % 25 == 0 or i == len(todo):
            p_in, p_out = C.price_for(model_full)
            cost = tin/1e6*p_in + tout/1e6*p_out
            print(f"  {i}/{len(todo)}  tokens in={tin:,} out={tout:,}  ~${cost:.4f} (priced as {model_alias})")
        time.sleep(delay)

    p_in, p_out = C.price_for(model_full)
    cost = tin/1e6*p_in + tout/1e6*p_out
    print(f"\nDone. Tokens in={tin:,} out={tout:,}  ~${cost:.4f} (priced as {model_alias} @ ${p_in:.2f}/${p_out:.2f} per 1M tokens)")
    print_stats(con, model_alias)
    print(f"\nNext: python screen_3tag.py --model {model_alias} --export csv  →  {csv_path}")
    con.close()

if __name__ == "__main__":
    main()
