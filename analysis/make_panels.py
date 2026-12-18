import json, os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as _fm
import glob as _g
for _f in _g.glob(os.environ.get('FONT_DIR', '.') + '/*.ttf'): _fm.fontManager.addfont(_f)
BF = 'Arial' if any(f.name == 'Arial' for f in _fm.fontManager.ttflist) else 'Liberation Sans'
from matplotlib.colors import LinearSegmentedColormap
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); BASE = os.path.join(ROOT, 'data', 'figure_data'); OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'figures', 'panels'); os.makedirs(OUT, exist_ok=True)
FS, FT, FC = 12, 11.5, 10.5
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Liberation Sans'], 'font.size': FT, 'axes.labelsize': FS, 'xtick.labelsize': FT, 'ytick.labelsize': FT, 'legend.fontsize': FT,
                     'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6, 'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'pdf.fonttype': 42, 'ps.fonttype': 42, 'hatch.linewidth': 0.5})
D = json.load(open(f'{BASE}/outcomes_and_mechanisms.json')); C = json.load(open(f'{BASE}/country_counts.json')); BUB = json.load(open(f'{BASE}/soil_feedstock_bubbles.json'))
BLUE, LBLUE, ORANGE, GREY = '#1F4E79', '#7FA7D0', '#D55E00', '#C8C8C8'
MECHS = ['Nutrient retention', 'Sorption and complexation', 'Nutrient supply', 'Microbial promotion', 'Liming and pH buffering', 'Aggregation and structure', 'Cation exchange', 'Water holding', 'Redox and electron transfer']
MSHORT = ['Nutrient retention', 'Sorption', 'Nutrient supply', 'Microbial promotion', 'Liming', 'Aggregation', 'Cation exchange', 'Water holding', 'Redox']
SOILS = ['Contaminated', 'Degraded, low organic matter', 'Acidic', 'Paddy, flooded', 'Neutral', 'Coarse-textured', 'Arid, water-stressed', 'Medium-textured', 'Alkaline, calcareous', 'Saline-sodic', 'Fine-textured']
SSHORT = ['Contaminated', 'Degraded', 'Acidic', 'Paddy', 'Neutral', 'Coarse', 'Arid', 'Medium', 'Alkaline', 'Saline-sodic', 'Fine']
def clean(ax):
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
def new(w, h): fig = plt.figure(figsize=(w, h)); return fig, fig.add_axes([0, 0, 1, 1])
def done(fig, name):
    kw = dict(bbox_inches='tight', pad_inches=0.08)
    fig.savefig(f'{OUT}/{name}.png', dpi=600, **kw); fig.savefig(f'{OUT}/{name}.pdf', **kw); fig.savefig(f'{OUT}/{name}.tif', dpi=600, pil_kwargs={'compression': 'tiff_lzw'}, **kw); plt.close(fig); print(name)
def heat(ax, M, rowlabels, collabels, cmap, vmax, xlabel, thresh, rot=40):
    ax.imshow(M, cmap=cmap, vmin=0, vmax=vmax, aspect='auto')
    for i in range(M.shape[0]):
        for j in range(M.shape[1]): v = M[i, j]; ax.text(j, i, f'{v:.0f}', ha='center', va='center', fontsize=FC, color='white' if v > thresh else 'black')
    ax.set_xticks(range(M.shape[1])); ax.set_xticklabels(collabels, rotation=rot, ha='right', rotation_mode='anchor'); ax.set_yticks(range(M.shape[0])); ax.set_yticklabels(rowlabels); ax.set_xlabel(xlabel); ax.tick_params(length=2)

fig, ax = new(4.8, 5.7); top = C['top10']; y = np.arange(len(top))[::-1]; h = 0.3
for i, (name, key, col) in enumerate([('All contributing authors', 'all', BLUE), ('First corresponding author', 'corresponding', LBLUE), ('Study site read by the LLM', 'study_site', ORANGE)]):
    vals = [C[key].get(k, 0) for k in top]; ax.barh(y + (1 - i) * h, vals, height=h, color=col, hatch=['', '////', '....'][i], edgecolor='white', linewidth=0, label=name)
    for yy, v in zip(y + (1 - i) * h, vals): ax.text(v + 90, yy, f'{v:,}', va='center', fontsize=FC, color='#222222')
