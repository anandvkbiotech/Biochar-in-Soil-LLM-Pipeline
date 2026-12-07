import json, os, re, sys
from collections import Counter
import duckdb
import pandas as pd

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FD = os.path.join(ROOT, 'data', 'figure_data')
M = duckdb.connect()
M.execute(f"create table biochar_master as select * from read_csv('{os.path.join(ROOT, 'data', 'corpus', 'biochar_soil_corpus_16689.csv')}', all_varchar=true)")
M.execute("alter table biochar_master alter year type double using cast(year as double)")
M.execute("alter table biochar_master alter is_review type boolean using (is_review = 'True')")
q = lambda s: M.execute(s).fetchone()
qa = lambda s: M.execute(s).fetchall()
POP = "extraction_confidence='high' and not is_review"
D = json.load(open(os.path.join(FD, 'outcomes_and_mechanisms.json')))
C = json.load(open(os.path.join(FD, 'country_counts.json')))
BUB = json.load(open(os.path.join(FD, 'soil_feedstock_bubbles.json')))
LOG = []

def chk(fig, what, plotted, db, tol=0.05):
    ok = abs(float(plotted) - float(db)) <= tol
    LOG.append(dict(figure=fig, item=what, plotted=round(float(plotted), 2), recomputed=round(float(db), 2), status='match' if ok else 'MISMATCH'))

def split(v):
    return [x for x in (v or '').split(';') if x]

MECH = {'Nutrient retention': 'nutrient_retention', 'Sorption and complexation': 'sorption', 'Nutrient supply': 'nutrient_supply', 'Microbial promotion': 'microbial_promotion', 'Liming and pH buffering': 'liming', 'Aggregation and structure': 'aggregation', 'Cation exchange': 'cation_exchange', 'Water holding': 'water_holding', 'Redox and electron transfer': 'redox'}
SOIL = {'Contaminated': 'contaminated_polluted', 'Degraded, low organic matter': 'degraded_low_om', 'Acidic': 'acidic_soil', 'Paddy, flooded': 'paddy_flooded', 'Neutral': 'neutral_soil', 'Coarse-textured': 'coarse_textured', 'Arid, water-stressed': 'water_stressed_arid', 'Medium-textured': 'medium_textured', 'Alkaline, calcareous': 'alkaline_calcareous', 'Saline-sodic': 'salinized_sodic', 'Fine-textured': 'fine_textured'}
SITE = {'Taiwan': 'China', 'Hong Kong': 'China', 'Macao': 'China', 'United_states': 'United States', 'United States (hawaii)': 'United States', 'Scotland': 'United Kingdom'}
NOSITE = "study_country_normalized is not null and study_country_normalized not in ('','not_specified')"

allc, corc = Counter(), Counter()
for a, c in qa('select author_countries, corresponding_country from biochar_master'):
    for k in split(a):
        allc[k] += 1
    for k in split(c):
        corc[k] += 1
site = Counter()
for (v,) in qa(f"select study_country_normalized from biochar_master where {NOSITE}"):
    site[SITE.get(v, v)] += 1
for c in C['top10']:
    chk('1a', f'{c}: all contributing authors', C['all'][c], allc[c], 0)
    chk('1a', f'{c}: first corresponding author', C['corresponding'][c], corc[c], 0)
    chk('1a', f'{c}: study site', C['study_site'].get(c, 0), site[c], 0)

ct, cm = Counter(), Counter()
for a, mech in qa(f'select author_countries, primary_mechanism from biochar_master where {POP}'):
    for c in split(a):
        ct[c] += 1
        for lab, k in MECH.items():
            if mech and k in mech:
                cm[(c, lab)] += 1
for c, n in D['top12_aff']:
    chk('1b', f'{c}: n', n, ct[c], 0)
for r in D['country_mech']:
    chk('1b', f"{r['country']} / {r['mechanism']}", r['pct'], 100 * cm[(r['country'], r['mechanism'])] / ct[r['country']])

for c, n in D['top12_site']:
    cond = "study_country_normalized in ('China','Taiwan','Hong Kong','Macao')" if c == 'China' else f"study_country_normalized='{c}'"
    chk('1c', f'{c}: n', n, q(f"select count(*) from biochar_master where {POP} and {cond}")[0], 0)
