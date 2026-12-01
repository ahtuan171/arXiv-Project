"""Persist descriptive M3 summaries separately from approval and inductive experiments."""

from __future__ import annotations
import pandas as pd
import numpy as np
from _m3_audit import write_json, KEY, PARTS, summarize
from _m3_experiment import (
    PRODUCTION_FEATURES,
    FEATURES,
    norm_text,
    surnames,
    is_abbreviated,
)


def export_summaries(audit, tables, metrics, output):
    summary = {
        "schema_version": 3,
        "integrity_status": audit["status"],
        "input_audit": "input_audit.json",
        "predictions_table_validation": audit["predictions_table_validation"],
        "full_hugging_face_dataset_schema_validation": audit[
            "full_hugging_face_dataset_schema_validation"
        ],
        "feature_definitions": {
            "production": PRODUCTION_FEATURES,
            "supplemental": FEATURES,
        },
        "evaluation_notes": [
            "No GT is distinct from a verified negative or a top-five miss with a known GT.",
            "Paper-disjoint partitions do not prove absence of every leakage mechanism.",
            "Manual provenance by triple matching and independent human review are separate checks.",
            "All-partition error analysis is descriptive and includes training examples.",
        ],
    }
    if metrics is not None:
        summary["metrics_by_partition"] = metrics.to_dict(orient="index")
    preds = [t["predictions"] for t in tables.values() if "predictions" in t]
    if len(preds) == 5 and all("label_source" in p for p in preds):
        pred = pd.concat(preds, ignore_index=True)
        rows = {
            f"{p}_{s}": summarize(pred[pred.partition.eq(p) & pred.label_source.eq(s)])
            for p in PARTS
            for s in ["manual", "automatic"]
        }
        pd.DataFrame.from_dict(rows, orient="index").to_csv(
            output / "metrics_manual_vs_auto.csv"
        )
        summary["metrics_manual_vs_auto"] = rows
    quotas = [r["quotas"] for r in audit["members"].values() if "quotas" in r]
    summary["labelling_quota_summary"] = {
        "distinct_members": len(tables),
        "members_reconciled": len(quotas),
        "quota_passed": len(quotas) == 5 and audit["status"] == "inputs_validated",
        "status": "requires independent manual curation evidence"
        if len(quotas) == 5 and audit["status"] != "inputs_validated"
        else "incomplete"
        if len(quotas) < 5
        else "validated",
        "per_member": {m: r.get("quotas") for m, r in audit["members"].items()},
    }
    benchmarks = [
        t["model_benchmark"] for t in tables.values() if "model_benchmark" in t
    ]
    if len(benchmarks) == 5:
        b = pd.concat(benchmarks, ignore_index=True)
        if (
            b.duplicated(["member_id", "model"]).any()
            or not b.groupby("model").member_id.nunique().eq(5).all()
        ):
            raise ValueError(
                "Model means require one record/model from each of five members"
            )
        numeric = [c for c in b if c not in {"model", "member_id"}]
        b[numeric] = b[numeric].apply(pd.to_numeric, errors="raise")
        means = b.groupby("model", sort=False)[numeric].mean()
        means.to_csv(output / "model_benchmark_5members_mean.csv")
        summary["model_benchmark_mean_5members"] = means.to_dict(orient="index")
    importances = [
        t["feature_importance"] for t in tables.values() if "feature_importance" in t
    ]
    if len(importances) == 5:
        f = pd.concat(importances, ignore_index=True)
        if (
            f.duplicated(["member_id", "feature"]).any()
            or not f.groupby("feature").member_id.nunique().eq(5).all()
        ):
            raise ValueError(
                "Feature importance requires five distinct members per feature"
            )
        if set(f.feature) != set(PRODUCTION_FEATURES):
            raise ValueError(
                "Production feature set differs from the documented 16 features"
            )
        f["importance_mean"] = pd.to_numeric(f.importance_mean, errors="raise")
        agg = (
            f.groupby("feature")
            .agg(
                importance_mean=("importance_mean", "mean"),
                importance_std_across_members=("importance_mean", "std"),
                members_present=("member_id", "nunique"),
            )
            .sort_values("importance_mean", ascending=False)
        )
        agg.to_csv(output / "feature_importance_5members.csv")
        summary["feature_importance_5members"] = agg.reset_index().to_dict("records")
    system = [t["system_benchmark"] for t in tables.values() if "system_benchmark" in t]
    if len(system) == 5:
        b = pd.concat(system, ignore_index=True)
        if len(b) != 5 or b.member_id.nunique() != 5:
            raise ValueError("System benchmark requires one row/member")
        cols = [c for c in b if c != "member_id"]
        b[cols] = b[cols].apply(pd.to_numeric, errors="raise")
        stages = [
            "candidate_gen_time_sec",
            "feature_eng_time_sec",
            "train_time_sec",
            "inference_time_sec",
        ]
        total = float(b.total_wall_time_sec.sum())
        summary["system_benchmark_summary"] = {
            "benchmark_type": "5_independent_member_runs_summed",
            "total_papers": int(b.total_papers.sum()),
            "total_wall_time_sec": total,
            "total_wall_time_min": total / 60,
            **{s: float(b[s].sum()) for s in stages},
            "unattributed_wall_time_sec": total - float(b[stages].sum().sum()),
            "weighted_avg_ram_mb": float(
                np.average(b.average_ram_mb, weights=b.total_wall_time_sec)
            ),
            "peak_ram_mb": float(b.peak_ram_mb.max()),
            "peak_disk_mb": float(b.peak_disk_mb.max()),
            "final_storage_mb": float(b.final_storage_mb.sum()),
        }
    write_json(output / "m3_summary.json", summary)
    return summary