ax.set_yticks(y); ax.set_yticklabels(top); ax.set_xlim(0, 10000); ax.set_xticks([0, 2000, 4000, 6000, 8000, 10000]); ax.set_xlabel('Records'); ax.set_ylim(-0.58, len(top) - 0.42)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f'{v:,.0f}')); ax.legend(loc='lower right', frameon=False, handlelength=1.4, borderaxespad=0.6, labelspacing=0.45); clean(ax); done(fig, 'Fig1a_countries')
cm = pd.DataFrame(D['country_mech']); cmp_ = cm.pivot(index='country', columns='mechanism', values='pct').loc[[c for c, _ in D['top12_aff']], MECHS]
fig, ax = new(3.4, 2.58); heat(ax, cmp_.values, [f'{c}  ({n:,})' for c, n in D['top12_aff']], MSHORT, 'Blues', 70, 'Mechanism invoked (% of the country’s studies)', 42); ax.xaxis.set_label_coords(0.2, -0.58); done(fig, 'Fig1b_country_mechanism')
ss = pd.DataFrame(D['site_soil']); ssp = ss.pivot(index='country', columns='soil', values='pct').loc[[c for c, _ in D['top12_site']], SOILS]
fig, ax = new(3.8, 2.58); heat(ax, ssp.values, [f'{c}  ({n:,})' for c, n in D['top12_site']], SSHORT, 'Oranges', 60, 'Soil context at the study site\n(% of the country’s site-stated studies)', 36); ax.xaxis.set_label_coords(0.3, -0.48); done(fig, 'Fig1c_site_soil')

x = pd.ExcelFile(f'{BASE}/design_space.xlsx')
a = pd.read_excel(x, 'a_scale_by_year_pct', index_col=0); scales = list(a.columns); scol = dict(zip(scales, ['#2B6A99', '#5FA2CE', '#F2A541', '#C8C8C8', '#8E8E8E', '#4C4C4C', '#EDEDED'])); bottom = np.zeros(len(a))
fig, ax = new(3.7, 3.0)
HAT = dict(zip(scales, ['', '////', '\\\\\\\\', '', '....', 'xxxx', '----'])); EDG = dict(zip(scales, ['white'] * 6 + ['#777777']))
for s in scales: ax.bar(a.index, a[s], bottom=bottom, color=scol[s], width=0.78, label=s, hatch=HAT[s], edgecolor=EDG[s], linewidth=0.3); bottom += a[s].values
ax.set_ylim(0, 100); ax.set_ylabel('Share of studies (%)'); ax.set_xticks(a.index); ax.set_xticklabels(a.index, rotation=90); ax.set_xlim(a.index.min() - 0.7, a.index.max() + 0.7)
ax.legend(loc='upper left', bbox_to_anchor=(-0.2, -0.3), ncol=2, frameon=False, handlelength=1.3, columnspacing=1.2, labelspacing=0.4); clean(ax); done(fig, 'Fig2a_scale_by_year')
b = pd.read_excel(x, 'b_feedstock_by_scale_pct', index_col=0); cols_b = [c for c in b.columns if c != 'n_studies']
fig, ax = new(2.0, 2.15); heat(ax, b[cols_b].values, [f'{f}  ({int(b.loc[f, "n_studies"]):,})' for f in b.index], ['Field trial', 'Greenhouse', 'Pot', 'Laboratory incubation'], 'Blues', 60, 'Share of the feedstock’s studies (%)', 35); ax.xaxis.set_label_coords(0.0, -0.72); done(fig, 'Fig2b_feedstock_by_scale')
c = pd.read_excel(x, 'c_crops'); fig, ax = new(3.0, 3.0); y = np.arange(len(c))[::-1]; ax.barh(y, c.n, color='#C8C8C8', height=0.62); xmax = c.n.max() * 1.62
for yy, (n, fs_) in zip(y, zip(c.n, c.field_share)): ax.text(n + 40, yy, f'{n:,}', va='center', fontsize=FC); ax.text(xmax * 0.99, yy, f'{fs_:.0f}%', va='center', ha='right', fontsize=FT, color=ORANGE, fontweight='bold', fontfamily=BF)
ax.text(xmax * 0.99, len(c) - 0.3, 'Field trials\n(% of studies)', ha='right', va='bottom', fontsize=FC, color=ORANGE, linespacing=1.0); ax.set_yticks(y); ax.set_yticklabels(c.crop); ax.set_xlabel('Studies', x=0.32); ax.set_xlim(0, xmax); ax.set_xticks([0, 1000, 2000]); ax.set_ylim(-0.7, len(c) + 1.3); clean(ax); ax.spines['bottom'].set_bounds(0, 2000); done(fig, 'Fig2c_crops')
d = pd.read_excel(x, 'd_completeness'); styles = {'Soil context': ('#2B6A99', '-', 'o'), 'Feedstock': ('#D55E00', '-', 's'), 'Biochar source': ('#8E8E8E', '--', '^'), 'Study duration': ('#009E73', '-.', 'D'), 'Study site (country)': ('#B07AA1', ':', 'v'), 'Cropping system (plant studies)': ('#F2A541', '-', 'x')}
fig, ax = new(3.7, 2.9)
for k, (col, ls, mk) in styles.items(): ax.plot(d.year, d[k], color=col, linestyle=ls, marker=mk, markersize=3.0, linewidth=1.1, label=k)
ax.set_ylim(0, 100); ax.set_ylabel('Abstracts stating the element (%)'); ax.set_xticks(d.year); ax.set_xticklabels(d.year, rotation=90); ax.legend(loc='upper left', bbox_to_anchor=(-0.2, -0.33), ncol=2, frameon=False, handlelength=2.6, columnspacing=1.2, labelspacing=0.4); clean(ax); done(fig, 'Fig2d_completeness')