for r in D['site_soil']:
    c = r['country']
    cond = "study_country_normalized in ('China','Taiwan','Hong Kong','Macao')" if c == 'China' else f"study_country_normalized='{c}'"
    n, s = q(f"select count(*), sum(case when soil_context like '%{SOIL[r['soil']]}%' then 1 else 0 end) from biochar_master where {POP} and {cond}")
    chk('1c', f"{c} / {r['soil']}", r['pct'], 100 * s / n)

x = pd.ExcelFile(os.path.join(FD, 'design_space.xlsx'))
SC = "CASE WHEN study_scale LIKE '%field_trial%' THEN 'Field trial' WHEN study_scale LIKE '%greenhouse%' THEN 'Greenhouse' WHEN study_scale LIKE '%pot_experiment%' THEN 'Pot experiment' WHEN study_scale LIKE '%lab_incubation%' THEN 'Laboratory incubation' WHEN study_scale LIKE '%column%' OR study_scale LIKE '%mesocosm%' OR study_scale LIKE '%lysimeter%' THEN 'Column, mesocosm, lysimeter' WHEN study_scale LIKE '%process_modeling%' OR study_scale LIKE '%ml_data_driven%' THEN 'Modelling, data-driven' ELSE 'Other or not stated' END"
a = pd.read_excel(x, 'a_scale_by_year_pct', index_col=0)
for y in a.index:
    N = q(f"select count(*) from biochar_master where {POP} and year={y}")[0]
    d = dict(qa(f"select {SC}, count(*) from biochar_master where {POP} and year={y} group by 1"))
    for s in a.columns:
        chk('2a', f'{y} / {s}', a.loc[y, s], 100 * d.get(s, 0) / N, 0.051)
b = pd.read_excel(x, 'b_feedstock_by_scale_pct', index_col=0)
FS = {'Crop residues': 'crop_residues', 'Woody biomass': 'woody_biomass', 'Animal manure': 'animal_manure_waste', 'Fruit, vegetable waste': 'fruit_vegetable_waste', 'Sewage sludge': 'sewage_sludge_biosolids', 'Grasses, herbaceous': 'herbaceous_grasses', 'Compost-derived': 'compost_derived', 'Food waste': 'food_kitchen_waste', 'Industrial by-product': 'industrial_waste_byproduct', 'Municipal waste': 'municipal_solid_waste'}
for f in b.index:
    c = f"feedstock_class like '%{FS[f]}%'"
    N = q(f"select count(*) from biochar_master where {POP} and {c}")[0]
    chk('2b', f'{f}: n', b.loc[f, 'n_studies'], N, 0)
    d = dict(qa(f"select {SC}, count(*) from biochar_master where {POP} and {c} group by 1"))
    for s in ['Field trial', 'Greenhouse', 'Pot experiment', 'Laboratory incubation']:
        chk('2b', f'{f} / {s}', b.loc[f, s], 100 * d.get(s, 0) / N, 0.051)
CR = {'Vegetables': 'vegetable', 'Maize': 'maize_corn', 'Rice': 'rice_paddy', 'Wheat': 'wheat', 'Legumes': 'legume', 'Pasture, grassland': 'pasture_grassland', 'Forestry': 'forestry_silviculture', 'Industrial crops': 'industrial_crop', 'Fruit, orchard': 'fruit_orchard', 'Plantation perennials': 'plantation_perennial', 'Other cereals': 'other_cereal'}
for _, r in pd.read_excel(x, 'c_crops').iterrows():
    n, s = q(f"select count(*), sum(case when study_scale like '%field_trial%' then 1 else 0 end) from biochar_master where {POP} and cropping_system like '%{CR[r.crop]}%'")
    chk('2c', f'{r.crop}: n', r.n, n, 0)
    chk('2c', f'{r.crop}: field-trial share', r.field_share, 100 * s / n, 0.051)
