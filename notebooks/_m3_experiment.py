"""Supplemental 14-feature experiment: train-only TF-IDF, complete query denominators."""

from __future__ import annotations
import ast
import hashlib
import json
import re
import unicodedata
import warnings
from difflib import SequenceMatcher
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import roc_auc_score
from _m3_audit import KEY, normalize_id, write_json

FEATURES = [
    "arxiv_id_exact_match",
    "title_exact_norm",
    "title_jaccard",
    "title_char_ngram_cosine",
    "title_word_tfidf_cosine",
    "title_seq_ratio",
    "title_len_ratio",
    "title_in_ref_title",
    "author_surname_jaccard",
    "first_author_match",
    "author_count_diff",
    "year_exact_match",
    "year_abs_diff",
    "year_missing",
]
PRODUCTION_FEATURES = FEATURES + [
    "citation_count_in_paper",
    "cited_in_intro_or_related",
]
ARXIV_RE = re.compile(
    r"(?<![\w])(?:\d{4}[._]\d{4,5}|[A-Za-z-]+(?:\.[A-Za-z-]+)?[/_]\d{7})(?:v\d+)?(?!\d)"
)


def norm_text(value):
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return ""
    text = unicodedata.normalize("NFKD", str(value))
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"\\[a-zA-Z]+\*?", " ", text)
    text = re.sub(r"[{}$\\^_~]", " ", text)
    text = re.sub(r"[^a-z0-9 ]+", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def parse_authors(value):
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return []
    if isinstance(value, (list, tuple, np.ndarray)):
        return [str(a) for a in value]
    text = str(value).strip()
    if text.startswith("["):
        try:
            return [str(a) for a in ast.literal_eval(text)]
        except (ValueError, SyntaxError):
            found = re.findall(r"'([^']+)'|\"([^\"]+)\"", text)
            if found:
                return [a or b for a, b in found]
    return [a for a in re.split(r"\s+and\s+|;|\|", text) if a.strip()]


def surnames(value):
    result = []
    for a in parse_authors(value):
        a = a.strip()
        name = a.split(",")[0] if "," in a else (a.split()[-1] if a.split() else "")
        name = norm_text(name).replace(" ", "")
        if name and name not in {"others", "al"}:
            result.append(name)
    return result


def is_abbreviated(value):
    for a in parse_authors(value):
        tokens = [t.strip(".") for t in re.split(r"[\s,]+", a) if t.strip(".")]
        if len(tokens) >= 2 and any(len(t) == 1 for t in tokens):
            return True
    return False


def prepare_queries(pred, bib, refs, seed=42):
    positive = pred[pred.groundtruth_arxiv_id.notna()].copy()
    keep = set(
        positive.loc[
            positive.partition.isin(["valid", "test"])
            | positive.label_source.eq("manual"),
            "arxiv_id",
        ]
    )
    train_auto = sorted(
        set(
            positive.loc[
                positive.partition.eq("train") & positive.label_source.eq("automatic"),
                "arxiv_id",
            ]
        )
    )
    if len(train_auto) > 150:
        train_auto = sorted(
            np.random.default_rng(seed).choice(train_auto, 150, replace=False).tolist()
        )
    keep.update(train_auto)
    queries = positive[positive.arxiv_id.isin(keep)].merge(
        bib[KEY + ["title", "authors", "year", "url", "doi", "journal"]],
        on=KEY,
        how="left",
        validate="one_to_one",
        indicator="bib_join",
    )
    queries["title_n"] = queries.title.map(norm_text)
    queries["auth_s"] = queries.authors.map(surnames)
    queries["year_n"] = pd.to_numeric(queries.year, errors="coerce")
    refs = refs[refs.arxiv_id.isin(keep)].copy()
    refs["title_n"] = refs.ref_title.map(norm_text)
    refs["auth_s"] = refs.ref_authors.map(surnames)
    refs["year_n"] = pd.to_datetime(
        refs.ref_submission_date, errors="coerce", format="mixed", utc=True
    ).dt.year
    return queries.sort_values(KEY).reset_index(drop=True), refs.sort_values(
        ["arxiv_id", "ref_arxiv_id"]
    ).reset_index(drop=True)


def fit_vectorizers(queries, refs):
    train = queries[queries.partition.eq("train")]
    papers = set(train.arxiv_id)
    documents = (
        pd.concat(
            [train.title_n, refs.loc[refs.arxiv_id.isin(papers), "title_n"]],
            ignore_index=True,
        )
        .fillna("")
        .astype(str)
        .tolist()
    )
    # Fit vocabulary AND IDF on training documents only. No held-out refitting.
    word = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(documents)
    char = TfidfVectorizer(
        analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True
    ).fit(documents)
    evidence = dict(
        fit_partition="train",
        fit_publications=sorted(papers),
        fit_documents=len(documents),
        fit_corpus_sha256=hashlib.sha256(
            json.dumps(documents, ensure_ascii=False).encode()
        ).hexdigest(),
        word_vocabulary=len(word.vocabulary_),
        char_vocabulary=len(char.vocabulary_),
        validation_and_test="transform only",
        sequence_similarity="difflib.SequenceMatcher (fixed; no optional rapidfuzz switch)",
    )
    return word, char, evidence


def build_pairs(queries, refs, word, char):
    refgroups = {
        p: g.reset_index(drop=True) for p, g in refs.groupby("arxiv_id", sort=True)
    }
    pairs = []
    coverage = []
    for paper, group in queries.groupby("arxiv_id", sort=True):
        candidates = refgroups.get(paper, pd.DataFrame())
        for _, entry in group.iterrows():
            n = 0 if candidates.empty or entry.bib_join != "both" else len(candidates)
            gt_present = n > 0 and entry.groundtruth_arxiv_id in set(
                candidates.ref_arxiv_id
            )
            coverage.append(
                {
                    **{k: entry[k] for k in KEY + ["partition", "label_source"]},
                    "bib_present": entry.bib_join == "both",
                    "candidate_pairs": n,
                    "gt_in_candidates": bool(gt_present),
                }
            )
            if n == 0:
                continue
            wsim = (
                word.transform([entry.title_n]) @ word.transform(candidates.title_n).T
            ).toarray()[0]
            csim = (
                char.transform([entry.title_n]) @ char.transform(candidates.title_n).T
            ).toarray()[0]
            ta = set(entry.title_n.split())
            ea = set(entry.auth_s)
            blob = " ".join(str(entry.get(c, "")) for c in ["url", "doi", "journal"])
            ids = {normalize_id(m.group()) for m in ARXIV_RE.finditer(blob)}
            for j, ref in enumerate(candidates.itertuples()):
                ra = set(ref.auth_s)
                tb = set(ref.title_n.split())
                la, lb = len(entry.title_n), len(ref.title_n)
                year_missing = int(pd.isna(entry.year_n) or pd.isna(ref.year_n))
                year_diff = (
                    abs(float(entry.year_n) - float(ref.year_n))
                    if not year_missing
                    else np.nan
                )
                pairs.append(
                    {
                        **{k: entry[k] for k in KEY + ["partition", "label_source"]},
                        "ref_arxiv_id": ref.ref_arxiv_id,
                        "y": int(ref.ref_arxiv_id == entry.groundtruth_arxiv_id),
                        "arxiv_id_exact_match": int(ref.ref_arxiv_id in ids),
                        "title_exact_norm": int(
                            bool(entry.title_n) and entry.title_n == ref.title_n
                        ),
                        "title_jaccard": len(ta & tb) / max(len(ta | tb), 1),
                        "title_char_ngram_cosine": float(csim[j]),
                        "title_word_tfidf_cosine": float(wsim[j]),
                        "title_seq_ratio": SequenceMatcher(
                            None, entry.title_n, ref.title_n
                        ).ratio(),
                        "title_len_ratio": min(la, lb) / max(la, lb, 1),
                        "title_in_ref_title": int(
                            bool(entry.title_n)
                            and bool(ref.title_n)
                            and (
                                entry.title_n in ref.title_n
                                or ref.title_n in entry.title_n
                            )
                        ),
                        "author_surname_jaccard": len(ea & ra) / max(len(ea | ra), 1),
                        "first_author_match": int(
                            bool(entry.auth_s)
                            and bool(ref.auth_s)
                            and entry.auth_s[0] == ref.auth_s[0]
                        ),
                        "author_count_diff": abs(len(entry.auth_s) - len(ref.auth_s)),
                        "year_exact_match": int(not year_missing and year_diff == 0),
                        "year_abs_diff": year_diff,
                        "year_missing": year_missing,
                    }
                )
    return pd.DataFrame(
        pairs,
        columns=KEY + ["partition", "label_source", "ref_arxiv_id", "y"] + FEATURES,
    ), pd.DataFrame(coverage)


def score_queries(scored, universe):
    """Left-join scores onto every positive query; no pairs or no GT candidate => RR=0."""
    grouped = {
        k: g.sort_values(
            ["score", "ref_arxiv_id"], ascending=[False, True], kind="stable"
        )
        for k, g in scored.groupby(KEY, sort=True)
    }
    rows = []
    for row in universe.itertuples():
        group = grouped.get((row.arxiv_id, row.citation_key))
        rank = 0
        if group is not None:
            positions = np.flatnonzero(group.y.to_numpy() == 1)
            if len(positions) and positions[0] < 5:
                rank = int(positions[0]) + 1
        rows.append(
            {
                "arxiv_id": row.arxiv_id,
                "citation_key": row.citation_key,
                "label_source": row.label_source,
                "rr": 1 / rank if rank else 0.0,
                "hit1": int(rank == 1),
            }
        )
    return pd.DataFrame(rows, columns=KEY + ["label_source", "rr", "hit1"])


def fit_classifier(train, features):
    """Keep the original objective; refuse to certify an unconverged optimizer."""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        model = LogisticRegression(
            max_iter=5000,
            class_weight="balanced",
            random_state=42,
            solver="lbfgs",
            C=1.0,
            tol=1e-4,
        )
        model.fit(train[features].fillna(-1.0), train.y)
    report = dict(
        solver="lbfgs",
        max_iter=5000,
        C=1.0,
        tol=1e-4,
        iterations=int(model.n_iter_.max()),
        converged=not any(issubclass(w.category, ConvergenceWarning) for w in caught),
        warnings=[str(w.message) for w in caught],
    )
    return model, report


def run_experiment(pred, bib, refs, output, expected=None):
    queries, refs = prepare_queries(pred, bib, refs)
    test = queries[queries.partition.eq("test")]
    denominators = {
        s: int(test.label_source.eq(s).sum()) for s in ["manual", "automatic"]
    }
    denominators["pooled"] = len(test)
    if expected is not None and denominators != expected:
        raise ValueError(
            f"Test positive denominators differ: observed {denominators}; expected {expected}"
        )
    word, char, evidence = fit_vectorizers(queries, refs)
    pairs, coverage = build_pairs(queries, refs, word, char)
    coverage.to_csv(output / "candidate_pair_coverage.csv", index=False)
    evidence["test_positive_denominators"] = denominators
    evidence["coverage_by_partition"] = (
        coverage.groupby("partition")
        .agg(
            queries=("citation_key", "size"),
            no_pairs=("candidate_pairs", lambda x: int(x.eq(0).sum())),
            no_gt_candidate=("gt_in_candidates", lambda x: int((~x).sum())),
        )
        .to_dict(orient="index")
    )
    write_json(output / "ablation_reproducibility.json", evidence)
    train = pairs[pairs.partition.eq("train")]
    testpairs = pairs[pairs.partition.eq("test")]
    if train.empty or train.y.nunique() != 2:
        raise ValueError("Training candidate pairs need both classes")
    configs = {
        "Full (14 đặc trưng)": FEATURES,
        "Bỏ arxiv_id_exact_match (13 đặc trưng)": [
            f for f in FEATURES if f != "arxiv_id_exact_match"
        ],
        "Bỏ heuristic gán nhãn (bỏ arxiv_id + title_exact + title_seq)": [
            f
            for f in FEATURES
            if f not in {"arxiv_id_exact_match", "title_exact_norm", "title_seq_ratio"}
        ],
        "Chỉ Tác giả + Năm (5 đặc trưng)": [
            "author_surname_jaccard",
            "first_author_match",
            "author_count_diff",
            "year_exact_match",
            "year_abs_diff",
        ],
    }
    records = []
    evidence["optimizer_fits"] = []
    for name, features in configs.items():
        model, fit = fit_classifier(train, features)
        evidence["optimizer_fits"].append({"configuration": name, **fit})
        write_json(output / "ablation_reproducibility.json", evidence)
        if not fit["converged"]:
            raise ValueError(
                f"Ablation optimizer did not converge: {name}; no final scores exported"
            )
        scored = testpairs.copy()
        scored["score"] = (
            model.predict_proba(testpairs[features].fillna(-1.0))[:, 1]
            if len(testpairs)
            else pd.Series(dtype=float)
        )
        outcomes = score_queries(scored, test)
        records.append(
            {
                "Cấu hình Ablation": name,
                "Số features": len(features),
                "Test MRR@5_pos (All)": float(outcomes.rr.mean()),
                "Test Hit@1_pos (All)": float(outcomes.hit1.mean()),
                "Test MRR@5_pos (Manual)": float(
                    outcomes.loc[outcomes.label_source.eq("manual"), "rr"].mean()
                ),
                "Test MRR@5_pos (Auto)": float(
                    outcomes.loc[outcomes.label_source.eq("automatic"), "rr"].mean()
                ),
            }
        )
    results = pd.DataFrame(records)
    results.to_csv(output / "ablation_study.csv", index=False)
    auc = {}
    for feature in FEATURES:
        data = pairs[[feature, "y"]].dropna()
        if data.y.nunique() == 2:
            auc[feature] = roc_auc_score(
                data.y,
                -data[feature]
                if feature in {"year_abs_diff", "author_count_diff", "year_missing"}
                else data[feature],
            )
    pd.Series(auc, name="roc_auc").sort_values().to_csv(output / "feature_auc.csv")
    return results, evidence