dr = pd.DataFrame(D['direction']); fig, ax = new(3.0, 2.4); outs = list(dr.outcome); y = np.arange(len(outs))[::-1]; left = np.zeros(len(outs))
for col, lab, color, hatch in [('positive', 'Increase', '#2B6A99', ''), ('negative', 'Decrease', '#D55E00', '/////'), ('null', 'No change', '#C8C8C8', ''), ('mixed', 'Mixed', '#8E8E8E', '.....')]:
    v = dr[col].values; ax.barh(y, v, left=left, color=color, hatch=hatch, edgecolor='white', linewidth=0.4, height=0.7, label=lab); left += v
ax.set_yticks(y); ax.set_yticklabels([f'{o}  ({n:,})' for o, n in zip(outs, dr.n)]); ax.set_xlim(0, 100); ax.set_ylim(-0.6, len(outs) - 0.4); ax.set_xlabel('Studies reporting the outcome (%)')
ax.legend(loc='upper center', bbox_to_anchor=(0.1, -0.35), ncol=4, frameon=False, handlelength=1.4, columnspacing=1.2, handletextpad=0.5); clean(ax); done(fig, 'Fig3a_direction')
sm = pd.DataFrame(D['soil_mech']); smp = sm.pivot(index='soil', columns='mechanism', values='pct').loc[SOILS, MECHS]; nsoil = sm.groupby('soil')['n_soil'].first()
fig, ax = new(3.3, 2.37); heat(ax, smp.values, [f'{s}  ({int(nsoil[s]):,})' for s in SOILS], MSHORT, 'Blues', 95, 'Mechanism invoked (% of the soil’s studies)', 55, rot=42); ax.xaxis.set_label_coords(0.15, -0.67); done(fig, 'Fig3b_soil_mechanism')
fig = plt.figure(figsize=(8.6, 7.0)); ax = fig.add_axes([0.01, 0.2, 0.97, 0.79]); cmap = LinearSegmentedColormap.from_list('sandteal', ['#F3EAD0', '#C9DACA', '#7FB8A8', '#2F8C7A', '#1B6B5C', '#0B4A3E'])
cols = ['Crop yield', 'Nutrients', 'Soil carbon', 'Soil pH', 'Microbial', 'Water', 'Structure', 'Contaminant']; groups = []; rowsy = []; yi = 0
for r in BUB:
    if not groups or groups[-1][0] != r['soil']:
        if groups: yi += 1.2
        groups.append((r['soil'], yi))
    rowsy.append((r, yi)); yi += 1