COND = {'Feedstock': "feedstock_class not like '%not_specified%'", 'Soil context': "soil_context not like '%not_specified%'", 'Biochar source': "biochar_source not like '%not_specified%'", 'Study duration': "duration_band<>'not_reported'", 'Study site (country)': NOSITE}
for _, r in pd.read_excel(x, 'd_completeness').iterrows():
    y = int(r.year)
    N = q(f"select count(*) from biochar_master where {POP} and year={y}")[0]
    chk('2d', f'{y}: n', r.n, N, 0)
    for k, c in COND.items():
        chk('2d', f'{y} / {k}', r[k], 100 * q(f"select count(*) from biochar_master where {POP} and year={y} and {c}")[0] / N, 0.051)
    n, s = q(f"select count(*), sum(case when cropping_system not like '%not_specified%' then 1 else 0 end) from biochar_master where {POP} and year={y} and cropping_system not like '%soil_only_no_plant%'")
    chk('2d', f'{y} / Cropping system (plant studies)', r['Cropping system (plant studies)'], 100 * s / n, 0.051)

OUT = {'Soil organic carbon': 'out_soc_dir', 'Water-holding capacity': 'out_water_retention_dir', 'Physical structure': 'out_physical_dir', 'Nutrient availability': 'out_nutrients_dir', 'Soil pH': 'out_soil_ph_dir', 'Microbial community': 'out_microbial_dir', 'Crop yield': 'out_yield_dir', 'GHG emissions': 'out_ghg_dir', 'Contaminant mobility': 'out_contaminant_dir', 'Contaminant bioavailability': 'out_contaminant_dir', 'Soil quality index': 'out_soil_quality_dir'}
for r in D['direction']:
    oc = OUT[r['outcome']]
    N = q(f"select count(*) from biochar_master where {POP} and {oc}<>'not_mentioned'")[0]
    chk('3a', f"{r['outcome']}: n", r['n'], N, 0)
    for k in ('positive', 'negative', 'null', 'mixed'):
        chk('3a', f"{r['outcome']} / {k}", r[k], 100 * q(f"select count(*) from biochar_master where {POP} and {oc}='{k}'")[0] / N)
for r in D['soil_mech']:
    n, s = q(f"select count(*), sum(case when primary_mechanism like '%{MECH[r['mechanism']]}%' then 1 else 0 end) from biochar_master where {POP} and soil_context like '%{SOIL[r['soil']]}%'")
    chk('3b', f"{r['soil']} / {r['mechanism']}", r['pct'], 100 * s / n)
    if r['mechanism'] == 'Nutrient retention':
        chk('3b', f"{r['soil']}: n", r['n_soil'], n, 0)
BS = {'Contaminated/\npolluted soil': 'contaminated_polluted', 'Degraded,\nlow-organic-matter soil': 'degraded_low_om', 'Acidic soil': 'acidic_soil', 'Paddy/\nflooded soil': 'paddy_flooded', 'Coarse-textured soil': 'coarse_textured'}
BF = {'Crop residues': 'crop_residues', 'Woody biomass': 'woody_biomass', 'Animal manure': 'animal_manure_waste', 'Fruit / vegetable waste': 'fruit_vegetable_waste', 'Sewage sludge': 'sewage_sludge_biosolids'}
BO = {'Crop yield': ('out_yield_dir', 'positive'), 'Nutrients': ('out_nutrients_dir', 'positive'), 'Soil carbon': ('out_soc_dir', 'positive'), 'Soil pH': ('out_soil_ph_dir', 'positive'), 'Microbial': ('out_microbial_dir', 'positive'), 'Water': ('out_water_retention_dir', 'positive'), 'Structure': ('out_physical_dir', 'positive'), 'Contaminant': ('out_contaminant_dir', 'negative')}
for r in BUB:
    c = f"soil_context like '%{BS[r['soil']]}%' and feedstock_class like '%{BF[r['feedstock']]}%'"
    lab = r['soil'].replace('\n', ' ') + ' / ' + r['feedstock']
    chk('3c', f'{lab}: studies', r['total'], q(f"select count(*) from biochar_master where {POP} and {c}")[0], 0)
    for k, (n0, p0) in r['cells'].items():
        oc, g = BO[k]
        n, s = q(f"select count(*), sum(case when {oc}='{g}' then 1 else 0 end) from biochar_master where {POP} and {c} and {oc}<>'not_mentioned'")
        chk('3c', f'{lab} / {k}: n', n0, n, 0)
        if n:
            chk('3c', f'{lab} / {k}: beneficial %', p0, 100 * s / n)

