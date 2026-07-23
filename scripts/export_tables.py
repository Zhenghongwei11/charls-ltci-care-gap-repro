\
#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

SHEETS = [
    ('Table 1', 'source_data/Table_1.tsv'),
    ('Table S1', 'source_data/Additional_file_08.tsv'),
    ('Table S2', 'source_data/Additional_file_10.tsv'),
    ('Table S3', 'source_data/Additional_file_11.tsv'),
    ('Table S4', 'source_data/Additional_file_12.tsv'),
    ('Table S5', 'source_data/Additional_file_13.tsv'),
    ('Table S6', 'source_data/Additional_file_14.tsv'),
    ('Table S7', 'source_data/Additional_file_15.tsv'),
    ('Table S8', 'source_data/Additional_file_16.tsv'),
    ('Table S9', 'source_data/Additional_file_17.tsv'),
    ('Table S10', 'source_data/Additional_file_18.tsv'),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def add_sheet(wb: Workbook, title: str, df: pd.DataFrame) -> None:
    ws = wb.create_sheet(title)
    header_fill = PatternFill('solid', fgColor='D9EAF7')
    for col_idx, col in enumerate(df.columns, 1):
        cell = ws.cell(row=1, column=col_idx, value=str(col))
        cell.font = Font(bold=True)
        cell.fill = header_fill
        cell.alignment = Alignment(wrap_text=True, vertical='top')
    for row_idx, row in enumerate(df.itertuples(index=False), 2):
        for col_idx, value in enumerate(row, 1):
            if pd.isna(value):
                value = ''
            ws.cell(row=row_idx, column=col_idx, value=value)
    ws.freeze_panes = 'A2'
    for col_idx, col in enumerate(df.columns, 1):
        values = [str(col)] + [str(v) for v in df[col].head(200).fillna('').tolist()]
        width = min(max(10, max(len(v) for v in values) + 2), 48)
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical='top')


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='supplementary_tables/SUPPLEMENTARY_TABLES.xlsx')
    args = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    out_path = root / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    wb.remove(wb.active)
    wb.properties.creator = 'Hongwei Zheng; Wanping Chen'
    wb.properties.lastModifiedBy = 'Hongwei Zheng; Wanping Chen'
    wb.properties.title = 'Supplementary tables for CHARLS LTCI care-gap analysis'
    wb.properties.subject = 'Derived tables for figure and table reproduction'
    wb.properties.keywords = 'CHARLS; long-term care insurance; care gap; reproducibility'

    for sheet_name, rel_path in SHEETS:
        df = pd.read_csv(root / rel_path, sep='\t')
        add_sheet(wb, sheet_name, df)
    wb.save(out_path)

    checksum_dir = root / 'outputs/checksums'
    checksum_dir.mkdir(parents=True, exist_ok=True)
    (checksum_dir / 'TABLES.sha256').write_text(f"{sha256(out_path)}  {args.out}\n", encoding='utf-8')


if __name__ == '__main__':
    main()
