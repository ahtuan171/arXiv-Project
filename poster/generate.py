#!/usr/bin/env python3
"""Create compact A2 figures from frozen summaries; never execute research pipelines."""

from __future__ import annotations
from generate_supplementary import source_totals
import argparse
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
import numpy as np

from generate_supplementary import read_csv, load_json, validate, FEATURE_NAMES
from rendering import (
    INK,
    SECONDARY,
    GRAY,
    FILL,
    PAPER,
    PALETTE,
    canvas,
    note,
    editorial_axis,
    diagram_axis,
    box,
    arrow,
    Exporter,
    contact_sheet,
)

ROOT = Path(__file__).resolve().parent


def number(row, key):
    return int(float(row[key]))


def dedup(ex, m2):
    rows = read_csv("m2_dedup_by_versions.csv", "m2")
    labels = [r["ver_group"] + "\n" + f"n = {int(r['papers']):,}" for r in rows]
    el = np.array([float(r["el_reduction_pct"]) for r in rows])
    bib = np.array([float(r["bib_reduction_pct"]) for r in rows])
    y = np.arange(len(rows))
    fig = canvas(
        "Cross-version deduplication",
        "Records removed, by number of TeX versions",
        4.35,
    )
    ax = editorial_axis(fig, (0.24, 0.25, 0.63, 0.51))
    for off, vals, color, hatch, label in [
        (-0.18, el, INK, None, "Elements"),
        (0.18, bib, FILL, "////", "Bibliography"),
    ]:
        bars = ax.barh(
            y + off,
            vals,
            height=0.31,
            color=color,
            hatch=hatch,
            edgecolor=INK,
            linewidth=0.5,
            label=label,
        )
        for bar, v in zip(bars, vals):
            ax.text(
                v + 1.2,
                bar.get_y() + bar.get_height() / 2,
                f"{v:.2f}%",
                va="center",
                fontsize=11,
            )
    ax.set(
        yticks=y,
        yticklabels=labels,
        xlim=(0, 90),
        ylim=(3.6, -0.6),
        xticks=[0, 25, 50, 75],
        xlabel="Reduction relative to raw records (%)",
    )
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(-0.1, 1.01),
        ncol=2,
        borderaxespad=0,
        columnspacing=1,
    )
    m = m2["m2_metrics"]
    note(
        fig,
        f"Overall: {m['overall_element_dedup_reduction_pct']:.2f}% elements; {m['overall_bib_dedup_reduction_pct']:.2f}% bibliography.\nRatios of sums; 1-version removal is within-version.",
    )
    values = dict(
        element_percent=el.tolist(),
        bibliography_percent=bib.tolist(),
        papers=[int(r["papers"]) for r in rows],
    )
    ex.save(
        fig,
        "01_m2_dedup",
        "priority",
        ["m2/m2_dedup_by_versions.csv", "m2/m2_summary.json"],
        ["el_reduction_pct", "bib_reduction_pct", "papers"],
        "Successful deduplication; grouped by total_tex_versions",
        values,
        "Grouped horizontal bars; zero baseline; solid and hatch",
    )

    fig = canvas(
        "Cross-version deduplication",
        "Alternative view • ordered TeX-version groups",
        4.0,
    )
    ax = editorial_axis(fig, (0.13, 0.27, 0.80, 0.48), grid="y")
    x = np.arange(4)
    ax.plot(x, el, color=INK, marker="o", lw=1.5, label="Elements")
    ax.plot(
        x,
        bib,
        color=SECONDARY,
        marker="s",
        markerfacecolor=PAPER,
        ls="--",
        lw=1.3,
        label="Bibliography",
    )
    for vals, dy in [(el, -17), (bib, 9)]:
        for i, v in enumerate(vals):
            ax.annotate(
                f"{v:.2f}",
                (i, v),
                xytext=(0, dy),
                textcoords="offset points",
                ha="center",
                fontsize=11,
            )
    ax.set(
        xlim=(-0.3, 3.3),
        ylim=(-8, 88),
        xticks=x,
        xticklabels=["1", "2", "3", "4+"],
        yticks=[0, 25, 50, 75],
        xlabel="Number of TeX versions",
        ylabel="Removed (%)",
    )
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(0, 1.02),
        ncol=2,
        borderaxespad=0,
        columnspacing=1,
    )
    note(
        fig,
        "Same grouped statistics as figure 01; lines connect categories.\nThe 4+ group is a bin, not an observed version count of four.",
    )
    ex.save(
        fig,
        "01b_m2_dedup_line",
        "alternatives",
        ["m2/m2_dedup_by_versions.csv"],
        ["el_reduction_pct", "bib_reduction_pct"],
        "Same values and denominators as grouped bars",
        values,
        "Ordered-category line comparison; 4+ is a bin",
    )