vmin, vmax = 60, 100; maxn = max(v[0] for r in BUB for v in r['cells'].values())
def size(n): return (40 + 520 * n / maxn) * 0.45
for r, yy in rowsy:
    ax.plot([-0.4, len(cols) - 0.6], [yy, yy], color='#E6E6E6', linewidth=0.5, zorder=0)
    for j, cname in enumerate(cols):
        n, pct = r['cells'][cname]
        if n < 20: ax.text(j, yy, '×', ha='center', va='center', fontsize=FC, color='#9A9A9A')
        else: ax.scatter(j, yy, s=size(n), color=cmap((min(max(pct, vmin), vmax) - vmin) / (vmax - vmin)), edgecolor='#4F6F68', linewidth=0.4, zorder=3)
    ax.text(len(cols) - 0.3, yy, f'{r["total"]:,}', ha='left', va='center', fontsize=FC, color='#222222'); ax.text(-0.6, yy, r['feedstock'], ha='right', va='center', fontsize=FT)
for g, (soil, y0) in enumerate(groups):
    ax.text(-4.8, y0 + 2, soil, ha='right', va='center', fontsize=FS, fontweight='bold', fontfamily=BF, linespacing=1.1)
    if g: ax.plot([-9.0, len(cols) + 0.9], [y0 - 0.6, y0 - 0.6], color='#9FB3AE', linewidth=0.7, zorder=0, clip_on=False)
for j, hname in enumerate(cols + ['Studies']): ax.text(j - 0.12, -0.95, hname, ha='left', va='bottom', fontsize=FT, rotation=40, rotation_mode='anchor')
ax.set_xticks([]); ax.set_yticks([]); ax.set_xlim(-9.0, len(cols) + 1.15); ax.set_ylim(yi - 0.3, -3.6)
for s in ax.spines.values(): s.set_visible(False)
for xj in range(len(cols)): ax.plot([xj, xj], [-0.6, yi - 0.4], color='#EEEEEE', linewidth=0.5, zorder=0)
axl = fig.add_axes([0.03, 0.06, 0.46, 0.1]); axl.set_xlim(0, 10); axl.set_ylim(0, 2); axl.axis('off'); axl.text(0.0, 1.62, 'Studies reporting that outcome', fontsize=FT, va='center')
for k, v in enumerate([50, 200, 600, maxn]): axl.scatter(0.35 + k * 2.35, 0.55, s=size(v), color='#9FB8B0', edgecolor='#4F6F68', linewidth=0.4, clip_on=False); axl.text(0.35 + k * 2.35 + 0.55, 0.55, f'{v:,}', va='center', fontsize=FT)
cax = fig.add_axes([0.56, 0.125, 0.4, 0.018]); cb = fig.colorbar(plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin, vmax)), cax=cax, orientation='horizontal'); cb.set_label('Studies reporting a beneficial effect (%)', fontsize=FS, labelpad=2); cb.ax.tick_params(labelsize=FT, length=2); cb.outline.set_linewidth(0.5)
done(fig, 'Fig3c_soil_feedstock_bubbles')

