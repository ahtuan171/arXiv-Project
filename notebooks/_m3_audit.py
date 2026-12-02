"""Read-only M3 input/provenance audit. Never silently deduplicate predictions."""

from __future__ import annotations
from functools import lru_cache
import hashlib
import json
import math
import re
from pathlib import Path
import numpy as np
import pandas as pd
from src.utils import normalize_arxiv_id as pipeline_normalize, is_valid_arxiv_id

KEY = ["arxiv_id", "citation_key"]
PARTS = ["train", "valid", "test"]
CANDS = [f"cand_{i}" for i in range(1, 6)]
PRED_COLUMNS = KEY + ["partition", "groundtruth_arxiv_id"] + CANDS
REQUIRED = {
    "predictions": PRED_COLUMNS,
    "bibtex": KEY + ["title", "authors", "year", "url", "doi", "journal"],
    "references": [
        "arxiv_id",
        "ref_arxiv_id",
        "ref_title",
        "ref_authors",
        "ref_submission_date",
    ],
    "manual_labels": KEY + ["groundtruth_arxiv_id"],
    "manual_review": KEY + ["verified_id", "review_status", "reviewer"],
    "labelling_stats": [
        "manual_papers",
        "min_manual_entries_per_paper",
        "manual_total_entries",
        "manual_positives",
        "auto_papers",
        "auto_coverage_pct",
        "auto_total_entries",
        "auto_positives",
    ],
    "model_benchmark": [
        "model",
        "candidate_recall_at_20",
        "train_mrr_at_5",
        "valid_mrr_at_5",
        "test_mrr_at_5",
        "valid_mrr_at_5_pos",
        "test_mrr_at_5_pos",
        "test_hit_at_1",
        "test_hit_at_5",
        "train_time_sec",
        "inference_latency_ms",
        "peak_ram_mb",
    ],
    "feature_importance": ["feature", "importance_mean"],
    "system_benchmark": [
        "total_papers",
        "total_wall_time_sec",
        "candidate_gen_time_sec",
        "feature_eng_time_sec",
        "train_time_sec",
        "inference_time_sec",
        "average_ram_mb",
        "peak_ram_mb",
        "peak_disk_mb",
        "final_storage_mb",
    ],
}
ACCEPTED_REVIEW = {"VERIFIED", "APPROVED", "CORRECTED"}


def missing(value):
    return (
        value is None or (np.isscalar(value) and bool(pd.isna(value))) or value is pd.NA
    )


@lru_cache(maxsize=262144)
def normalize_id(value):
    """Reuse pipeline prefix/version handling; never pad historical four-digit IDs."""
    if missing(value):
        return None
    text = str(value).strip()
    if text.lower() in {"", "nan", "none", "null", "<na>", "na", "n/a", "nat"}:
        return None
    text = re.sub(r"^https?://(?:www\.)?arxiv\.org/(?:abs|pdf)/", "", text, flags=re.I)
    text = re.sub(r"\.pdf$", "", text, flags=re.I)
    text = pipeline_normalize(text)
    modern = re.fullmatch(r"(\d{4})[._](\d{4,5})", text)
    legacy = re.fullmatch(r"([A-Za-z-]+(?:\.[A-Za-z-]+)?)[/_](\d{7})", text)
    if modern:
        text = f"{modern[1]}.{modern[2]}"
    elif legacy:
        text = f"{legacy[1].lower()}/{legacy[2]}"
    if not is_valid_arxiv_id(text):
        raise ValueError(f"Invalid arXiv ID: {value!r}")
    return text


def require_columns(frame, columns, role):
    absent = sorted(set(columns) - set(frame.columns))
    if absent:
        raise ValueError(f"{role}: missing required columns {absent}")