def completeness(ex, m2):
    a = m2["bibtex_parquet_audit"]
    fields = a["field_completeness"]
    vals = [v["populated_pct"] for v in fields.values()]
    fig = canvas(
        "Bibliographic completeness",
        f"M2 audited export • {a['total_entries']:,} entries",
        3.7,
    )
    ax = editorial_axis(fig, (0.22, 0.25, 0.57, 0.49))
    y = np.arange(len(vals))
    ax.barh(
        y,
        [100] * len(vals),
        height=0.55,
        color=FILL,
        hatch="///",
        edgecolor=GRAY,
        linewidth=0.4,
    )
    ax.barh(y, vals, height=0.55, color=SECONDARY)
    ax.set(
        yticks=y,
        yticklabels=[{"url": "URL", "doi": "DOI"}.get(k, k.title()) for k in fields],
        xlim=(0, 100),
        ylim=(5.65, -0.65),
        xticks=[0, 50, 100],
        xlabel="Populated entries (%)",
    )
    for i, v in enumerate(vals):
        ax.text(
            1.28,
            i,
            f"{v:.2f}%",
            transform=ax.get_yaxis_transform(),
            ha="right",
            va="center",
            fontsize=12,
            fontweight="bold",
        )
    ax.text(1.28, 1.04, "Present", transform=ax.transAxes, ha="right", fontsize=11)
    note(
        fig,
        "Solid = present; hatch = missing. Presence is not accuracy.\nDenominator: audited Parquet, not pre-export dedup counts.",
    )
    ex.save(
        fig,
        "02_m2_completeness",
        "priority",
        ["m2/m2_summary.json"],
        [
            "bibtex_parquet_audit.field_completeness",
            "bibtex_parquet_audit.total_entries",
        ],
        "All five M2 bibliography exports",
        dict(populated_percent=vals, entries=a["total_entries"]),
        "Horizontal bars with separate aligned percentage column",
    )


