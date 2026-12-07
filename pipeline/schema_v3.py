from __future__ import annotations

NOT_SPEC = "not_specified"
NOT_REP  = "not_reported"
NOT_MENT = "not_mentioned"
DIR = ["positive", "negative", "null", "mixed", NOT_MENT]
YN  = ["yes", "no"]

FIELD_SPEC = [
    ("paper_scope", "multi",
        [
            "soil_fertility",
            "soil_chemical_quality",
            "soil_physical_quality",
            "soil_biological_quality",
            "crop_productivity",
            "carbon_sequestration",
            "greenhouse_gas_mitigation",
            "contaminant_remediation",
            "plant_stress_resilience",
            "biochar_persistence",
            "modified_biochar",
            "economic_analysis",
            "life_cycle_assessment",
            "sdg_framing",
            "policy_governance",
            "ml_modeling_analysis",
            "other",
        ],
        "research scope(s) the paper covers — JSON list of one or more tags"),

    ("application_focus", "multi",
        [
            "agricultural_use",
            "organic_regenerative_agriculture",
            "forestry_horticulture",
            "rural_livelihoods",
            "environmental_remediation",
            "pollution_mitigation",
            "climate_change_action",
            "ecological_restoration",
            "waste_valorisation",
            "not_specified",
        ],
        "what the biochar is being applied FOR — JSON list"),

    ("domain_very_broad", "cat",
        [
            "agriculture_food",
            "environment_remediation",
            "climate_carbon",
            "soil_science_and_health",
            "engineering_methods",
            "biotechnology_microbiology",
            "materials_chemistry",
            "policy_economics",
            NOT_SPEC,
        ],
        "single top-level umbrella domain (one tag)"),

    ("title_scope", "cat",
        [
            "production_focused",
            "application_focused",
            "mechanism_focused",
            "results_focused",
            "comparison_focused",
            "integrative_focused",
            "other",
        ],
        "primary framing of the title (judge from title text only)"),

    ("feedstock_class", "multi",
        [
            "woody_biomass",
            "crop_residues",
            "herbaceous_grasses",
            "animal_manure_waste",
            "microalgae",
            "macroalgae_seaweed",
            "aquaculture_shellfish",
            "fruit_vegetable_waste",
            "food_kitchen_waste",
            "municipal_solid_waste",
            "sewage_sludge_biosolids",
            "industrial_waste_byproduct",
            "compost_derived",
            "herbal_medicinal_residue",
            "other",
            NOT_SPEC,
        ],
        "origin class(es) of biochar feedstock — JSON list. "
        "Tomczyk 2020 + Yaashikaa 2020 taxonomies. "
        "List ALL classes when multiple feedstocks are compared."),

    ("biochar_source", "multi",
        [
            "produced_in_lab",
            "commercial_purchased",
            "supplied_by_third_party",
            NOT_SPEC,
        ],
        "where the biochar came from — JSON list (multi-label removes 'mixed_both' ambiguity). "
        "INFER aggressively: 'pyrolysed at NNN°C' / 'prepared from X' / 'we produced' → produced_in_lab; "
        "'commercial' / supplier name / 'purchased' → commercial_purchased."),

    ("study_scale", "multi",
        [
            "lab_incubation",
            "column_experiment",
            "pot_experiment",
            "greenhouse_experiment",
            "mesocosm",
            "lysimeter",
            "field_trial",
            "process_modeling",
            "ml_data_driven",
            "review_meta_analysis",
            NOT_SPEC,
        ],
        "experimental scale / setting — JSON list. Multi-label captures combined "
        "empirical + computational studies (e.g. 'field_trial' + 'ml_data_driven')."),

    ("duration_band", "cat",
        [
            "less_than_2_weeks",
            "2_weeks_to_3_months",
            "3_to_5_months",
            "5_to_6_months",
            "6_months_to_1_year",
            "1_to_2_years",
            "more_than_2_years",
            NOT_REP,
        ],
        "experiment duration band — pick the longest reported duration"),

    ("soil_context", "multi",
        [
            "acidic_soil",
            "neutral_soil",
            "alkaline_calcareous",
            "coarse_textured",
            "medium_textured",
            "fine_textured",
            "salinized_sodic",
            "paddy_flooded",
            "water_stressed_arid",
            "peat_organic_rich",
            "degraded_low_om",
            "eroded",
            "compacted",
            "contaminated_polluted",
            NOT_SPEC,
        ],
        "soil environment — JSON list across multiple axes (pH × texture × salinity × water × OM × degradation × contamination). "
        "INFER aggressively: 'paddy'/'flooded' → paddy_flooded; 'saline'/'salt-affected' → salinized_sodic; "
        "'sandy' → coarse_textured; 'clay' → fine_textured; 'heavy metal'/'polluted' → contaminated_polluted; "
        "explicit pH → matching tag."),

    ("cropping_system", "multi",
        [
            "maize_corn",
            "rice_paddy",
            "wheat",
            "other_cereal",
            "legume",
            "vegetable",
            "fruit_orchard",
            "root_tuber",
            "industrial_crop",
            "plantation_perennial",
            "floriculture_ornamental",
            "pasture_grassland",
            "turf_lawn",
            "forestry_silviculture",
            "monoculture",
            "crop_rotation",
            "intercropping",
            "agroforestry",
            "soil_only_no_plant",
            "other",
            NOT_SPEC,
        ],
        "cropping system — JSON list (multi-axis: what is grown + how managed). "
        "soil_only_no_plant for lab incubations without plants. "
        "Practice tags (monoculture/rotation/intercropping/agroforestry) can be combined with crop tags."),

    ("amendment_design", "multi",
        [
            "biochar_alone",
            "biochar_with_mineral_fertilizer",
            "biochar_with_compost",
            "biochar_with_manure",
            "biochar_with_microbial_inoculant",
            "biochar_with_lime",
            "biochar_with_other_amendment",
            "biochar_plastic_composite",
            "modified_engineered",
            "aged_weathered",
            NOT_SPEC,
        ],
        "how biochar was applied — JSON list. "
        "biochar_alone is default when no co-amendment is mentioned. "
        "List all designs when multiple are compared."),

    ("comparator", "multi",
        [
            "unamended_control",
            "another_biochar_type",
            "chemical_amendment",
            "organic_amendment",
            "biological_amendment",
            "baseline_pre_treatment",
            "no_comparator_descriptive",
            NOT_SPEC,
        ],
        "what biochar was compared AGAINST — JSON list. "
        "Default to ['unamended_control'] if a treatment is described without explicit comparator."),

    ("out_soil_ph_dir",          "dir", DIR, "[TIER 1] effect on soil pH (liming effect)"),
    ("out_soc_dir",              "dir", DIR, "[TIER 1] effect on soil organic carbon (SOC)"),
    ("out_physical_dir",         "dir", DIR, "[TIER 1] effect on soil structure (BD, porosity, aggregation)"),
    ("out_water_retention_dir",  "dir", DIR, "[TIER 1] effect on water-holding capacity"),
    ("out_nutrients_dir",        "dir", DIR, "[TIER 1] effect on nutrient availability (N, P, K, CEC)"),
    ("out_microbial_dir",        "dir", DIR, "[TIER 1] effect on microbial community"),

    ("out_yield_dir",            "dir", DIR, "[TIER 2] effect on crop yield & biomass"),
    ("out_soil_quality_dir",     "dir", DIR,
        "[TIER 2] effect on COMPOSITE soil quality / soil health index "
        "(SQI, Karlen index, soil health framework). "
        "ONLY for explicit composite metrics — NOT for individual properties (those go in Tier 1)."),
    ("out_ghg_dir",              "dir", DIR,
        "[TIER 2] effect on GHG EMISSIONS. positive=emissions INCREASED, negative=DECREASED "
        "(methane oxidation enhancement counts as NEGATIVE because it removes CH4)"),
    ("out_contaminant_dir",      "dir", DIR,
        "[TIER 2] effect on contaminant BIOAVAILABILITY. positive=more bioavailable, "
        "negative=IMMOBILISED (successful remediation = NEGATIVE)"),

    ("primary_mechanism", "multi",
        [
            "liming_ph_buffering",
            "cation_exchange_CEC",
            "sorption_complexation",
            "nutrient_supply",
            "nutrient_retention",
            "microbial_promotion",
            "water_holding_capacity",
            "soil_aggregation_structure",
            "redox_electron_transfer",
            NOT_SPEC,
        ],
        "mechanism(s) the abstract attributes biochar's effects to — JSON list. "
        "List ALL mechanisms invoked. cation_exchange_CEC is kept distinct from "
        "sorption_complexation because CEC is the flagship biochar mechanism in soil literature."),

    ("concept_tags", "multi",
        [
            "surface_area_porosity",
            "functional_groups",
            "ash_content",
            "pyrolysis_conditions",
            "hydrochar",
            "priming_effect",
            "rhizosphere",
            "enzyme_activity",
            "microplastic",
            "pfas_perfluorinated",
            "pahs_polycyclic_aromatic",
            NOT_SPEC,
        ],
        "specific biochar concept tags NOT captured by other fields — JSON list of 1-5 best matches"),

    ("flag_climate_framing",    "cat", YN, "framed around carbon removal / climate mitigation?"),
    ("flag_economic_mentioned", "cat", YN, "cost / profitability / scalability mentioned?"),
    ("flag_adverse_mentioned",  "cat", YN, "any negative / null / detrimental effect reported?"),
    ("flag_field_validation",   "cat", YN, "includes a field-scale validation component?"),
    ("flag_modified_biochar",   "cat", YN, "modified / engineered / activated biochar used?"),

    ("study_country", "text", None,
        "country/region of the STUDY SITE (not author affiliation) — "
        "extract whenever a country name appears in the abstract; multiple countries → semicolon-separated"),
    ("extraction_confidence", "cat", ["high", "medium", "low"],
        "your confidence in this extraction"),
]