def json_clean(value):
    if isinstance(value, dict):
        return {str(k): json_clean(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_clean(v) for v in value]
    if isinstance(value, np.generic):
        return json_clean(value.item())
    if value is None or (isinstance(value, float) and not math.isfinite(value)):
        return None
    return value


def write_json(path, value):
    Path(path).write_text(
        json.dumps(json_clean(value), ensure_ascii=False, indent=2, allow_nan=False)
        + "\n"
    )


def audit_table(raw, role, member):
    require_columns(raw, REQUIRED[role], role)
    frame = raw.copy()
    audit = {"role": role, "member_id": member, "raw_rows": len(raw)}
    key = (
        KEY
        if "citation_key" in frame
        else (["arxiv_id", "ref_arxiv_id"] if role == "references" else None)
    )
    if key:
        audit["raw_duplicate_keys"] = int(raw.duplicated(key).sum())
        duplicate_rows = raw[raw.duplicated(key, keep=False)]
        audit["raw_duplicate_rows"] = int(duplicate_rows.astype(str).duplicated().sum())
    collisions = []
    columns = [
        c
        for c in ["arxiv_id", "ref_arxiv_id", "groundtruth_arxiv_id", "verified_id"]
        + CANDS
        if c in frame
    ]
    for col in columns:
        before = frame[col].map(lambda x: None if missing(x) else str(x))
        frame[col] = frame[col].map(normalize_id)
        reps = (
            pd.DataFrame({"canonical": frame[col], "raw": before})
            .dropna()
            .drop_duplicates()
        )
        for canonical, group in reps.groupby("canonical", sort=True):
            if len(group) > 1:
                collisions.append(
                    {
                        "column": col,
                        "canonical": canonical,
                        "raw_representations": sorted(group.raw.tolist()),
                    }
                )
    audit["normalization_collisions"] = collisions
    if "citation_key" in frame:
        if (
            frame.citation_key.isna().any()
            or frame.citation_key.astype(str).str.strip().eq("").any()
        ):
            raise ValueError(f"{role}: missing citation key")
        frame["citation_key"] = frame.citation_key.astype(
            str
        )  # exact key; no heuristic trimming/rewriting
    if "arxiv_id" in frame and frame.arxiv_id.isna().any():
        raise ValueError(f"{role}: missing publication ID")
    if key:
        audit["normalized_duplicate_keys"] = int(frame.duplicated(key).sum())
    frame["member_id"] = member
    return frame, audit


def add_rank(pred):
    require_columns(pred, PRED_COLUMNS, "predictions")
    pred = pred.copy()
    ranks = []
    for row in pred.itertuples():
        gt = normalize_id(row.groundtruth_arxiv_id)
        candidates = [normalize_id(getattr(row, c)) for c in CANDS]
        ranks.append(
            -1 if gt is None else (candidates.index(gt) + 1 if gt in candidates else 0)
        )
    pred["rank"] = ranks
    pred["rr"] = [1 / r if r > 0 else 0.0 for r in ranks]
    return pred


def summarize(frame):
    pos = frame[frame["rank"] >= 0]
    return dict(
        publications=int(frame.arxiv_id.nunique()),
        entries=len(frame),
        positive_entries=len(pos),
        no_groundtruth=int((frame["rank"] < 0).sum()),
        **{
            "MRR@5_all": float(frame.rr.mean()) if len(frame) else None,
            "MRR@5_pos": float(pos.rr.mean()) if len(pos) else None,
            "Hit@1_pos": float(pos["rank"].eq(1).mean()) if len(pos) else None,
            "Hit@3_pos": float(pos["rank"].between(1, 3).mean()) if len(pos) else None,
            "Hit@5_pos": float(pos["rank"].between(1, 5).mean()) if len(pos) else None,
        },
    )


def verify_label_membership(pred, labels):
    """Check source labels by full key and GT without inferring human review."""
    require_columns(labels, REQUIRED["manual_labels"], "manual_labels")
    if labels.duplicated(KEY).any():
        raise ValueError("Duplicate manual label keys")
    pubs = set(labels.arxiv_id)
    subset = pred[pred.arxiv_id.isin(pubs)]
    joined = subset.merge(
        labels[KEY + ["groundtruth_arxiv_id"]],
        on=KEY,
        how="outer",
        suffixes=("_pred", "_label"),
        indicator=True,
        validate="one_to_one",
    )
    bad = joined["_merge"].ne("both") | ~joined.groundtruth_arxiv_id_pred.fillna(
        "NO_GT"
    ).eq(joined.groundtruth_arxiv_id_label.fillna("NO_GT"))
    if bad.any():
        raise ValueError(
            f"Manual prediction/source-label mismatch: {int(bad.sum())} rows"
        )
    result = pred.copy()
    result["label_source"] = np.where(result.arxiv_id.isin(pubs), "manual", "automatic")
    return result, dict(
        manual_publications=len(pubs),
        source_label_rows=len(labels),
        exact_prediction_matches=len(subset),
        human_curation_verified=False,
    )


def verify_manual(pred, labels, review):
    """Join exact (publication, citation key, normalized GT); require review evidence."""
    require_columns(labels, REQUIRED["manual_labels"], "manual_labels")
    require_columns(review, REQUIRED["manual_review"], "manual_review")
    if labels.duplicated(KEY).any() or review.duplicated(KEY).any():
        raise ValueError("Duplicate manual label/review keys")
    merged = labels.merge(
        review[KEY + ["verified_id", "review_status", "reviewer"]],
        on=KEY,
        how="outer",
        indicator=True,
        validate="one_to_one",
    )
    approved = (
        merged.review_status.fillna("")
        .astype(str)
        .str.strip()
        .str.upper()
        .isin(ACCEPTED_REVIEW)
    )
    reviewed = merged.reviewer.fillna("").astype(str).str.strip().ne("")
    equal = merged.groundtruth_arxiv_id.fillna("NO_GT").eq(
        merged.verified_id.fillna("NO_GT")
    )
    conflicts = merged["_merge"].ne("both") | ~equal
    if conflicts.any():
        raise ValueError(f"Curated review GT/key conflict: {int(conflicts.sum())} rows")
    failures = ~approved | ~reviewed
    if failures.any():
        raise ValueError(
            f"Manual curation not established for {int(failures.sum())} rows (missing/unapproved reviewer)"
        )
    pubs = set(labels.arxiv_id)
    subset = pred[pred.arxiv_id.isin(pubs)]
    joined = subset.merge(
        labels[KEY + ["groundtruth_arxiv_id"]],
        on=KEY,
        how="outer",
        suffixes=("_pred", "_label"),
        indicator=True,
        validate="one_to_one",
    )
    bad = joined["_merge"].ne("both") | ~joined.groundtruth_arxiv_id_pred.fillna(
        "NO_GT"
    ).eq(joined.groundtruth_arxiv_id_label.fillna("NO_GT"))
    if bad.any():
        raise ValueError(
            f"Manual prediction/curated-label mismatch: {int(bad.sum())} rows"
        )
    result = pred.copy()
    result["label_source"] = np.where(result.arxiv_id.isin(pubs), "manual", "automatic")
    return result, dict(
        manual_publications=len(pubs),
        curated_rows=len(labels),
        exact_prediction_matches=len(subset),
        all_reviewed=True,
    )


def quotas(pred, labels, bib, refs, claimed):
    require_columns(claimed, REQUIRED["labelling_stats"], "labelling_stats")
    if len(claimed) != 1:
        raise ValueError("Expected exactly one quota row per distinct member")
    man = set(labels.arxiv_id)
    auto = set(pred.arxiv_id) - man
    eligible = (set(bib.arxiv_id) & set(refs.arxiv_id)) - man
    per = labels.groupby("arxiv_id").size()
    if len(man) < 5 or len(labels) < 100 or per.min() < 20:
        raise ValueError(
            "Per-member manual quota failed (>=5 papers, >=20 entries each, >=100 entries)"
        )
    if (
        not auto.issubset(eligible)
        or not eligible
        or len(auto) < math.ceil(0.10 * len(eligible))
    ):
        raise ValueError(
            "Per-member automatic quota failed (>=10% of eligible non-manual papers)"
        )
    manual_rows = pred[pred.arxiv_id.isin(man)]
    auto_rows = pred[pred.arxiv_id.isin(auto)]
    actual = dict(
        manual_papers=len(man),
        min_manual_entries_per_paper=int(per.min()),
        manual_total_entries=len(manual_rows),
        manual_positives=int(manual_rows.groundtruth_arxiv_id.notna().sum()),
        auto_papers=len(auto),
        auto_coverage_pct=100 * len(auto) / len(eligible),
        auto_total_entries=len(auto_rows),
        auto_positives=int(auto_rows.groundtruth_arxiv_id.notna().sum()),
        eligible_auto_papers=len(eligible),
    )
    for key in REQUIRED["labelling_stats"]:
        tolerance = 0.011 if key == "auto_coverage_pct" else 0
        if abs(float(claimed.iloc[0][key]) - actual[key]) > tolerance:
            raise ValueError(f"Quota export mismatch: {key}")
    return actual


def run_audit(manifest_path, output):
    manifest_path = Path(manifest_path)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(manifest_path.read_text())
    members = manifest.get("members", [])
    ids = [str(m.get("member_id", "")) for m in members]
    audit = {
        "status": "blocked",
        "blockers": [],
        "inputs": [],
        "tables": [],
        "members": {},
        "predictions_table_validation": {},
        "full_hugging_face_dataset_schema_validation": {
            "status": "not_performed",
            "reason": "This audit validates predictions and selected input tables, not the complete HF dataset schema.",
        },
    }
    if len(ids) != 5 or len(set(ids)) != 5 or any(not i for i in ids):
        audit["blockers"].append(
            "Exactly five distinct nonempty member IDs are required; observed "
            + repr(ids)
        )
    tables = {}
    observed = []
    for member in members:
        mid = str(member.get("member_id", ""))
        loaded = {}
        for role in REQUIRED:
            source = member.get(role)
            if not source:
                audit["blockers"].append(f"{mid}: missing binding for {role}")
                continue
            p = (manifest_path.parent / source).resolve()
            if not p.is_file():
                audit["blockers"].append(f"{mid}/{role}: missing input {p.name}")
                continue
            audit["inputs"].append(
                dict(
                    member_id=mid,
                    role=role,
                    name=p.name,
                    bytes=p.stat().st_size,
                    sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                )
            )
            try:
                raw = (
                    pd.read_parquet(p)
                    if p.suffix.lower() == ".parquet"
                    else pd.read_csv(p, dtype=str, keep_default_na=False)
                )
                frame, report = audit_table(raw, role, mid)
                audit["tables"].append(report)
                if report.get("normalized_duplicate_keys", 0):
                    audit["blockers"].append(
                        f"{mid}/{role}: duplicate keys retained for audit; no deduplication applied"
                    )
                loaded[role] = frame
            except (ValueError, TypeError, KeyError) as error:
                audit["blockers"].append(f"{mid}/{role}: {error}")
        tables[mid] = loaded
        if "predictions" in loaded:
            pred = loaded["predictions"]
            if pred.duplicated(KEY).any():
                continue
            pred["partition"] = pred.partition.astype(str).str.strip().str.lower()
            invalid = sorted(set(pred.partition) - set(PARTS))
            overlapping = pred.groupby("arxiv_id").partition.nunique().gt(1).sum()
            if invalid or overlapping:
                audit["blockers"].append(
                    f"{mid}: invalid partitions {invalid}; overlapping papers {overlapping}"
                )
                continue
            pred = add_rank(pred)
            loaded["predictions"] = pred
            observed.append(pred)
        if all(k in loaded for k in ["predictions", "manual_labels"]):
            try:
                loaded["predictions"], membership = verify_label_membership(
                    loaded["predictions"], loaded["manual_labels"]
                )
                audit["members"].setdefault(mid, {})["manual_label_membership"] = (
                    membership
                )
            except ValueError as error:
                audit["blockers"].append(f"{mid}: {error}")
        if all(k in loaded for k in ["predictions", "manual_labels", "manual_review"]):
            try:
                loaded["predictions"], provenance = verify_manual(
                    loaded["predictions"],
                    loaded["manual_labels"],
                    loaded["manual_review"],
                )
                audit["members"].setdefault(mid, {})["manual_provenance"] = provenance
            except ValueError as error:
                audit["blockers"].append(f"{mid}: {error}")
        if all(
            k in loaded
            for k in [
                "predictions",
                "manual_labels",
                "bibtex",
                "references",
                "labelling_stats",
            ]
        ):
            try:
                audit["members"].setdefault(mid, {})["quotas"] = quotas(
                    loaded["predictions"],
                    loaded["manual_labels"],
                    loaded["bibtex"],
                    loaded["references"],
                    loaded["labelling_stats"],
                )
            except ValueError as error:
                audit["blockers"].append(f"{mid}: {error}")
    observed_metrics = None
    if observed:
        allpred = pd.concat(observed, ignore_index=True)
        crossdups = int(allpred.duplicated(KEY).sum())
        crossleak = int(allpred.groupby("arxiv_id").partition.nunique().gt(1).sum())
        audit["predictions_table_validation"] = dict(
            raw_duplicates_audited=True,
            normalized_cross_member_duplicate_keys=crossdups,
            publication_split_overlaps=crossleak,
            observed_members=len(observed),
        )
        if crossdups or crossleak:
            audit["blockers"].append(
                "Cross-member prediction keys or publication partitions overlap"
            )
        else:
            observed_metrics = pd.DataFrame.from_dict(
                {
                    **{p: summarize(allpred[allpred.partition.eq(p)]) for p in PARTS},
                    "ALL": summarize(allpred),
                },
                orient="index",
            )
            observed_metrics.to_csv(output / "observed_prediction_metrics.csv")
            if len(observed) == 5:
                observed_metrics.to_csv(output / "metrics_by_partition.csv")
            audit["observed_metrics_scope"] = (
                "Available predictions only; not an approved five-member result or curated-label validation."
            )
    if not audit["blockers"]:
        audit["status"] = "inputs_validated"
    write_json(output / "input_audit.json", audit)
    return audit, tables, observed_metrics
