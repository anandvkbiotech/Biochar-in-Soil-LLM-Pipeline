# Biochar-in-Soil-LLM-Pipeline

Data and code for the article "Large Language Model-Assisted Analysis of Research Trends and Metadata in Biochar Soil Amendment" (Venkatanathan, Cao, Wang, Wang, Tsang, Hwang, Ok; submitted to *Biochar*).

## Contents

| Folder | Content |
|---|---|
| `pipeline/` | Stage 1 screening (`screen_3tag.py`) and Stage 2 extraction (`extract_v3.py`, `schema_v3.py`, `config.py`) |
| `prompts/` | Search strings, Stage 1 screening prompt, and Stage 2 extraction prompt, verbatim |
| `data/corpus/` | The 16,689 biochar-and-soil records with the 31 extracted fields |
| `data/screening/` | Screening decision for each of the 23,158 screened records |
| `data/figure_data/` | Values plotted in Figs. 1 to 4 |
| `validation/` | Stage 1 audit (400 records), Stage 2 audit (200 records), and repeatability test (100 records) |
| `analysis/` | Scripts for the figures, Tables 1 and 2, and the recomputation of every plotted value |

## Data

`data/corpus/biochar_soil_corpus_16689.csv`

- `paper_id`, `source_db`, `doi`, `year`, `journal`, `is_review`: record identifiers. `title` is given only for the 375 records without a DOI.
- `paper_scope` to `extraction_confidence`: the 31 fields of the extraction codebook. Multiple tags are separated by semicolons.
- `study_country_normalized`: study country with spelling variants merged.
- `author_countries`, `corresponding_country`: countries derived from the author affiliations.

Web of Science and Scopus records are subject to the providers' licenses. Abstracts and other bibliographic fields are not included.

`data/screening/screening_decisions_23158.csv` gives the model decision, the model confidence, the final decision, and whether the final decision came from the model or from manual reading.

## Use

```
pip install -r requirements.txt
python analysis/check_figure_data.py
python analysis/make_tables.py
python analysis/make_panels.py
python analysis/make_fig1.py
python analysis/assemble_figures.py
```

- `check_figure_data.py` recomputes every value plotted in Figs. 1 to 5 from the corpus and the validation files.
- `make_tables.py` writes Tables 1 and 2 to `tables/`.
- The figure scripts write to `figures/`. They use Times New Roman if it is installed. Set `FONT_DIR` to a folder with the font files if needed.

To rerun screening or extraction, set `OPENROUTER_API_KEY` in `pipeline/.env` and point `CORPUS_DB` to a DuckDB file with the titles and abstracts of the records.

## Model

Screening and extraction used Claude Haiku 4.5 (`anthropic/claude-haiku-4.5`) through the OpenRouter API at temperature 0.

## Contact

Anand Venkatanathan, Global Center for Biochar and Climate Solutions, Korea University.
Corresponding author: Yong Sik Ok (yongsikok@korea.ac.kr).