FIELD_NAMES = [f[0] for f in FIELD_SPEC]

def build_system_prompt() -> str:
    lines = [
        "You are a meticulous research assistant performing structured content analysis",
        "of biochar-in-soil study abstracts for a systematic review.",
        "",
        "Read the TITLE and ABSTRACT, then extract the fields below into a single JSON object.",
        "",
        "=== ABBREVIATIONS — TREAT THESE AS BIOCHAR ===",
        "Papers commonly abbreviate biochar. ALL of the following refer to biochar:",
        "  BC, BCs, B-C, BCh, char, charcoal (in agricultural/soil context),",
        "  hydrochar, HC, HTC product, pyrochar, pyrogenic carbon, PyC, PyOC,",
        "  biochar-X (e.g. biochar-Fe, biochar-clay), X-biochar, modified biochar,",
        "  activated biochar, magnetic biochar, engineered biochar, aged biochar.",
        "Once an abstract defines 'biochar (BC)', treat every later 'BC' as biochar.",
        "",
        "=== GENERAL RULES ===",
        "- Use information from the abstract (and title, for title_scope). Do not invent facts.",
        "- Single-tag categorical fields (cat): use EXACTLY one of the allowed codes.",
        "- MULTI-LABEL fields (multi): return a JSON LIST of one or more allowed codes.",
        "  Use ['not_specified'] only if truly nothing applies.",
        "- Direction fields (dir): one of positive / negative / null / mixed / not_mentioned.",
        "- Text fields: concise, lowercase, no more than 12 words.",
        "- Output JSON only. Every key below must be present.",
        "",
        "=== METHODOLOGY EVIDENCE OVERRIDES THEME ===",
        "If ANY sentence in the abstract describes the AUTHORS' OWN EXPERIMENT including biochar",
        "being added to / mixed with / amended to / incubated with / applied to soil, treat the paper",
        "as biochar-in-soil for ALL field decisions — EVEN IF the rest of the abstract is mostly",
        "characterization, mechanism, or theory.",
        "",
        "=== INFERENCE POLICY ===",
        "Lean toward an INFERRED tag rather than 'not_specified' whenever the abstract gives even a",
        "weak cue. Default behaviours:",
        "  - soil_context: 'paddy'/'flooded' → paddy_flooded; 'saline'/'salt-affected' → salinized_sodic;",
        "    'sandy' → coarse_textured; 'clay' → fine_textured; 'contaminated'/'heavy metal'/'polluted' → contaminated_polluted;",
        "    explicit pH or 'acidic'/'alkaline' → matching tag.",
        "  - biochar_source: 'pyrolysed at NNN°C' / 'prepared from X' / 'we produced' → produced_in_lab;",
        "    'commercial' / supplier name / 'purchased' → commercial_purchased.",
        "  - cropping_system: no plant mentioned in lab/incubation studies → soil_only_no_plant.",
        "  - feedstock_class: any feedstock hint ('rice husk' → crop_residues, 'wood' → woody_biomass,",
        "    'manure' → animal_manure_waste, 'sludge' → sewage_sludge_biosolids).",
        "  - amendment_design: when only biochar is mentioned with no co-application → biochar_alone (default).",
        "  - comparator: when a treatment is described and no explicit comparator is named → unamended_control.",
        "  - study_country: if any country name appears anywhere in the abstract → use it.",
        "Use 'not_specified' / 'not_reported' / 'not_mentioned' ONLY when no contextual cue exists.",
        "Record overall confidence in extraction_confidence (high / medium / low).",
        "",
        "=== DIRECTION CODES (Tier 1 mediators + Tier 2 endpoints) ===",
        "Direction = NUMERICAL change in the named OUTCOME VARIABLE, not valence.",
        "- biochar enhanced methane OXIDATION → out_ghg_dir = 'negative' (CH4 emissions DECREASED).",
        "- biochar IMMOBILISED a contaminant → out_contaminant_dir = 'negative' (bioavailability DECREASED).",
        "- out_soil_quality_dir: ONLY for COMPOSITE soil quality/health metrics (SQI, soil health index).",
        "  Do NOT tag this for individual property changes — those go in Tier 1.",
        "- Use 'not_mentioned' when the abstract does not address that specific outcome.",
        "",
        "=== FIELDS ===",
    ]
    for name, kind, allowed, desc in FIELD_SPEC:
        if kind == "multi":
            lines.append(f'- "{name}" [LIST]: {desc}. allowed: {allowed}')
        elif kind in ("cat", "dir"):
            lines.append(f'- "{name}" [{kind}]: {desc}. allowed: {allowed}')
        else:
            lines.append(f'- "{name}" [text|null]: {desc}')
    return "\n".join(lines)

