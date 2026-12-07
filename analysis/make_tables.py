import math, os
import numpy as np
import pandas as pd

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUTDIR = os.path.join(ROOT, 'tables')
os.makedirs(OUTDIR, exist_ok=True)
df = pd.read_csv(os.path.join(ROOT, 'data', 'corpus', 'biochar_soil_corpus_16689.csv'), dtype=str, keep_default_na=False)
df['year'] = pd.to_numeric(df.year, errors='coerce')
pop = df[(df.extraction_confidence == 'high') & (df.is_review != 'True')]

def r1(v):
    return math.floor(v * 10 + 0.5) / 10

def r2(v):
    return math.floor(abs(v) * 100 + 0.5) / 100 * (1 if v >= 0 else -1)

T1 = [('Soil organic carbon', 'out_soc_dir'), ('Water-holding capacity', 'out_water_retention_dir'), ('Physical structure', 'out_physical_dir'), ('Nutrient availability', 'out_nutrients_dir'), ('Soil pH', 'out_soil_ph_dir'), ('Microbial community', 'out_microbial_dir'), ('Crop yield', 'out_yield_dir'), ('Soil quality index', 'out_soil_quality_dir'), ('GHG emissions', 'out_ghg_dir'), ('Contaminant bioavailability', 'out_contaminant_dir')]
rows = []
for name, col in T1:
    c = pop[pop[col] != 'not_mentioned'][col]
    rows.append({'Outcome': name, 'Studies (n)': len(c), 'Positive (%)': r1(100 * (c == 'positive').mean()), 'Mixed (%)': r1(100 * (c == 'mixed').mean()), 'Null (%)': r1(100 * (c == 'null').mean()), 'Negative (%)': r1(100 * (c == 'negative').mean())})
t1 = pd.DataFrame(rows)
t1.to_csv(os.path.join(OUTDIR, 'Table1_outcome_directions.csv'), index=False)

T2 = [('Crop yield', 'out_yield_dir', 'positive'), ('Nutrients', 'out_nutrients_dir', 'positive'), ('Soil C', 'out_soc_dir', 'positive'), ('Microbial', 'out_microbial_dir', 'positive'), ('Water', 'out_water_retention_dir', 'positive'), ('Structure', 'out_physical_dir', 'positive'), ('GHG', 'out_ghg_dir', 'negative'), ('Contaminant', 'out_contaminant_dir', 'negative'), ('Soil pH', 'out_soil_ph_dir', 'positive')]
years = list(range(2012, 2026))
MIN_N = 25
exact = {'Engineered biochar (%)': {}}
rows = []
for y in years:
    g = pop[pop.year == y]
    e = 100 * g.amendment_design.str.contains('modified_engineered').mean()
    exact['Engineered biochar (%)'][y] = e
    row = {'Year': y, 'Studies': len(g), 'Engineered biochar (%)': r1(e)}
    for name, col, good in T2:
        c = g[g[col] != 'not_mentioned'][col]
        if len(c) >= MIN_N:
            v = 100 * (c == good).mean()
            exact.setdefault(name, {})[y] = v
            row[name] = r1(v)
        else:
            row[name] = ''
    rows.append(row)
t2 = pd.DataFrame(rows)
trend, pear = {'Year': 'Trend (points per year)', 'Studies': ''}, {'Year': 'Pearson r', 'Studies': ''}
for name, d in exact.items():
    xs, ys = np.array(list(d.keys()), float), np.array(list(d.values()), float)
    trend[name] = r2(np.polyfit(xs, ys, 1)[0])
    pear[name] = r2(np.corrcoef(xs, ys)[0, 1])
t2 = pd.concat([t2, pd.DataFrame([trend, pear])], ignore_index=True)
t2.to_csv(os.path.join(OUTDIR, 'Table2_annual_shares.csv'), index=False)
print(t1.to_string(index=False))
print(t2.to_string(index=False))