def groundtruth(ex, m3, parts, groups):
    q = source_totals(groups)
    allrow = parts["ALL"]
    fig = canvas(
        "Ground-truth construction",
        "Label provenance → paper-level split → entry composition",
        5.35,
    )
    ax = diagram_axis(fig, (0.035, 0.31, 0.93, 0.53))
    for x, key, title in [(0, "manual", "Manual-source"), (0.52, "auto", "Automatic")]:
        box(
            ax,
            (x, 0.76, 0.48, 0.23),
            f"{title} • {q['total_' + key + '_papers']:,}",
            f"{q['total_' + key + '_entries']:,} entries",
            title_size=12,
            detail_size=12,
        )
        arrow(ax, (x + 0.24, 0.76), (0.5, 0.69), via=[(x + 0.24, 0.71), (0.5, 0.71)])
    box(
        ax,
        (0.17, 0.52, 0.66, 0.17),
        f"{number(allrow, 'publications'):,} labeled papers",
        f"{number(allrow, 'entries'):,} entries in pooled M3",
        dark=True,
        title_size=13,
        detail_size=11,
    )
    for i, p in enumerate(["train", "valid", "test"]):
        x = i * 0.345
        xc = x + 0.155
        arrow(ax, (0.5, 0.52), (xc, 0.35), via=[(0.5, 0.43), (xc, 0.43)])
        man = number(groups[p + "_manual"], "publications")
        aut = number(groups[p + "_automatic"], "publications")
        title = {"train": "Train", "valid": "Validation", "test": "Test"}[p]
        box(
            ax,
            (x, 0.09, 0.31, 0.26),
            f"{title}: {number(parts[p], 'publications'):,}",
            f"{man:,} manual-source\n{aut:,} automatic",
            title_size=12,
            detail_size=11,
        )
    pos = number(allrow, "positive_entries")
    no = number(allrow, "no_groundtruth")
    n = number(allrow, "entries")
    bar = editorial_axis(fig, (0.07, 0.16, 0.86, 0.07), grid=None)
    bar.barh([0], [pos], color=INK, height=0.7)
    bar.barh(
        [0],
        [no],
        left=[pos],
        color=FILL,
        hatch="///",
        edgecolor=GRAY,
        linewidth=0.5,
        height=0.7,
    )
    bar.text(
        pos / 2,
        0,
        f"{pos:,}",
        ha="center",
        va="center",
        color=PAPER,
        fontweight="bold",
        fontsize=12,
    )
    bar.text(
        pos + no / 2,
        0,
        f"{no:,}",
        ha="center",
        va="center",
        fontsize=12,
        fontweight="bold",
    )
    bar.set(xlim=(0, n), ylim=(-0.6, 0.6))
    bar.axis("off")
    fig.text(0.07, 0.245, "With ground-truth ID", fontsize=10.5)
    fig.text(0.93, 0.245, "Without ground-truth ID", fontsize=10.5, ha="right")
    note(
        fig,
        "Human curation is not independently established.\nMissing ground-truth IDs do not establish negative matches.",
    )
    values = dict(
        manual_papers=q["total_manual_papers"],
        automatic_papers=q["total_auto_papers"],
        manual_entries=q["total_manual_entries"],
        automatic_entries=q["total_auto_entries"],
        split={
            p: {
                "papers": number(parts[p], "publications"),
                "manual": number(groups[p + "_manual"], "publications"),
                "automatic": number(groups[p + "_automatic"], "publications"),
            }
            for p in ["train", "valid", "test"]
        },
        with_gt=pos,
        without_gt=no,
    )
    ex.save(
        fig,
        "03_m3_labeling_split",
        "priority",
        [
            "m3/m3_summary.json",
            "m3/metrics_by_partition.csv",
            "m3/metrics_manual_vs_auto.csv",
        ],
        [
            "labelling_quota_summary",
            "publications",
            "entries",
            "positive_entries",
            "no_groundtruth",
        ],
        "Pooled corpus; publication split; label-source categories",
        values,
        "Counted flow diagram plus proportional stacked entry bar",
    )


def feature_auc(ex):
    rows = sorted(
        read_csv("feature_auc.csv"), key=lambda r: float(r["roc_auc"]), reverse=True
    )
    vals = np.array([float(r["roc_auc"]) for r in rows])
    fig = canvas(
        "Pairwise feature discrimination", "14 features • ranked by ROC-AUC", 5.65
    )
    ax = editorial_axis(fig, (0.46, 0.19, 0.40, 0.60))
    y = np.arange(len(rows))
    ax.hlines(y, 0.5, vals, color=GRAY, lw=1.5)
    ax.scatter(vals, y, s=33, color=INK, zorder=3)
    ax.axvline(0.5, color=SECONDARY, lw=0.8, ls="--")
    ax.text(
        0.5,
        1.035,
        "Chance = 0.5",
        transform=ax.get_xaxis_transform(),
        ha="center",
        fontsize=11,
    )
    for i, v in enumerate(vals):
        ax.text(
            1.07,
            i,
            f"{v:.3f}",
            transform=ax.get_yaxis_transform(),
            ha="left",
            va="center",
            fontsize=11,
        )
    ax.set(
        yticks=y,
        yticklabels=[FEATURE_NAMES[r[""]] for r in rows],
        ylim=(len(rows) - 0.5, -0.5),
        xlim=(0.45, 1.0),
        xticks=[0.5, 0.75, 1],
        xlabel="ROC-AUC (detail scale)",
    )
    ax.tick_params(axis="y", labelsize=11)
    note(
        fig,
        "Descriptive sampled pair pool across partitions; not held-out AUC.\nDifference / year-missing directions retain the source convention.",
    )
    ex.save(
        fig,
        "04_m3_feature_auc",
        "priority",
        ["m3/feature_auc.csv"],
        ["roc_auc"],
        "Sampled mixed-partition pair pool; negated lower-is-better scores",
        dict(features=[r[""] for r in rows], roc_auc=vals.tolist()),
        "Ranked lollipops rooted at chance, including below-chance value",
    )