def build_user_prompt(title: str, abstract: str) -> str:
    return f"TITLE: {title or ''}\n\nABSTRACT: {abstract or ''}"

def coerce(d: dict) -> dict:
    out = {}
    if not isinstance(d, dict):
        d = {}
    for name, kind, allowed, _ in FIELD_SPEC:
        v = d.get(name, None)
        if kind == "cat":
            if v not in allowed:
                v = allowed[-1]
        elif kind == "dir":
            if v not in allowed:
                v = NOT_MENT
        elif kind == "multi":
            if isinstance(v, str):
                v = [v]
            if not isinstance(v, list):
                v = []
            valid = []
            seen = set()
            for t in v:
                if t in allowed and t not in seen:
                    valid.append(t)
                    seen.add(t)
            v = valid if valid else [allowed[-1]]
        else:
            v = (str(v).strip() if v not in (None, "") else None)
        out[name] = v
    return out

TIER_1_OUTCOMES = [
    "out_soil_ph_dir", "out_soc_dir", "out_physical_dir",
    "out_water_retention_dir", "out_nutrients_dir", "out_microbial_dir",
]
TIER_2_OUTCOMES = [
    "out_yield_dir", "out_soil_quality_dir", "out_ghg_dir", "out_contaminant_dir",
]
ALL_OUTCOMES = TIER_1_OUTCOMES + TIER_2_OUTCOMES
