\
#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from PIL import Image


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def _strip_png_metadata(path: Path) -> None:
    with Image.open(path) as im:
        im.save(path)


def _write_checksums(out_dir: Path) -> None:
    checksum_dir = out_dir.parent / 'checksums'
    checksum_dir.mkdir(parents=True, exist_ok=True)
    lines = [f"{_sha256(p)}  figures/{p.name}" for p in sorted(out_dir.glob('*.png'))]
    (checksum_dir / 'FIGURES.sha256').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def _interval_columns(df: pd.DataFrame):
    lo = 'ci_low' if 'ci_low' in df.columns else None
    hi = 'ci_high' if 'ci_high' in df.columns else None
    return lo, hi


def figure1(in_tsv: Path, out_png: Path) -> None:
    df = pd.read_csv(in_tsv, sep='\t').sort_values(['cohort_group', 'event_time'])
    sns.set_style('whitegrid')
    g = sns.FacetGrid(df, row='cohort_group', sharey=False, height=3.1, aspect=1.9)

    def _plot(data: pd.DataFrame, **kwargs) -> None:
        x = data['event_time'].to_numpy()
        y = data['att'].to_numpy()
        lo, hi = _interval_columns(data)
        lower = data[lo].to_numpy() if lo else y - 1.96 * data['se'].to_numpy()
        upper = data[hi].to_numpy() if hi else y + 1.96 * data['se'].to_numpy()
        plt.fill_between(x, lower, upper, alpha=0.16)
        plt.plot(x, y, linewidth=1.6)
        plt.scatter(x, y, s=18)
        plt.axhline(0, linewidth=0.8, color='gray')
        plt.axvline(-1, linewidth=0.6, color='lightgray')
        plt.xlabel('Years to adoption')
        plt.ylabel('ATT')

    g.map_dataframe(_plot)
    for ax in g.axes.flatten():
        ax.tick_params(labelsize=10)
    g.fig.suptitle('Event study: severe care-gap proxy', y=1.02)
    g.tight_layout()
    g.savefig(out_png, dpi=300)
    plt.close(g.fig)
    _strip_png_metadata(out_png)


def figure2(in_tsv: Path, out_png: Path) -> None:
    df = pd.read_csv(in_tsv, sep='\t')
    pivot = df.pivot_table(index='wave_year', columns='primary_source', values='prop', aggfunc='sum').fillna(0.0)
    pivot = pivot.sort_index()
    sns.set_style('whitegrid')
    ax = pivot.plot(kind='bar', stacked=True, figsize=(9.0, 5.2), width=0.85, colormap='tab20')
    ax.set_xlabel('Survey wave')
    ax.set_ylabel('Share')
    ax.set_title('Care structure composition')
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.18), ncol=3, frameon=False)
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.close()
    _strip_png_metadata(out_png)


def figure3(in_tsv: Path, out_png: Path) -> None:
    df = pd.read_csv(in_tsv, sep='\t').sort_values(['hcbs_in_kind_explicit', 'event_time'])
    sns.set_style('whitegrid')
    plt.figure(figsize=(8.0, 5.4))
    for key, sub in df.groupby('hcbs_in_kind_explicit'):
        sub = sub.sort_values('event_time')
        x = sub['event_time'].to_numpy()
        y = sub['att'].to_numpy()
        lower = sub['ci_low'].to_numpy()
        upper = sub['ci_high'].to_numpy()
        label = f'Explicit HCBS = {int(key)}'
        plt.plot(x, y, linewidth=1.6, label=label)
        plt.fill_between(x, lower, upper, alpha=0.12)
        plt.scatter(x, y, s=16)
    plt.axhline(0, linewidth=0.8, color='gray')
    plt.axvline(-1, linewidth=0.6, color='lightgray')
    plt.xlabel('Years to adoption')
    plt.ylabel('ATT')
    plt.title('Heterogeneity by explicit in-kind HCBS inclusion')
    plt.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.close()
    _strip_png_metadata(out_png)


def figure4(in_tsv_a: Path, in_tsv_b: Path, out_png: Path) -> None:
    df = pd.concat([pd.read_csv(in_tsv_a, sep='\t'), pd.read_csv(in_tsv_b, sep='\t')], ignore_index=True)
    wanted = [
        'any_help_need',
        'any_informal_care_need',
        'any_formal_care_need',
        'any_paid_or_community_home_care_need',
        'any_formal_or_community_care_need',
    ]
    labels = {
        'any_help_need': 'Any help',
        'any_informal_care_need': 'Informal care',
        'any_formal_care_need': 'Institutional care',
        'any_paid_or_community_home_care_need': 'Paid/community home-based care',
        'any_formal_or_community_care_need': 'Formal or community care',
    }
    df = df[df['outcome'].isin(wanted)].drop_duplicates(['outcome', 'event_time'])
    sns.set_style('whitegrid')
    fig, axes = plt.subplots(1, len(wanted), figsize=(16, 3.7), sharey=False)
    for ax, outcome in zip(axes, wanted):
        sub = df[df['outcome'] == outcome].sort_values('event_time')
        x = sub['event_time'].to_numpy()
        y = sub['att'].to_numpy()
        ax.fill_between(x, sub['ci_low'].to_numpy(), sub['ci_high'].to_numpy(), alpha=0.15)
        ax.plot(x, y, linewidth=1.4)
        ax.scatter(x, y, s=14)
        ax.axhline(0, linewidth=0.8, color='gray')
        ax.axvline(-1, linewidth=0.6, color='lightgray')
        ax.set_title(labels[outcome], fontsize=9)
        ax.set_xlabel('Years')
        ax.tick_params(labelsize=8)
    axes[0].set_ylabel('ATT')
    fig.suptitle('Care-receipt pathway estimates', y=1.02)
    fig.tight_layout()
    fig.savefig(out_png, dpi=300)
    plt.close(fig)
    _strip_png_metadata(out_png)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--out-dir', default='outputs/figures')
    args = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    out_dir = (root / args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    figure1(root / 'source_data/Additional_file_02.tsv', out_dir / 'Figure_1.png')
    figure2(root / 'source_data/Additional_file_06.tsv', out_dir / 'Figure_2.png')
    figure3(root / 'source_data/Additional_file_03.tsv', out_dir / 'Figure_3.png')
    figure4(
        root / 'source_data/Additional_file_04.tsv',
        root / 'source_data/Additional_file_05.tsv',
        out_dir / 'Figure_4.png',
    )
    _write_checksums(out_dir)


if __name__ == '__main__':
    main()