def model_comparison(ex):
    rows = read_csv("model_benchmark_5members_mean.csv")
    names = ["TF-IDF cosine", "Logistic regression", "Random forest", "LightGBM"]
    fig = canvas(
        "Model quality & training cost",
        "Arithmetic means across five members • not pooled results",
        4.5,
    )
    ax = editorial_axis(fig, (0.34, 0.28, 0.37, 0.44))
    y = np.arange(len(rows))
    times = [float(r["train_time_sec"]) for r in rows]
    for i, (n, t) in enumerate(zip(names, times)):
        ax.barh(
            i,
            t,
            height=0.48,
            color=INK if i == 1 else FILL,
            hatch=None if i == 1 else "///",
            edgecolor=INK,
            linewidth=0.5,
        )
        ax.text(
            t + 6,
            i,
            f"{t:.2f} s",
            va="center",
            fontsize=11,
            fontweight="bold" if i == 1 else "normal",
        )
    ax.set(
        yticks=y,
        yticklabels=names,
        xlim=(0, 235),
        xticks=[0, 100, 200],
        ylim=(3.7, -0.7),
        xlabel="Training time (s)",
    )
    for label in ax.get_yticklabels():
        if label.get_text() == "Logistic regression":
            label.set_fontweight("bold")
    # Shared row positions, exact test MRR annotations beside the bars.
    for i, r in enumerate(rows):
        ax.text(
            1.35,
            i,
            f"{float(r['test_mrr_at_5']):.5f}\n{float(r['test_mrr_at_5_pos']):.5f}",
            transform=ax.get_yaxis_transform(),
            ha="center",
            va="center",
            fontsize=11,
            linespacing=1.4,
            fontweight="bold" if i == 1 else "normal",
        )
    ax.text(
        1.35,
        1.04,
        "Test MRR@5\nall / positive",
        transform=ax.transAxes,
        ha="center",
        fontsize=10.5,
        linespacing=1.3,
    )
    note(
        fig,
        "Logistic regression: fastest trained model at equal mean test MRR.\nTF-IDF is untrained. Mean scores differ from pooled figure 06.",
    )
    ex.save(
        fig,
        "05_m3_models_efficiency",
        "priority",
        ["m3/model_benchmark_5members_mean.csv"],
        ["test_mrr_at_5", "test_mrr_at_5_pos", "train_time_sec"],
        "Five-member unweighted arithmetic means",
        dict(
            models=[r["model"] for r in rows],
            seconds=times,
            test_all=[float(r["test_mrr_at_5"]) for r in rows],
            test_positive=[float(r["test_mrr_at_5_pos"]) for r in rows],
        ),
        "Training bars with exact test-score annotations; LR in solid ink",
    )


def pooled_test(ex, parts):
    r = parts["test"]
    pos = number(r, "positive_entries")
    no = number(r, "no_groundtruth")
    n = number(r, "entries")
    fig = canvas(
        "Final pooled test performance",
        f"{number(r, 'publications')} test papers • pooled predictions",
        3.9,
    )
    for x, key, label, denom in [
        (0.045, "MRR@5_all", "All-entry MRR@5", n),
        (0.53, "MRR@5_pos", "Positive-only MRR@5", pos),
    ]:
        fig.text(
            x,
            0.70,
            f"{float(r[key]):.4f}",
            fontfamily="serif",
            fontsize=34,
            fontweight="bold",
        )
        fig.text(x, 0.62, label, fontsize=12)
        fig.text(x, 0.55, f"n = {denom:,} entries", fontsize=11, color=SECONDARY)
    ax = fig.add_axes((0.05, 0.17, 0.31, 0.33))
    wedges, _ = ax.pie(
        [pos, no],
        startangle=90,
        counterclock=False,
        colors=[INK, FILL],
        wedgeprops=dict(width=0.34, edgecolor=GRAY, linewidth=0.6),
    )
    wedges[1].set_hatch("////")
    ax.text(0, 0, f"{n:,}", ha="center", va="center", fontfamily="serif", fontsize=22)
    ax.set_aspect("equal")
    fig.patches.extend(
        [
            Rectangle(
                (0.375, 0.397), 0.018, 0.033, transform=fig.transFigure, facecolor=INK
            ),
            Rectangle(
                (0.375, 0.297),
                0.018,
                0.033,
                transform=fig.transFigure,
                facecolor=FILL,
                hatch="////",
                edgecolor=GRAY,
                lw=0.5,
            ),
        ]
    )
    fig.text(
        0.42, 0.40, f"{pos:,} with a ground-truth ID", fontsize=12, fontweight="bold"
    )
    fig.text(0.42, 0.30, f"{no:,} without a ground-truth ID", fontsize=12)
    note(
        fig,
        "No-GT entries contribute zero only to all-entry MRR.\nNo-GT does not mean verified negative or correct abstention.",
    )
    ex.save(
        fig,
        "06_m3_final_pooled_test",
        "priority",
        ["m3/metrics_by_partition.csv"],
        [
            "test.MRR@5_all",
            "test.MRR@5_pos",
            "test.entries",
            "test.positive_entries",
            "test.no_groundtruth",
        ],
        "Pooled final test predictions, all-entry versus positive-only denominators",
        dict(
            all_mrr=float(r["MRR@5_all"]),
            positive_mrr=float(r["MRR@5_pos"]),
            entries=n,
            positive=pos,
            no_gt=no,
        ),
        "Prominent MRR headlines plus composition donut, not accuracy donut",
    )


