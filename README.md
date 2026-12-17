# Systematic Literature Review: Energy Efficiency in Microservice Architectures

**Last Updated**: December 2026

A systematic literature review investigating how energy efficiency is addressed in microservice-based systems, including measurement approaches, architectural solutions, and trade-offs.

## 📁 Repository Structure

```
├── 0-pilot/                      # Pilot study and preliminary exploration
├── 1-paper-extraction/           # Search queries and paper collection
│   ├── search-string.md         # Database-specific search strings
│   ├── combine.ipynb            # Script to combine extraction results
│   ├── iteration-5/             # Earlier extraction iteration
│   └── iteration-6/             # Latest extraction iteration
├── 2-screenings/                 # Multi-stage screening process
│   ├── 1-pilot-screening/       # Initial pilot screening
│   ├── 2-preliminary-screening/ # Preliminary relevance screening
│   ├── 3-primary-screening/     # Primary screening with inclusion criteria
│   ├── 4-secondary-screening/   # Secondary screening and validation
│   ├── 5-final-screening/       # Candidates of the full-text screening (58 studies, before the final selection)
│   ├── screening-criteria.md   # IC/EC definitions (paper Table 3), incl. detailed EC4 and EC7
│   └── automate-ic.py          # Automation script for inclusion criteria
├── 3-snowball/                   # Snowballing for additional papers
├── 4-data-extraction/            # Data extraction
│   ├── included-studies/        # Final set of 39 primary studies (.bib, .csv, .ris)
│   └── llm-extraction-unused/   # Exploratory LLM extraction, abandoned; not used for any reported result
├── 5-data-analysis/              # Coding and analysis
│   ├── Atlas_ti_export_dec_16.xlsx  # ATLAS.ti Code-Document export (codes × 39 studies)
│   ├── Atlas_ti_export_dec_2026.atlasti # ATLAS.ti project
│   ├── slr_data.py              # Loads the export (shared by the scripts below)
│   └── cross-tables/            # Cross-tables, all parameter pairings, value counts
├── 6-data-visualisation/         # Figures
│   ├── rq1/, rq2/, rq3/         # One script per RQ; PDFs in rq*/output/
│   ├── viz_common.py            # Shared plotting code
│   ├── fonts/                   # Libertinus Sans (SIL OFL)
│   └── legacy/                  # Notebooks used for the submitted version (superseded)
├── helpers/                      # Utility scripts and tools
├── SLR Tracker.xlsx              # Screening and extraction tracker
├── SLR Cross Param Latex Mapping.xlsx # Cross-table sheet used for the submitted version (superseded)
└── research-questions.md         # Detailed research questions and parameters
```

## 📌 Spreadsheet

A Google Sheet was used to track papers through the screening process, with columns for metadata, screening decisions, and notes. You can access it under the file `SLR Tracker.xlsx` in the repository. The `Final Screening` tab holds the extraction for the 39 included studies; this text was imported into ATLAS.ti and coded there.

## 📋 Research Questions

This review addresses three main research questions with multiple sub-questions covering the software lifecycle, measurement approaches, architectural solutions, and trade-offs.

→ See [`research-questions.md`](research-questions.md) for complete details.

## 🔍 Search Strategy

Database searches conducted on Scopus, IEEE Xplore, SpringerLink, and ACM Digital Library (2015-2025).

→ See [`1-paper-extraction/search-string.md`](1-paper-extraction/search-string.md) for search queries.

## 📊 Key Notebooks and Scripts

- [`1-paper-extraction/combine.ipynb`](1-paper-extraction/combine.ipynb) - Combine papers from different databases
- [`2-screenings/2-preliminary-screening/combine-datasets.ipynb`](2-screenings/2-preliminary-screening/combine-datasets.ipynb) - Merge screening rounds
- Screening automation scripts in `2-screenings/` directories
- [`5-data-analysis/codebook/codebook.csv`](5-data-analysis/codebook/codebook.csv) - Definition of every value reported in the paper (parameter ID, label, number of studies); [`codebook-mapping.csv`](5-data-analysis/codebook/codebook-mapping.csv) maps the original codes to the consolidated values
- [`5-data-analysis/cross-tables/crosstab.py`](5-data-analysis/cross-tables/crosstab.py) - Cross-tables used in the paper, all 378 parameter pairings, and studies per value
- [`6-data-visualisation/rq1/rq1.py`](6-data-visualisation/rq1/rq1.py), [`rq2.py`](6-data-visualisation/rq2/rq2.py), [`rq3.py`](6-data-visualisation/rq3/rq3.py) - Figures used in the paper

All counts are numbers of **studies**: a study counts once per value, however many times the code was applied.

**Parameter IDs.** All files use the paper numbering (RQ2 = architectural solutions, RQ3 = measurement), including the ATLAS.ti project and export. The submitted version numbered the two the other way round; `parameter-names.csv` gives the submitted ID of each parameter. Files in `6-data-visualisation/legacy/` and `4-data-extraction/llm-extraction-unused/` are kept as they were and use the submitted numbering.

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- Jupyter Notebook/Lab
- ASReview (for screening)
- OpenAI API key (for automated screening, optional)

### Setup

```bash
# Clone the repository
git clone git@github.com:eoanodea/slr.git
cd slr

# Create .env file with your API keys (if using automation)
cp .env.example .env
# Edit .env with your credentials

# Install dependencies
pip install -r requirements.txt
```

### Regenerate tables and figures

```bash
python3 5-data-analysis/cross-tables/crosstab.py
python3 6-data-visualisation/rq1/rq1.py
python3 6-data-visualisation/rq2/rq2.py
python3 6-data-visualisation/rq3/rq3.py
```