def descriptive_error_factors(tables, output):
    if len(tables) != 5 or not all(
        "predictions" in t and "bibtex" in t for t in tables.values()
    ):
        return None
    if not all("rank" in t["predictions"] for t in tables.values()):
        return None
    pred = pd.concat([t["predictions"] for t in tables.values()], ignore_index=True)
    bib = pd.concat([t["bibtex"] for t in tables.values()], ignore_index=True)
    data = pred[pred["rank"] >= 0].merge(
        bib[KEY + ["title", "authors", "year", "url", "doi", "journal"]],
        on=KEY,
        how="left",
        validate="one_to_one",
        indicator=True,
    )
    if data["_merge"].ne("both").any():
        raise ValueError(
            "Missing bibliography rows in descriptive error analysis; do not shrink denominator"
        )
    masks = {
        "Còn nhiễu LaTeX trong title": data.title.fillna("")
        .astype(str)
        .str.contains(r"[\\{}$]", regex=True),
        "<= 2 tác giả": data.authors.map(surnames).map(len) <= 2,
        "Tên tác giả viết tắt": data.authors.map(is_abbreviated),
        "Có arXiv ID trong url/doi": data[["url", "doi", "journal"]]
        .fillna("")
        .astype(str)
        .agg(" ".join, axis=1)
        .str.contains(r"(?<!\d)\d{4}[.\-_]\d{4,5}(?:v\d+)?(?!\d)", regex=True),
        "Tiêu đề ngắn (< 4 từ)": data.title.map(norm_text).str.split().map(len) < 4,
        "Thiếu năm (year missing)": pd.to_numeric(data.year, errors="coerce").isna(),
    }
    rows = []
    for name, mask in masks.items():
        for value in [True, False]:
            sub = data[mask.eq(value)]
            n = len(sub)
            non1 = int(sub["rank"].ne(1).sum())
            rows.append(
                {
                    "factor": name,
                    "value": value,
                    "n": n,
                    "MRR@5": float(sub.rr.mean()) if n else None,
                    "Hit@5": float(sub["rank"].between(1, 5).mean()) if n else None,
                    "non_rank1_count": non1,
                    "non_rank1_per_10k": 10000 * non1 / n if n else None,
                }
            )
    frame = pd.DataFrame(rows)
    frame.to_csv(output / "error_factors.csv", index=False)
    return {
        "scope": "all partitions including training; descriptive, not independent test evaluation",
        "rows": rows,
    }


def audit_test_candidate_coverage(tables, output):
    """Coverage diagnostics need no model; unavailable reference files stay unknown."""
    rows = []
    for member, table in tables.items():
        if "predictions" not in table:
            continue
        pred = table["predictions"]
        positive = pred[pred.partition.eq("test") & pred.groundtruth_arxiv_id.notna()]
        bibkeys = (
            set(map(tuple, table["bibtex"][KEY].to_numpy()))
            if "bibtex" in table
            else None
        )
        refs = table.get("references")
        by_pub = (
            {p: set(g.ref_arxiv_id) for p, g in refs.groupby("arxiv_id")}
            if refs is not None
            else None
        )
        for r in positive.itertuples():
            bib_present = (
                (r.arxiv_id, r.citation_key) in bibkeys if bibkeys is not None else None
            )
            candidates = by_pub.get(r.arxiv_id, set()) if by_pub is not None else None
            rows.append(
                dict(
                    member_id=member,
                    arxiv_id=r.arxiv_id,
                    citation_key=r.citation_key,
                    label_source=getattr(
                        r, "label_source", "unverified_missing_manual_source"
                    ),
                    bib_present=bib_present,
                    references_input_available=refs is not None,
                    candidate_pairs=len(candidates)
                    if candidates is not None and bib_present
                    else 0
                    if candidates is not None and bib_present is False
                    else None,
                    gt_in_candidates=r.groundtruth_arxiv_id in candidates
                    if candidates is not None and bib_present
                    else False
                    if candidates is not None and bib_present is False
                    else None,
                )
            )
    frame = pd.DataFrame(rows)
    frame.to_csv(output / "test_candidate_coverage.csv", index=False)
    result = {
        "positive_queries_observed": len(frame),
        "source_groups": frame.groupby("label_source").size().to_dict(),
        "queries_with_unknown_reference_coverage": int(
            frame.candidate_pairs.isna().sum()
        ),
        "queries_with_zero_pairs_in_available_inputs": int(
            frame.candidate_pairs.eq(0).sum()
        ),
        "queries_without_gt_candidate_in_available_inputs": int(
            frame.gt_in_candidates.eq(False).sum()
        ),
    }
    write_json(output / "test_candidate_coverage.json", result)
    return result