E = pd.read_excel(f'{BASE}/engineered_biochar.xlsx', sheet_name='modified_vs_pristine'); Cm = pd.read_excel(f'{BASE}/engineered_biochar.xlsx', sheet_name='coamendments')
OUTS = ['Soil organic carbon', 'Water-holding capacity', 'Physical structure', 'Nutrient availability', 'Soil pH', 'Microbial community', 'Crop yield', 'GHG emissions', 'Contaminant mobility', 'Soil quality index']
P = E.pivot(index='outcome', columns='biochar', values='beneficial_pct').loc[OUTS]; N = E.pivot(index='outcome', columns='biochar', values='n').loc[OUTS]
fig, ax = new(4.6, 2.4); y = np.arange(len(OUTS))[::-1]
for yy, o in zip(y, OUTS):
    a_, b_ = P.loc[o, 'Modified or engineered'], P.loc[o, 'Pristine']; ax.plot([b_, a_], [yy, yy], color=GREY, linewidth=2.2, zorder=1); ax.scatter(b_, yy, color='#8E8E8E', s=26, zorder=3); ax.scatter(a_, yy, color=ORANGE, s=28, zorder=3, marker='D')
ax.set_yticks(y); ax.set_yticklabels([f'{o.replace("Contaminant mobility", "Contaminant bioavailability")}  ({int(N.loc[o, "Modified or engineered"]):,} / {int(N.loc[o, "Pristine"]):,})' for o in OUTS]); ax.set_xlim(60, 100); ax.set_ylim(-0.6, len(OUTS) - 0.4); ax.set_xlabel('Studies reporting a beneficial direction (%)')
ax.scatter([], [], color=ORANGE, s=28, marker='D', label='Modified or engineered'); ax.scatter([], [], color='#8E8E8E', s=26, label='Pristine'); ax.legend(loc='upper center', bbox_to_anchor=(0.4, -0.36), ncol=2, frameon=False, columnspacing=2.0, handletextpad=0.3); clean(ax); done(fig, 'Fig4a_modified_vs_pristine')
designs = ['Biochar alone', 'With mineral fertilizer', 'With compost', 'With manure', 'With microbial inoculant', 'With lime']; short = ['Biochar alone', '+ mineral fertilizer', '+ compost', '+ manure', '+ microbial inoculant', '+ lime']
outs2 = ['Crop yield', 'Nutrient availability', 'Soil organic carbon', 'Microbial community', 'GHG emissions', 'Contaminant mobility']
M = Cm.pivot(index='design', columns='outcome', values='beneficial_pct').loc[designs, outs2]; NN = Cm.pivot(index='design', columns='outcome', values='n').loc[designs, outs2]; nd = Cm.groupby('design')['n_design'].first().loc[designs]
fig = plt.figure(figsize=(3.7, 3.9)); ax = fig.add_axes([0, 0.36, 1, 0.64]); cax = fig.add_axes([0, 0.07, 1, 0.031]); im = ax.imshow(M.values, cmap='YlGnBu', vmin=55, vmax=100, aspect='auto')
for i in range(M.shape[0]):
    for j in range(M.shape[1]): v, n = M.values[i, j], NN.values[i, j]; ax.text(j, i, f'{v:.0f}\n({int(n):,})' if n >= 20 else '–', ha='center', va='center', fontsize=FC - 0.5, color='white' if v > 88 else 'black', linespacing=1.0)
ax.set_xticks(range(len(outs2))); ax.set_xticklabels(['Yield', 'Nutrients', 'SOC', 'Microbial', 'GHG', 'Contaminant'], rotation=40, ha='right', rotation_mode='anchor'); ax.set_yticks(range(len(designs))); ax.set_yticklabels([f'{d_}\n({int(nd[k]):,})' for d_, k in zip(short, designs)], linespacing=1.15); ax.tick_params(length=2)
cb = fig.colorbar(im, cax=cax, orientation='horizontal'); cb.set_label('Studies reporting a beneficial direction (%)', fontsize=FS, labelpad=2); cb.ax.tick_params(labelsize=FT, length=2); cb.outline.set_linewidth(0.5); done(fig, 'Fig4b_coamendments')
ph = pd.DataFrame(D['ph_by_soil']); soils_ph = ['Acidic', 'Neutral', 'Contaminated', 'Alkaline, calcareous', 'Saline-sodic']; fig, ax = new(2.7, 2.6); yy_ = np.arange(len(soils_ph))[::-1]; hb = 0.38
for k, (flag, lab, col, hatch) in enumerate([('yes', 'Modified or engineered', ORANGE, ''), ('no', 'Pristine', '#8E8E8E', '/////')]):
    vals = [ph[(ph.soil == s) & (ph.modified == flag)].iloc[0] for s in soils_ph]; ax.barh(yy_ + (0.5 - k) * hb, [v.adverse_pct for v in vals], height=hb, color=col, hatch=hatch, edgecolor='white', linewidth=0.4, label=lab)
    for yi_, v in zip(yy_ + (0.5 - k) * hb, vals): ax.text(v.adverse_pct + 1.5, yi_, f'{v.adverse_pct:.0f}%  (n = {int(v.n):,})', ha='left', va='center', fontsize=FC - 0.5)
