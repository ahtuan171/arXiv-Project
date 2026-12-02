#!/usr/bin/env python3
"""Independently check frozen data, original assets, and revised export metadata."""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image
from generate_supplementary import validate, load_json, read_csv

ROOT = Path(__file__).resolve().parent


def verify(output=ROOT / "figures"):
    output = Path(output)
    preservation = json.loads((ROOT / "review/preservation.json").read_text())
    for path, digest in preservation['inputs_sha256'].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
    for group in ['historical_inputs_sha256', 'historical_supplementary_sha256']:
        for path, digest in preservation[group].items():
            blob = subprocess.check_output(['git', 'show', preservation['baseline_commit'] + ':poster/' + path.replace('figures/supplementary/', 'figures/')], cwd=ROOT)
            assert hashlib.sha256(blob).hexdigest() == digest, path
    provenance = json.loads((ROOT / 'review/provenance.json').read_text())
    for r in provenance['snapshots']:
        source = subprocess.check_output(['git', 'show', r['commit'] + ':' + r['source']], cwd=ROOT)
        assert hashlib.sha256(source).hexdigest() == r['sha256']
        assert (ROOT / r['snapshot']).read_bytes() == source
    for r in json.loads((ROOT / 'inputs/architecture.json').read_text())['sources']:
        blob = subprocess.check_output(['git', 'show', r['commit'] + ':' + r['path']], cwd=ROOT)
        assert hashlib.sha256(blob).hexdigest() == r['sha256']
    m2, m3 = load_json("m2"), load_json("m3")
    validate(m2, m3)
    manifest = json.loads((output / "manifest.json").read_text())
    checks = json.loads((output / "validation.json").read_text())["figures"]
    assert len(manifest["figures"]) == len(checks) == 11
    assert all(
        c["text_overlaps"] == c["out_of_bounds"] == 0 and c["minimum_font_pt"] >= 10
        for c in checks
    )
    palette = {c.lower() for c in manifest["palette"].values()}
    records = {r["name"]: r for r in manifest["figures"]}
    supplement = output / 'supplementary'
    if not supplement.exists():
        supplement = ROOT / 'figures/supplementary'
    supplemental_manifest = json.loads((supplement / 'manifest.json').read_text())
    assert len(supplemental_manifest['figures']) == 13
    for m in [manifest, supplemental_manifest]:
        for path, digest in m['inputs_sha256'].items():
            assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
    all_exports = [(output, r) for r in records.values()] + [(supplement, r) for r in supplemental_manifest['figures']]
    for export_root, r in all_exports:
        with Image.open(export_root / r["directory"] / (r["name"] + ".png")) as im:
            assert im.mode == "RGBA"
            assert all(
                im.getpixel(p)[3] == 0
                for p in [
                    (0, 0),
                    (im.width - 1, 0),
                    (0, im.height - 1),
                    (im.width - 1, im.height - 1),
                ]
            )
            assert abs(im.info["dpi"][0] - r["dpi"]) < 0.05
            assert all(
                abs(p - round(n * r["dpi"])) <= 1 for p, n in zip(im.size, r["inches"])
            )
        xml = (export_root / r["directory"] / (r["name"] + ".svg")).read_text()
        tree = ET.fromstring(xml)
        assert {c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}\b", xml)} <= palette
        assert len(tree.findall(".//{http://www.w3.org/2000/svg}text")) == 0
    # Check complete data payloads that drove bars, lollipops, composition and dumbbells.
    dedup = read_csv("m2_dedup_by_versions.csv", "m2")
    v = records["01_m2_dedup"]["values"]
    assert v == records["01b_m2_dedup_line"]["values"]
    assert v["element_percent"] == [float(r["el_reduction_pct"]) for r in dedup]
    assert v["bibliography_percent"] == [float(r["bib_reduction_pct"]) for r in dedup]
    assert records["02_m2_completeness"]["values"]["populated_percent"] == [
        f["populated_pct"]
        for f in m2["bibtex_parquet_audit"]["field_completeness"].values()
    ]
    auc = records["04_m3_feature_auc"]["values"]
    expected = sorted(
        read_csv("feature_auc.csv"), key=lambda r: float(r["roc_auc"]), reverse=True
    )
    assert auc["features"] == [r[""] for r in expected] and auc["roc_auc"] == [
        float(r["roc_auc"]) for r in expected
    ]
    bench = read_csv("model_benchmark_5members_mean.csv")
    v = records["05_m3_models_efficiency"]["values"]
    for field, col in [
        ("seconds", "train_time_sec"),
        ("test_all", "test_mrr_at_5"),
        ("test_positive", "test_mrr_at_5_pos"),
    ]:
        assert v[field] == [float(r[col]) for r in bench]
    v = records["06_m3_final_pooled_test"]["values"]
    r = m3["metrics_by_partition"]["test"]
    assert v == dict(
        all_mrr=r["MRR@5_all"],
        positive_mrr=r["MRR@5_pos"],
        entries=int(r["entries"]),
        positive=int(r["positive_entries"]),
        no_gt=int(r["no_groundtruth"]),
    )
    v = records["03_m3_labeling_split"]["values"]
    assert v["with_gt"] + v["without_gt"] == int(
        m3["metrics_by_partition"]["ALL"]["entries"]
    )
    for p, split in v["split"].items():
        assert split["papers"] == int(m3["metrics_by_partition"][p]["publications"])
        assert split["manual"] + split["automatic"] == split["papers"]
    v = records["07_m3_ablation"]["values"]
    ab = read_csv("ablation_study.csv")
    for field, col in [
        ("manual", "Test MRR@5_pos (Manual)"),
        ("automatic", "Test MRR@5_pos (Auto)"),
        ("pooled", "Test MRR@5_pos (All)"),
    ]:
        assert v[field] == [float(r[col]) for r in ab]
    assert records["14_corpus_construction"]["values"]["counts"] == [
        25000,
        24999,
        24721,
        22658,
        22638,
    ]
    assert records["15_m2_hierarchy_dedup"]["values"]["HIERARCHY_COLUMNS"] == [
        "arxiv_id",
        "version",
        "element_id",
        "parent_id",
    ]
    assert (
        len(records["16_m3_matching_architecture"]["values"]["FEATURE_COLUMNS"]) == 16
    )
    print(
        "PASS: canonical snapshots and historical Git assets verified; 24 exports pass format checks; 11 compact figures match source values and pass layout checks (minimum 10 pt)."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "figures")
    verify(parser.parse_args().output)