def ablation(ex, groups):
    rows = read_csv("ablation_study.csv")
    labels = [
        "Full (14)",
        "No arXiv ID (13)",
        "No 3 heuristics (11)",
        "Author + year (5)",
    ]
    manual = np.array([float(r["Test MRR@5_pos (Manual)"]) for r in rows])
    auto = np.array([float(r["Test MRR@5_pos (Auto)"]) for r in rows])
    pooled = [float(r["Test MRR@5_pos (All)"]) for r in rows]
    fig = canvas(
        "Ablation by label source",
        "Positive-only test MRR@5 • 10 test papers",
        4.8,
    )
    ax = editorial_axis(fig, (0.37, 0.28, 0.45, 0.46))
    y = np.arange(len(rows))
    ax.hlines(y, manual, auto, color=GRAY, lw=2, zorder=1)
    ax.scatter(manual, y, s=44, color=INK, zorder=4, label="Manual-source")
    ax.scatter(
        auto,
        y,
        s=60,
        marker="s",
        facecolors="none",
        edgecolors=INK,
        linewidths=1.3,
        zorder=5,
        label="Automatic",
    )
    for i, (m, a, p) in enumerate(zip(manual, auto, pooled)):
        ax.annotate(
            f"{m:.4f}",
            (m, i),
            xytext=(0, -14),
            ha="center",
            textcoords="offset points",
            fontsize=10.5,
        )
        ax.annotate(
            f"{a:.4f}",
            (a, i),
            xytext=(0, 8),
            ha="center",
            textcoords="offset points",
            fontsize=10.5,
        )
        ax.text(
            1.19,
            i,
            f"{p:.4f}",
            transform=ax.get_yaxis_transform(),
            ha="center",
            va="center",
            fontsize=11,
            fontweight="bold",
        )
    ax.text(1.19, 1.09, "Pooled", transform=ax.transAxes, ha="center", fontsize=11)
    ax.set(
        yticks=y,
        yticklabels=labels,
        ylim=(3.75, -0.75),
        xlim=(0.935, 1.008),
        xticks=[0.94, 0.97, 1.0],
        xlabel="Positive-only MRR@5 (detail scale)",
    )
    ax.tick_params(axis="y", labelsize=11)
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(-0.6, 1.04),
        ncol=2,
        columnspacing=1,
        handletextpad=0.4,
        borderaxespad=0,
    )
    nman = number(groups["test_manual"], "positive_entries")
    nauto = number(groups["test_automatic"], "positive_entries")
    note(
        fig,
        f"Positive entries: manual-source {nman}; automatic {nauto}; total {nman + nauto}.\nConverged training-only TF-IDF supplement; provisional.\nOther labeling-rule overlap and human curation remain limitations.",
    )
    ex.save(
        fig,
        "07_m3_ablation",
        "priority",
        ["m3/ablation_study.csv", "m3/metrics_manual_vs_auto.csv"],
        list(rows[0]),
        "Converged training-only TF-IDF supplement (provisional); pooled positive-only All differs from all-entry MRR",
        dict(
            configurations=[r["Cấu hình Ablation"] for r in rows],
            manual=manual.tolist(),
            automatic=auto.tolist(),
            pooled=pooled,
        ),
        "Dumbbells with distinct overlaid markers for equal scores; pooled annotation column",
    )