y = os.path.join(FD, 'engineered_biochar.xlsx')
GOOD = {'out_ghg_dir': 'negative', 'out_contaminant_dir': 'negative'}
for _, r in pd.read_excel(y, sheet_name='modified_vs_pristine').iterrows():
    oc = OUT[r.outcome]
    g = GOOD.get(oc, 'positive')
    fl = 'yes' if r.biochar.startswith('Modified') else 'no'
    n, s = q(f"select count(*), sum(case when {oc}='{g}' then 1 else 0 end) from biochar_master where {POP} and {oc}<>'not_mentioned' and flag_modified_biochar='{fl}'")
    chk('4a', f'{r.outcome} / {r.biochar}: n', r.n, n, 0)
    chk('4a', f'{r.outcome} / {r.biochar}: beneficial %', r.beneficial_pct, 100 * s / n, 0.006)
DES = {'Biochar alone': 'biochar_alone', 'With mineral fertilizer': 'biochar_with_mineral_fertilizer', 'With compost': 'biochar_with_compost', 'With manure': 'biochar_with_manure', 'With microbial inoculant': 'biochar_with_microbial_inoculant', 'With lime': 'biochar_with_lime'}
for _, r in pd.read_excel(y, sheet_name='coamendments').iterrows():
    oc = OUT[r.outcome]
    g = GOOD.get(oc, 'positive')
    c = f"amendment_design like '%{DES[r.design]}%'"
    n, s = q(f"select count(*), sum(case when {oc}='{g}' then 1 else 0 end) from biochar_master where {POP} and {c} and {oc}<>'not_mentioned'")
    chk('4b', f'{r.design} / {r.outcome}: n', r.n, n, 0)
    chk('4b', f'{r.design} / {r.outcome}: beneficial %', r.beneficial_pct, 100 * s / n, 0.006)
    chk('4b', f'{r.design}: n design', r.n_design, q(f"select count(*) from biochar_master where {POP} and {c}")[0], 0)
for r in D['ph_by_soil']:
    n, s = q(f"select count(*), sum(case when out_soil_ph_dir='negative' then 1 else 0 end) from biochar_master where {POP} and out_soil_ph_dir<>'not_mentioned' and soil_context like '%{SOIL[r['soil']]}%' and flag_modified_biochar='{r['modified']}'")
    chk('4c', f"{r['soil']} / modified={r['modified']}: n", r['n'], n, 0)
    chk('4c', f"{r['soil']} / modified={r['modified']}: pH decrease %", r['adverse_pct'], 100 * s / n)

V = os.path.join(ROOT, 'validation')
s1 = pd.read_excel(os.path.join(V, 'stage1_screening_audit_400.xlsx'))
t = pd.crosstab(s1.human_decision, s1.model_decision)
TP, FP, FN, TN = int(t.loc['include', 'include']), int(t.loc['exclude', 'include']), int(t.loc['include', 'exclude']), int(t.loc['exclude', 'exclude'])
for lab, pl, db in [('true positives', 276, TP), ('false negatives', 0, FN), ('false positives', 5, FP), ('true negatives', 119, TN)]:
    chk('5a', lab, pl, db, 0)
s2 = pd.read_excel(os.path.join(V, 'stage2_extraction_audit_200.xlsx'))
t = pd.crosstab(s2.extraction_confidence, s2.verdict)
for conf, vals in [('high', (152, 11, 2)), ('medium', (16, 8, 6)), ('low', (1, 1, 3))]:
    for k, v in zip(('Correct', 'Minor error', 'Not relevant'), vals):
        chk('5b', f'{conf} / {k}', v, int(t.loc[conf, k]), 0)

df = pd.DataFrame(LOG)
print(df.groupby(['figure', 'status']).size().unstack(fill_value=0).to_string())
bad = df[df.status != 'match']
if len(bad):
    print(bad.to_string())
    sys.exit(1)
print(f'{len(df)} plotted values recomputed from the corpus, all match')
