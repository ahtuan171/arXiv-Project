"""Read-only, per-publication reconciliation of M2 statistics and exported BibTeX."""

from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import pandas as pd
from src.utils import normalize_arxiv_id


def paper_id(value):
    if pd.isna(value):
        raise ValueError("Missing arxiv_id")
    return normalize_arxiv_id(str(value)).replace("_", ".")


def reconcile(stats, bibliography):
    for name, frame, columns in [
        ("stats", stats, ["arxiv_id", "dedup_bib_count"]),
        ("bibliography", bibliography, ["arxiv_id", "citation_key"]),
    ]:
        missing = set(columns) - set(frame.columns)
        if missing:
            raise ValueError(f"{name}: missing columns {sorted(missing)}")
    stats = stats.copy()
    bibliography = bibliography.copy()
    stats["arxiv_id"] = stats.arxiv_id.map(paper_id)
    bibliography["arxiv_id"] = bibliography.arxiv_id.map(paper_id)
    if stats.arxiv_id.duplicated().any():
        raise ValueError(
            "Duplicate publication statistics; do not sum overlapping exports"
        )
    stats["dedup_bib_count"] = pd.to_numeric(stats.dedup_bib_count, errors="raise")
    bibliography["empty_key"] = (
        bibliography.citation_key.fillna("").astype(str).str.strip().eq("")
    )
    counts = bibliography.groupby("arxiv_id").agg(
        parquet_rows=("citation_key", "size"), empty_keys_present=("empty_key", "sum")
    )
    report = stats.set_index("arxiv_id")[["dedup_bib_count"]].join(counts, how="outer")
    report["missing_stats"] = report.dedup_bib_count.isna()
    report[["parquet_rows", "empty_keys_present"]] = (
        report[["parquet_rows", "empty_keys_present"]].fillna(0).astype(int)
    )
    report["delta_stats_minus_export"] = report.dedup_bib_count - report.parquet_rows
    summary = dict(
        stats_total=int(stats.dedup_bib_count.sum()),
        parquet_total=len(bibliography),
        delta=int(stats.dedup_bib_count.sum()) - len(bibliography),
        papers_in_stats=len(stats),
        papers_in_export=int(bibliography.arxiv_id.nunique()),
        empty_keys_present=int(bibliography.empty_key.sum()),
        duplicate_export_keys=int(
            bibliography.duplicated(["arxiv_id", "citation_key"]).sum()
        ),
        discrepant_papers=int(report.delta_stats_minus_export.ne(0).sum()),
        cause="unresolved"
        if report.delta_stats_minus_export.ne(0).any()
        else "no discrepancy in supplied scope",
        causal_limit="Exported empty-key counts do not prove earlier filtering; require before/after rows or export logs.",
    )
    return report.reset_index(), summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stats", type=Path, nargs="+", required=True)
    parser.add_argument("--parquet", type=Path, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    stats = pd.concat(
        [pd.read_csv(p, dtype={"arxiv_id": str}) for p in args.stats], ignore_index=True
    )
    bib = pd.concat(
        [
            pd.read_parquet(p, columns=["arxiv_id", "citation_key"])
            for p in args.parquet
        ],
        ignore_index=True,
    )
    rows, summary = reconcile(stats, bib)
    summary["inputs"] = [
        dict(
            name=p.name,
            bytes=p.stat().st_size,
            sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
        )
        for p in args.stats + args.parquet
    ]
    rows.to_csv(args.output / "m2_bib_reconciliation.csv", index=False)
    (args.output / "m2_bib_reconciliation.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
