# CHARLS LTCI Care-Gap Analysis Reproducibility Package

This repository contains a public reproducibility package for a CHARLS-based analysis of long-term care insurance (LTCI) pilots and a severe care-gap proxy among older adults in China, 2011-2020.

The package is limited to materials needed to regenerate the study figures and tables from derived, non-identifiable source-data tables. Individual-level CHARLS microdata are not redistributed.

## What This Package Reproduces

Running the one-click script regenerates:

- Figures 1-4 under `outputs/figures/`
- Table 1 and Tables S1-S10 in `supplementary_tables/SUPPLEMENTARY_TABLES.xlsx`
- Output checksums under `outputs/checksums/`

## Quick Start

```bash
./scripts/reproduce_one_click.sh
```

A Python 3.12 environment is recommended. The script creates a local virtual environment if needed and installs packages from `requirements.txt`.

## Contents

- `source_data/`: source-data tables aligned with the figure and supplementary-table labels used in the study
- `scripts/`: figure and table reproduction scripts
- `supplementary_tables/`: workbook generated from the source-data tables
- `docs/`: data access notes, figure/table provenance, and statistical decision rules
- `checksums/`: SHA256 checksums for tracked package files

## Data Access

CHARLS individual-level data are available to qualified users through the official CHARLS portal after registration. See `docs/DATA_MANIFEST.tsv` and `docs/DATA_ACCESS.md`.

## Reproducibility Boundary

The included source-data tables are sufficient to regenerate the study figures and tables. Full recomputation from raw CHARLS files requires approved access to restricted microdata and local preparation of the survey files according to the official CHARLS documentation.

## Contact

Correspondence: 2004006@qzmc.edu.cn