def corpus_funnel(ex, m2):
    s = m2["scope_alignment_with_m1"]
    metrics = m2["m2_metrics"]
    vals = [
        s["assigned_target_papers"],
        s["m1_collected_papers"],
        s["m2_processed_papers"],
        metrics["papers_tex_input_from_m1"],
        metrics["parse_success_papers"],
    ]
    labels = [
        "Assigned target",
        "Collected in M1",
        "Processed in M2",
        "TeX input",
        "Parser success",
    ]
    assert vals[0] - vals[1] == s["m1_missing_from_target"]
    assert vals[1] - vals[2] == s["m1_failed_excluded_from_m2"]
    assert vals[2] - vals[3] == s["m2_input_m1_status_breakdown"]["pdf_only"]
    failures = (
        m2["anomalies_audit"]["tex_papers_parsed_empty"]
        + metrics["parse_timeout_papers"]
        + metrics["parse_syntax_error_papers"]
    )
    assert vals[3] - vals[4] == failures
    fig = canvas(
        "Corpus construction",
        "Publication counts from assignment to parser completion",
        4.75,
    )
    ax = diagram_axis(fig, (0.035, 0.19, 0.93, 0.65))
    maxwidth = 0.49
    cent = 0.29
    loss_labels = [
        f"{vals[0] - vals[1]:,} not collected",
        f"{vals[1] - vals[2]:,} failed downloads",
        f"{vals[2] - vals[3]:,} PDF-only",
        f"{failures:,} parse failures",
    ]
    for i, (label, n) in enumerate(zip(labels, vals)):
        yc = 0.88 - i * 0.185
        w = maxwidth * n / vals[0]
        if i < 4:
            nw = maxwidth * vals[i + 1] / vals[0]
            ax.add_patch(
                Polygon(
                    [
                        (cent - w / 2, yc - 0.065),
                        (cent + w / 2, yc - 0.065),
                        (cent + nw / 2, yc - 0.12),
                        (cent - nw / 2, yc - 0.12),
                    ],
                    facecolor=FILL,
                    edgecolor="none",
                )
            )
        ax.add_patch(
            Polygon(
                [
                    (cent - w / 2, yc - 0.065),
                    (cent + w / 2, yc - 0.065),
                    (cent + w / 2, yc + 0.065),
                    (cent - w / 2, yc + 0.065),
                ],
                facecolor=INK if i == 4 else FILL,
                edgecolor=INK,
                lw=0.5,
            )
        )
        ax.text(
            cent,
            yc,
            f"{n:,}",
            ha="center",
            va="center",
            fontfamily="serif",
            fontsize=17,
            color=PAPER if i == 4 else INK,
            fontweight="bold",
        )
        ax.text(0.57, yc + 0.015, label, fontsize=12, va="center")
        if i < 4:
            ax.text(
                0.57,
                yc - 0.065,
                "− " + loss_labels[i],
                fontsize=10,
                color=SECONDARY,
                va="center",
            )
    note(
        fig,
        "Widths proportional to counts; losses are publication-level.\n20 TeX failures: 7 empty, 9 timeouts, 4 syntax errors.\nParser success is completion, not semantic validation.",
    )
    ex.save(
        fig,
        "14_corpus_construction",
        "additional",
        ["m2/m2_summary.json"],
        [
            "scope_alignment_with_m1",
            "m2_metrics",
            "anomalies_audit.tex_papers_parsed_empty",
        ],
        "Nested publication cohorts; TeX parse failures reconcile to all-M2 statuses",
        dict(
            stages=labels, counts=vals, losses=np.subtract(vals[:-1], vals[1:]).tolist()
        ),
        "True-width funnel; no exaggerated taper",
    )