ax.set_yticks(yy_); ax.set_yticklabels(soils_ph); ax.set_xlim(0, 104); ax.set_xticks([0, 20, 40, 60]); ax.set_ylim(-0.6, len(soils_ph) - 0.4); ax.set_xlabel('Studies reporting a pH decrease (%)', x=0.2); clean(ax); ax.spines['bottom'].set_bounds(0, 60)
ax.legend(frameon=False, loc='upper left', bbox_to_anchor=(-0.5, -0.37), handlelength=1.4, labelspacing=0.35); done(fig, 'Fig4c_pH_by_soil')

rows = [('Screening recall', 276, 276), ('Screening precision', 276, 281), ('Screening specificity', 119, 124), ('Re-run identical', 99, 100)]; fig, ax = new(3.1, 1.9); y = np.arange(len(rows))[::-1]
ax.barh(y, [100 * k / n for _, k, n in rows], color=BLUE, height=0.6)
for yy, (_, k, n) in zip(y, rows): ax.text(100 * k / n + 0.3, yy, f'{100 * k / n:.1f}%  ({k} of {n})', va='center', fontsize=FC)
ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows]); ax.set_xlim(90, 114); ax.set_xticks([90, 95, 100]); ax.set_xlabel('Agreement (%)', x=0.21); clean(ax); ax.spines['bottom'].set_bounds(90, 100); done(fig, 'Fig5a_screening_rerun')
strata = [('All (200)', 169, 20, 11), ('High (165)', 152, 11, 2), ('Medium (30)', 16, 8, 6), ('Low (5)', 1, 1, 3)]; fig, ax = new(3.2, 1.9); y = np.arange(len(strata))[::-1]; left = np.zeros(len(strata))
for j, (lab, col, tc) in enumerate([('Correct in every field', BLUE, 'white'), ('Minor error, usable', ORANGE, 'white'), ('Not relevant', '#F2BE9A', 'black')]):
    v = np.array([100 * s[1 + j] / sum(s[1:]) for s in strata]); ax.barh(y, v, left=left, color=col, hatch=['', '////', '....'][j], edgecolor=['white', 'white', '#9A5B2E'][j], linewidth=0.4, height=0.6, label=lab)
    for yy, l, w_, s in zip(y, left, v, strata):
        if w_ >= 8: ax.text(l + w_ / 2, yy, str(s[1 + j]), ha='center', va='center', color=tc, fontsize=FC)
    left += v
ax.text(101.5, y[0], '11 not relevant', va='center', fontsize=FC - 0.5, color='#222222'); ax.text(101.5, y[1], '11 minor,\n2 not relevant', va='center', fontsize=FC - 0.5, color='#222222', linespacing=0.95)
ax.set_yticks(y); ax.set_yticklabels([s[0] for s in strata]); ax.set_xlim(0, 100); ax.set_xlabel('Records by model confidence (%)'); clean(ax); ax.legend(loc='upper center', bbox_to_anchor=(0.4, -0.53), ncol=3, frameon=False, columnspacing=0.9, handlelength=1.2, handletextpad=0.4); done(fig, 'Fig5b_extraction_by_confidence')