def m2_architecture(ex, spec):
    fig = canvas(
        "Hierarchy & cross-version reuse",
        "M2 implementation • exact element identity, versioned edges",
        6.6,
    )
    ax = diagram_axis(fig, (0.035, 0.11, 0.93, 0.77))
    box(
        ax,
        (0, 0.86, 1, 0.12),
        "Per-paper LaTeX versions",
        "Document → headings → paragraph / list → leaf nodes",
        title_size=13,
        detail_size=11,
    )
    arrow(ax, (0.24, 0.86), (0.24, 0.80))
    arrow(ax, (0.77, 0.86), (0.77, 0.80))
    box(
        ax,
        (0, 0.62, 0.49, 0.18),
        "Hierarchy parser",
        "Sentence, formula, figure / table\nBibliography excluded from tree",
        title_size=12.5,
        detail_size=10.5,
    )
    box(
        ax,
        (0.54, 0.62, 0.46, 0.18),
        "Bibliography parser",
        "Inline items and .bib files\nGrouped per paper",
        title_size=12.5,
        detail_size=10.5,
    )
    arrow(ax, (0.24, 0.62), (0.24, 0.55))
    arrow(ax, (0.77, 0.62), (0.77, 0.55))
    box(
        ax,
        (0, 0.34, 0.49, 0.21),
        "Element deduplication",
        "Exact (kind, content)\nRemap element_id + parent_id\nRetain version on edges",
        title_size=12,
        detail_size=10.5,
    )
    box(
        ax,
        (0.54, 0.34, 0.46, 0.21),
        "Citation-key merge",
        "Group by citation_key\nMerge fields; union authors\nKeep non-missing content",
        title_size=12,
        detail_size=10.5,
    )
    arrow(ax, (0.24, 0.34), (0.24, 0.28))
    arrow(ax, (0.77, 0.34), (0.77, 0.28))
    box(
        ax,
        (0, 0.025, 0.49, 0.255),
        "elements.parquet\nhierarchy.parquet",
        title_size=12,
    )
    # Replace node text with legible schema attributes in a separate diagram below.
    for t in ax.texts[-1:]:
        t.set_position((0.245, 0.205))
        t.set_fontsize(11.5)
    ax.text(
        0.245,
        0.105,
        "Elements: ID, paper, kind, content\nEdges: paper, version, ID, parent",
        ha="center",
        va="center",
        fontsize=10,
        linespacing=1.4,
    )
    box(ax, (0.54, 0.025, 0.46, 0.255), "bibtex.parquet", title_size=12)
    ax.texts[-1].set_position((0.77, 0.215))
    ax.text(
        0.77,
        0.105,
        "paper, citation_key, entry_type\ntitle, authors, year\ndoi, journal, url",
        ha="center",
        va="center",
        fontsize=10,
        linespacing=1.4,
    )
    note(
        fig,
        "Schema aliases: paper = arxiv_id; ID = element_id; parent = parent_id.\nSelf-loop edges are skipped after remapping. Diagram is structural.",
    )
    assert spec["m2"]["ELEMENT_COLUMNS"] == [
        "element_id",
        "arxiv_id",
        "kind",
        "content",
    ]
    assert spec["m2"]["HIERARCHY_COLUMNS"] == [
        "arxiv_id",
        "version",
        "element_id",
        "parent_id",
    ]
    ex.save(
        fig,
        "15_m2_hierarchy_dedup",
        "additional",
        ["architecture.json"],
        ["m2.ELEMENT_COLUMNS", "m2.HIERARCHY_COLUMNS", "m2.BIBTEX_COLUMNS", "sources"],
        "Schematic of actual M2 parsing and deduplicate_paper contracts",
        spec["m2"],
        "Parallel parser branches, deduplication semantics, output schemas",
    )


def m3_architecture(ex, spec):
    fig = canvas(
        "Reference matching architecture",
        "Recorded production revision • per-publication candidates",
        7.1,
    )
    ax = diagram_axis(fig, (0.035, 0.12, 0.93, 0.77))
    box(
        ax,
        (0, 0.87, 0.49, 0.12),
        "Bibliography + references",
        "bibtex.parquet / references.parquet",
        title_size=12,
        detail_size=10,
    )
    box(
        ax,
        (0.54, 0.87, 0.46, 0.12),
        "M2 citation context",
        "elements + hierarchy (optional)",
        title_size=12,
        detail_size=10,
    )
    arrow(ax, (0.245, 0.87), (0.245, 0.82))
    box(
        ax,
        (0, 0.64, 0.49, 0.18),
        "Labels & paper split",
        "Load manual CSV / seed if absent\nHeuristic automatic labels\nTrain / validation / test by paper",
        title_size=12,
        detail_size=10,
    )
    arrow(ax, (0.245, 0.64), (0.5, 0.57), via=[(0.245, 0.61), (0.5, 0.61)])
    arrow(ax, (0.77, 0.87), (0.77, 0.57), via=[(0.77, 0.61)])
    box(
        ax,
        (0, 0.40, 1, 0.17),
        "Within-paper m × n pairs • 16 features",
        "14 ID / title / author / year + 2 citation-context features\nTF-IDF char/word cosine computed within each publication",
        title_size=12.5,
        detail_size=10.5,
    )
    arrow(ax, (0.5, 0.40), (0.5, 0.35))
    box(
        ax,
        (0, 0.19, 1, 0.16),
        "TF-IDF baseline + supervised model comparison",
        "Logistic regression • Random forest • LightGBM*\nSelect supervised model by validation MRR@5, then positive MRR",
        title_size=12,
        detail_size=10,
    )
    arrow(ax, (0.5, 0.19), (0.5, 0.14))
    box(
        ax,
        (0, 0.005, 1, 0.135),
        "Score pairs → rank top 5 → predictions.parquet",
        "arxiv_id, partition, citation_key, groundtruth_arxiv_id, cand_1…5",
        title_size=12,
        detail_size=10,
    )
    note(
        fig,
        "Recall@20 is a diagnostic; pairs are not pruned to the top 20.\n*HistGradientBoosting fallback if LightGBM is unavailable.\nNo-GT stays nullable; diagram does not assert independent verification.",
    )
    assert len(spec["m3"]["FEATURE_COLUMNS"]) == 16
    assert spec["m3"]["PREDICTION_COLUMNS"][-5:] == [f"cand_{i}" for i in range(1, 6)]
    ex.save(
        fig,
        "16_m3_matching_architecture",
        "additional",
        ["architecture.json"],
        ["m3.FEATURE_COLUMNS", "m3.PREDICTION_COLUMNS", "sources"],
        "Code-grounded structural diagram; not an assertion about each member’s runtime model",
        spec["m3"],
        "Input branches, paper split, all pairs, feature groups, model selection, top-five export",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dpi", type=int, choices=range(300, 601), default=450, metavar="300..600"
    )
    parser.add_argument("--output", type=Path, default=ROOT / "figures")
    args = parser.parse_args()
    plt.style.use(ROOT / "newspaper.mplstyle")
    m2, m3 = load_json("m2"), load_json("m3")
    parts, groups = validate(m2, m3)
    spec = json.loads((ROOT / "inputs/architecture.json").read_text())
    ex = Exporter(args.output, args.dpi)
    dedup(ex, m2)
    completeness(ex, m2)
    groundtruth(ex, m3, parts, groups)
    feature_auc(ex)
    model_comparison(ex)
    pooled_test(ex, parts)
    ablation(ex, groups)
    corpus_funnel(ex, m2)
    m2_architecture(ex, spec)
    m3_architecture(ex, spec)
    contact_sheet(ex.root, ex.records, "contact_sheet.png")
    compact = [r for r in ex.records if r["directory"] != "alternatives"]
    contact_sheet(ex.root, compact, "contact_sheet_compact.png")
    old = ex.root / "supplementary/manifest.json"
    if old.exists():
        extra = json.loads(old.read_text())["figures"]
        for r in extra:
            r["directory"] = "supplementary/" + r["directory"]
        contact_sheet(ex.root, ex.records + extra, "contact_sheet_all.png")
    inputs = {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted((ROOT / "inputs").rglob("*"))
        if p.is_file()
    }
    manifest = dict(
        palette=PALETTE,
        figures=ex.records,
        inputs_sha256=inputs,
        dpi=args.dpi,
        supplementary="supplementary/manifest.json",
        validation="passed",
        architecture_sources=spec["sources"],
    )
    (ex.root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (ex.root / "validation.json").write_text(
        json.dumps(
            dict(source_identities="passed", export_checks="passed", figures=ex.checks),
            indent=2,
        )
        + "\n"
    )
    print(
        f"Validated and exported {len(ex.records)} compact SVG / transparent PNG pairs at {args.dpi} DPI.\n{ex.root / 'contact_sheet.png'}"
    )


if __name__ == "__main__":
    main()
