#!/usr/bin/env python3
"""Render frozen M2/M3 summaries only. No pipeline, fitting, or notebook execution."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
INK, SECONDARY, GRAY, FILL, PAPER = '#171717', '#555555', '#999999', '#D8D4CA', '#F5F3EC'
FEATURE_NAMES = {
    'arxiv_id_exact_match': 'arXiv ID exact match', 'title_seq_ratio': 'Title sequence ratio',
    'title_char_ngram_cosine': 'Title character cosine', 'title_exact_norm': 'Normalized title exact',
    'title_len_ratio': 'Title length ratio', 'author_surname_jaccard': 'Author surname Jaccard',
    'title_jaccard': 'Title Jaccard', 'first_author_match': 'First author match',
    'year_abs_diff': 'Year absolute difference', 'year_exact_match': 'Year exact match',
    'title_in_ref_title': 'Title containment', 'citation_count_in_paper': 'Citation count in paper',
    'cited_in_intro_or_related': 'Cited in intro / related', 'year_missing': 'Year missing',
    'title_word_tfidf_cosine': 'Title word TF-IDF cosine', 'author_count_diff': 'Author count difference',
}


def read_csv(name, stage='m3'):
    with (ROOT / 'inputs' / stage / name).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def load_json(stage):
    return json.loads((ROOT / 'inputs' / stage / f'{stage}_summary.json').read_text())


def keyed(rows, key=''):
    return {r[key]: r for r in rows}


def source_totals(groups):
    """Pooled source counts derived from all three partition statistics."""
    return {f'total_{key}_{metric}': sum(int(float(groups[p+'_'+source][field])) for p in ('train','valid','test'))
            for source,key in [('manual','manual'),('automatic','auto')]
            for metric,field in [('papers','publications'),('entries','entries'),('positives','positive_entries')]}


def validate(m2, m3):
    """Check cross-export agreement and metric identities before rendering."""
    parts = keyed(read_csv('metrics_by_partition.csv'))
    groups = keyed(read_csv('metrics_manual_vs_auto.csv'))
    for p, row in parts.items():
        for k, v in m3['metrics_by_partition'][p].items():
            assert math.isclose(float(row[k]), v, abs_tol=1e-12), (p, k)
        n, pos, no = (float(row[k]) for k in ('entries', 'positive_entries', 'no_groundtruth'))
        assert n == pos + no
        assert math.isclose(float(row['MRR@5_all']) * n, float(row['MRR@5_pos']) * pos, abs_tol=1e-8)
    for k in ('entries', 'publications', 'positive_entries', 'no_groundtruth'):
        assert sum(float(parts[p][k]) for p in ('train', 'valid', 'test')) == float(parts['ALL'][k])
        for p in ('train', 'valid', 'test'):
            assert sum(float(groups[p + '_' + s][k]) for s in ('manual', 'automatic')) == float(parts[p][k])
    for p, row in groups.items():
        for k, v in m3['metrics_manual_vs_auto'][p].items():
            assert math.isclose(float(row[k]), v, abs_tol=1e-12)
    for row in read_csv('model_benchmark_5members_mean.csv'):
        for k, v in m3['model_benchmark_mean_5members'][row['model']].items():
            assert math.isclose(float(row[k]), v, abs_tol=1e-12)
    for name, json_key in [('ablation_study.csv', 'ablation_study'), ('error_factors.csv', 'error_factors'),
                           ('feature_importance_5members.csv', 'feature_importance_5members')]:
        rows = read_csv(name)
        expected_rows = m3["error_analysis"]["rows"] if json_key == "error_factors" else m3[json_key]
        assert len(rows) == len(expected_rows)
        for row, expected in zip(rows, expected_rows):
            for k, v in expected.items():
                if isinstance(v, bool): assert row[k].lower() == str(v).lower()
                elif isinstance(v, (int, float)): assert math.isclose(float(row[k]), v, abs_tol=1e-12)
                else: assert row[k] == v
    for r in read_csv('m2_dedup_by_versions.csv', 'm2'):
        for prefix, col in [('elements', 'el_reduction_pct'), ('bib', 'bib_reduction_pct')]:
            suffix = 'elements_sum' if prefix == 'elements' else 'bib_sum'
            rate = 100 * (1 - float(r['dedup_' + suffix]) / float(r['raw_' + suffix]))
            assert abs(rate - float(r[col])) <= .0051
    m2_rows = read_csv('m2_dedup_by_versions.csv', 'm2')
    for col, metric in [('raw_elements_sum', 'total_raw_elements'), ('dedup_elements_sum', 'total_dedup_elements'), ('raw_bib_sum', 'total_raw_bib_entries'), ('dedup_bib_sum', 'total_dedup_bib_entries')]:
        assert sum(int(r[col]) for r in m2_rows) == m2['m2_metrics'][metric]
    assert sum(int(r['papers']) for r in m2_rows) == m2['m2_metrics']['parse_success_papers']
    assert m3['schema_version'] == 3
    q = source_totals(groups)
    members = m3['labelling_quota_summary']['per_member']
    assert len(members) == 5
    for key in ('manual', 'auto'):
        for metric, field in [('papers', 'papers'), ('entries', 'total_entries'), ('positives', 'positives')]:
            assert q[f'total_{key}_{metric}'] == sum(m[f'{key}_{field}'] for m in members.values())
    timing = m3['system_benchmark_summary']
    assert math.isclose(timing['total_wall_time_sec'], sum(timing[k] for k in
        ('candidate_gen_time_sec', 'feature_eng_time_sec', 'train_time_sec', 'inference_time_sec', 'unattributed_wall_time_sec')), abs_tol=1e-8)
    test_manual = float(groups['test_manual']['positive_entries'])
    test_auto = float(groups['test_automatic']['positive_entries'])
    for r in read_csv('ablation_study.csv'):
        expected = (test_manual * float(r['Test MRR@5_pos (Manual)']) + test_auto * float(r['Test MRR@5_pos (Auto)'])) / (test_manual + test_auto)
        assert math.isclose(float(r['Test MRR@5_pos (All)']), expected, abs_tol=1e-12)
    auc_rows = read_csv('feature_auc.csv')
    assert len(auc_rows) == 14 and all(0 <= float(r['roc_auc']) <= 1 for r in auc_rows)
    audit = m2['bibtex_parquet_audit']
    for field, v in audit['field_completeness'].items():
        assert abs(100 * (1 - v['missing_count'] / audit['total_entries']) - v['populated_pct']) <= .0051
    # Rank 2 counts are reconstructed only when aggregate Hit@3 and reciprocal sums imply them.
    for p in ('train', 'valid', 'test'):
        row = parts[p]; n = float(row['positive_entries'])
        non1 = n * (1 - float(row['Hit@1_pos']))
        assert abs(non1 - round(non1)) < 1e-8
        assert float(row['Hit@3_pos']) == float(row['Hit@5_pos']) == 1
        assert math.isclose(n * (1 - float(row['MRR@5_pos'])), non1 / 2, abs_tol=1e-8)
    errors = read_csv('error_factors.csv')
    for a, b in zip(errors[::2], errors[1::2]):
        assert int(a['n']) + int(b['n']) == int(float(parts['ALL']['positive_entries']))
        assert int(a['non_rank1_count']) + int(b['non_rank1_count']) == 14
    return parts, groups


def canvas(title, subtitle, height=3.65):
    fig = plt.figure(figsize=(5.3, height))
    fig.text(.035, .965, title, fontfamily='serif', fontsize=14, va='top')
    fig.text(.035, .875, subtitle, fontsize=8.5, color=SECONDARY, va='top', linespacing=1.45)
    return fig


def axis(fig, rect=(.34, .21, .57, .55)):
    ax = fig.add_axes(rect)
    ax.grid(axis='x')
    return ax


def foot(fig, text):
    fig.text(.035, .025, text, fontsize=7.5, color=SECONDARY, va='bottom', linespacing=1.4)


def dots(ax, labels, values, fmt='{:.4f}', limits=(0, 1), xlabel=''):
    y = np.arange(len(labels))
    ax.scatter(values, y, s=23, color=INK, zorder=3)
    ax.set(yticks=y, yticklabels=labels, xlim=limits, ylim=(len(labels)-.5, -.5), xlabel=xlabel)
    for i, v in enumerate(values):
        ax.annotate(fmt.format(v), (v, i), xytext=(6, 0), textcoords='offset points', va='center', fontsize=8)


def table(fig, headers, rows, widths, rect=(.035, .22, .93, .53), size=9):
    ax = fig.add_axes(rect); ax.axis('off')
    t = ax.table(cellText=rows, colLabels=headers, colWidths=widths, loc='center', cellLoc='right')
    t.auto_set_font_size(False); t.set_fontsize(size)
    t.scale(1, 2.15)
    for (r, c), cell in t.get_celld().items():
        cell.set_edgecolor(FILL); cell.set_linewidth(.45)
        cell.visible_edges = 'B'
        cell.set_facecolor('none')
        cell.get_text().set_color(INK)
        if c == 0: cell.get_text().set_ha('left')
        if r == 0: cell.get_text().set_fontweight('bold')
    return ax


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dpi', type=int, choices=range(300, 601), default=450, metavar='300..600')
    parser.add_argument('--output', type=Path, default=ROOT / 'figures' / 'supplementary')
    args = parser.parse_args()
    plt.style.use(ROOT / 'supplementary.mplstyle')
    m2, m3 = load_json('m2'), load_json('m3')
    parts, groups = validate(m2, m3)
    out = args.output.resolve(); records = []

    def save(fig, name, source, fields, evaluation, optional=False, derivation=None):
        dest = out / ('optional' if optional else 'priority'); dest.mkdir(parents=True, exist_ok=True)
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        # Catch titles, labels, or notes escaping the fixed physical canvas.
        for txt in fig.findobj(matplotlib.text.Text):
            if txt.get_visible() and txt.get_text():
                box = txt.get_window_extent(renderer)
                assert box.x0 >= -2 and box.y0 >= -2 and box.x1 <= fig.bbox.width+2 and box.y1 <= fig.bbox.height+2, (name, txt.get_text(), box)
        for ext in ('svg', 'png'):
            fig.savefig(dest / f'{name}.{ext}', dpi=args.dpi, transparent=True,
                        metadata={'Creator': 'arXiv-Project poster/generate.py'} if ext == 'svg' else None)
        records.append(dict(name=name, directory=dest.name, sources=source, fields=fields,
                            evaluation=evaluation, derivation=derivation, inches=list(fig.get_size_inches()), dpi=args.dpi))
        plt.close(fig)

    # Cross-version: weighted ratios of sums, never mean per-paper ratios.
    rows = read_csv('m2_dedup_by_versions.csv', 'm2')
    fig = canvas('Cross-version deduplication', 'Reduction relative to raw records • grouped by TeX versions')
    ax = axis(fig, (.30, .23, .58, .50)); y = np.arange(4)
    for off, col, color, marker in [(-.14, 'el_reduction_pct', INK, 'o'), (.14, 'bib_reduction_pct', GRAY, 's')]:
        vals = [float(r[col]) for r in rows]
        ax.scatter(vals, y+off, color=color, marker=marker, s=24, zorder=3)
        for i,v in enumerate(vals): ax.text(v+1.7, i+off, f'{v:.2f}%', va='center', fontsize=8)
    ax.set(yticks=y, yticklabels=[r['ver_group']+'\n'+f"n = {int(r['papers']):,}" for r in rows], xlim=(0, 90), ylim=(3.6,-.6), xlabel='Records removed (%)')
    ax.text(0, 1.09, '● Elements     ■ Bibliography (gray)', transform=ax.transAxes, fontsize=8)
    foot(fig, 'Overall: elements −35.20%; bibliography −41.42%.\nRatio of summed counts; 1 version measures within-version removal.')
    save(fig,'01_m2_dedup',['m2/m2_dedup_by_versions.csv','m2/m2_summary.json'],['el_reduction_pct','bib_reduction_pct','papers','m2_metrics'], 'Successful deduplication; grouped by total_tex_versions')

    audit=m2['bibtex_parquet_audit']; fields=audit['field_completeness']
    fig=canvas('Bibliographic field completeness', f"Audited Parquet • {audit['total_entries']:,} entries / {audit['unique_papers']:,} papers")
    ax=axis(fig, (.22,.22,.64,.53)); y=np.arange(len(fields)); vals=[v['populated_pct'] for v in fields.values()]
    ax.barh(y,[100]*len(y),color=FILL,height=.55,hatch='///',edgecolor=GRAY,linewidth=0)
    ax.barh(y,vals,color=SECONDARY,height=.55)
    ax.set(yticks=y,yticklabels=[{'doi': 'DOI', 'url': 'URL'}.get(k, k.title()) for k in fields],xlim=(0,115),ylim=(5.6,-.6),xlabel='Populated entries (%)',xticks=[0,25,50,75,100])
    for i,v in enumerate(vals): ax.text(v+1.8,i,f'{v:.2f}%',va='center',fontsize=8)
    foot(fig,'Solid = populated; hatched = missing. Presence does not imply correctness.\nDenominator is the audited export, not the pre-export deduplication count.')
    save(fig,'02_m2_completeness',['m2/m2_summary.json'],['bibtex_parquet_audit.field_completeness','bibtex_parquet_audit.total_entries'],'All five audited M2 bibliography exports')

    q=source_totals(groups)
    fig=canvas('Labeling coverage & dataset split','Pooled M3 corpus • 3,095 papers / 164,930 entries',4.0)
    ax=fig.add_axes((.035,.52,.93,.22)); ax.axis('off')
    for i,(label,n,papers_n) in enumerate([('Manual-source',q['total_manual_entries'],q['total_manual_papers']),('Automatic',q['total_auto_entries'],q['total_auto_papers'])]):
        ax.text(.51*i, .8, f'{n:,}',fontfamily='serif',fontsize=21)
        ax.text(.51*i,.33,f'{label} entries / {papers_n:,} papers',fontsize=8.5)
    table(fig,['Split','Papers','Entries','Positive','No GT'],[[p.title(),f"{float(parts[p]['publications']):,.0f}",f"{float(parts[p]['entries']):,.0f}",f"{float(parts[p]['positive_entries']):,.0f}",f"{float(parts[p]['no_groundtruth']):,.0f}"] for p in ('train','valid','test')],[.17,.15,.23,.22,.23],rect=(.035,.19,.93,.31),size=8.5)
    foot(fig,'Paper-level partitions; entry counts shown without a proportional split graphic.\nNo GT = no ground-truth ID; it does not establish a verified negative match.\nHuman curation is not independently established.')
    save(fig,'03_m3_labeling_split',['m3/m3_summary.json','m3/metrics_by_partition.csv'],['labelling_quota_summary','publications','entries','positive_entries','no_groundtruth'],'Pooled dataset; manual-source / automatic label provenance')

    rows=sorted(read_csv('feature_auc.csv'),key=lambda r:float(r['roc_auc']),reverse=True)
    fig=canvas('Pairwise feature discrimination','ROC-AUC • sampled pair pool, across partitions',5.7)
    ax=axis(fig,(.43,.18,.45,.60))
    dots(ax,[FEATURE_NAMES[r['']] for r in rows],[float(r['roc_auc']) for r in rows],fmt='{:.3f}',limits=(.45,1.07),xlabel='Pairwise ROC-AUC (detail scale)')
    ax.set_xticks([.5,.75,1]); ax.axvline(.5,color=GRAY,ls='--',lw=.7)
    foot(fig,'Dashed line = chance (0.5); this is not held-out model ROC-AUC.\nYear / author differences and year missing use negated scores.\nPool: manual + validation/test + up to 150 auto-training papers (seed 42).')
    save(fig,'04_m3_feature_auc',['m3/feature_auc.csv'],['roc_auc'],'Pairwise AUC on original sampled mixed-partition pool; direction preserved')

    rows=read_csv('model_benchmark_5members_mean.csv'); names=['TF-IDF cosine','Logistic regression','Random forest','LightGBM']
    fig=canvas('Model quality & training efficiency','Arithmetic means across five members • not pooled metrics',4.65)
    table(fig,['Model','Test all','Test positive'],[[n,f"{float(r['test_mrr_at_5']):.5f}",f"{float(r['test_mrr_at_5_pos']):.5f}"] for n,r in zip(names,rows)],[.48,.25,.27],rect=(.035,.47,.93,.29),size=9)
    ax=axis(fig,(.35,.18,.53,.23)); vals=[float(r['train_time_sec']) for r in rows]
    dots(ax,names,vals,fmt='{:.2f} s',limits=(0,225),xlabel='Mean training time (seconds)')
    foot(fig,'MRR@5: all entries vs positive-only. TF-IDF requires no model training.\nSame learned-model test scores; member-level variability is unavailable.')
    save(fig,'05_m3_models_efficiency',['m3/model_benchmark_5members_mean.csv'],['test_mrr_at_5','test_mrr_at_5_pos','train_time_sec'],'Unweighted arithmetic mean across five independent member runs')

    test = parts['test']
    fig=canvas('Final pooled test performance',f"{float(test['publications']):.0f} papers • {float(test['entries']):,.0f} entries • {float(test['positive_entries']):,.0f} with ground-truth IDs",3.65)
    table(fig,['Evaluation denominator','n','MRR@5'],[['All test entries',f"{float(test['entries']):,.0f}",f"{float(parts['test']['MRR@5_all']):.4f}"],['Positive-only test entries',f"{float(test['positive_entries']):,.0f}",f"{float(parts['test']['MRR@5_pos']):.4f}"]],[.61,.13,.26],rect=(.035,.35,.93,.35),size=10)
    foot(fig,'Pooled reciprocal-rank sums divided by the indicated entry count.\nAll-entry MRR includes 236 no-GT entries with zero reciprocal rank.\nPositive-only Hit@1 = Hit@5 = 1.0000; test set contains only 10 papers.\nFive-member mean test MRR@5 = 0.50156 is a different aggregation.')
    save(fig,'06_m3_final_pooled_test',['m3/metrics_by_partition.csv'],['test.MRR@5_all','test.MRR@5_pos','test.entries','test.positive_entries'],'Pooled final predictions; no GT contributes zero only in all-entry metric')

    rows=read_csv('ablation_study.csv'); labels=['Full (14)','Without arXiv ID (13)','Without 3 heuristics (11)','Author + year only (5)']
    fig=canvas('Ablation of matching features','Positive-only test MRR@5 • pooled test papers',4.05)
    table(fig,['Features retained','All','Manual-\nsource','Automatic'],[[lab]+[f'{float(r[k]):.4f}' for k in ['Test MRR@5_pos (All)','Test MRR@5_pos (Manual)','Test MRR@5_pos (Auto)']] for lab,r in zip(labels,rows)],[.49,.17,.17,.17],rect=(.035,.29,.93,.43),size=8.3)
    foot(fig,'All = both label sources among positives; not the all-entry MRR metric.\nTest: 10 papers (5 manual-source + 5 automatic); positives: 236 (116 + 120).\nRemoved heuristics: arXiv ID exact, title exact, title sequence ratio.\nConverged training-only TF-IDF supplement; provisional curation evidence.')
    save(fig,'07_m3_ablation',['m3/ablation_study.csv'],list(rows[0]),'Converged training-only TF-IDF supplement; provisional; positive-only')

    fig=canvas('Pooled MRR across partitions','All-entry and positive-only denominators shown separately',3.6)
    table(fig,['Partition','All entries','Positive-only'],[[p.title(),f"{float(parts[p]['MRR@5_all']):.6f}",f"{float(parts[p]['MRR@5_pos']):.6f}"] for p in ('train','valid','test','ALL')],[.34,.33,.33],rect=(.035,.28,.93,.44))
    foot(fig,'All-entry scores include no-GT entries as zero; these are not verified negatives.\nTraining results describe fitted data and do not measure generalization.')
    save(fig,'08_m3_partition_mrr',['m3/metrics_by_partition.csv'],['MRR@5_all','MRR@5_pos'],'Pooled entries within each partition; ALL pools all three',optional=True)

    fig=canvas('Manual-source versus automatic labels','Pooled within each label source and partition • MRR@5',4.0)
    table(fig,['Partition / source','All entries','Positive-only'],[[p.replace('_automatic',' / automatic').replace('_manual',' / manual-source').title(),f"{float(r['MRR@5_all']):.6f}",f"{float(r['MRR@5_pos']):.6f}"] for p,r in groups.items()],[.44,.28,.28],rect=(.035,.23,.93,.51),size=8.5)
    foot(fig,'Human curation is not independently established.\nNo-GT entries remain separate from entries with a ground-truth ID.')
    save(fig,'09_m3_label_source_mrr',['m3/metrics_manual_vs_auto.csv'],['MRR@5_all','MRR@5_pos'],'Pooled per partition and provenance',optional=True)

    fig=canvas('Rank outcomes in the pooled corpus','Counts reconstructed from exported metric identities',3.95)
    def rank_counts(p):
        r=parts[p]; pos=round(float(r['positive_entries'])); non1=round(pos*(1-float(r['Hit@1_pos'])))
        return np.array([pos-non1,non1,0,round(float(r['no_groundtruth']))])
    train=rank_counts('train'); vt=rank_counts('valid')+rank_counts('test')
    table(fig,['Outcome','Train','Valid + test'],[[lab,f'{a:,}',f'{b:,}'] for lab,a,b in zip(['Rank 1','Rank 2–5','Miss (with GT)','No ground-truth ID'],train,vt)],[.50,.25,.25],rect=(.035,.32,.93,.40))
    foot(fig,'14 non-rank-1 positives, all in training; zero validation/test misses.\nHit@3 = Hit@5 = 1 and reciprocal-rank loss imply all 14 are rank 2.\nCounts agree with all six error-factor strata; no-GT is not a verified negative.')
    save(fig,'10_m3_rank_outcomes',['m3/metrics_by_partition.csv','m3/error_factors.csv'],['positive_entries','no_groundtruth','Hit@1_pos','Hit@3_pos','Hit@5_pos','MRR@5_pos'],'Pooled rank outcomes',optional=True,derivation='non1 = round(n_positive * (1 - Hit@1_pos)); reciprocal-rank deficit = non1/2 and Hit@3=1 imply rank 2; other positives rank 1')

    rows=read_csv('feature_importance_5members.csv')
    fig=canvas('Permutation feature importance','Mean ± SD across five members • all 16 exported features',6.4)
    ax=axis(fig,(.43,.17,.50,.61)); y=np.arange(len(rows))
    vals=np.array([float(r['importance_mean']) for r in rows]); std=np.array([float(r['importance_std_across_members']) for r in rows])
    ax.errorbar(vals,y,xerr=std,fmt='o',color=INK,ecolor=GRAY,capsize=2,markersize=3,lw=.7)
    ax.set_xscale('symlog',linthresh=1e-6); ax.axvline(0,color=GRAY,lw=.6)
    ax.set(yticks=y,yticklabels=[FEATURE_NAMES[r['feature']] for r in rows],ylim=(len(rows)-.5,-.5),xlabel='Permutation importance (symmetric log scale)')
    ax.set_xticks([-1e-2,0,1e-4,1e-2]); ax.set_xticklabels(['−0.01','0','0.0001','0.01'])
    foot(fig,'SD is between-member variation, not a confidence interval.\nLinear within ±10⁻⁶; signed near-zero values and negative SD bounds retained.\nID exact: 0.038795 ± 0.061082; title sequence: 0.001165 ± 0.001691.\n16 exported model features differ from the 14-feature pairwise experiment.')
    save(fig,'11_m3_feature_importance',['m3/feature_importance_5members.csv'],['importance_mean','importance_std_across_members','members_present'],'Five-member permutation importance, mean ± SD; not normalized shares',optional=True)

    rows=read_csv('error_factors.csv'); names=['LaTeX noise in title','At most 2 authors','Abbreviated authors','arXiv ID in URL / DOI','Title under 4 words','Year missing']
    fig=canvas('Non-rank-1 outcomes by data factor','All partitions • positive-only entries • observational strata',5.3)
    ax=axis(fig,(.36,.23,.47,.51)); y=np.arange(6)
    for off,idx,marker,color in [(-.16,0,'o',INK),(.16,1,'s',GRAY)]:
        sub=rows[idx::2]; vals=[float(r['non_rank1_per_10k']) for r in sub]
        ax.scatter(vals,y+off,color=color,marker=marker,s=23,zorder=3)
        for i,(v,r) in enumerate(zip(vals,sub)):
            ax.text(v+.17,i+off,f"{v:.2f} ({r['non_rank1_count']}/{int(r['n']):,})",fontsize=6.7,va='center')
    ax.set(yticks=y,yticklabels=names,xlim=(0,11),xticks=[0,2,4,6],ylim=(5.6,-.6),xlabel='Non-rank-1 cases per 10,000 positive entries')
    ax.text(0,1.10,'● Factor present     ■ Factor absent (gray)',transform=ax.transAxes,fontsize=8)
    foot(fig,'Annotations: rate (count / stratum size). Strata overlap across factors.\nAll 14 non-rank-1 outcomes are training cases, not held-out test errors.\nNo uncertainty estimates or causal effects are inferred from these rates.')
    save(fig,'12_m3_error_factors',['m3/error_factors.csv'],['factor','value','n','non_rank1_count','non_rank1_per_10k'],'All-partition positive-only overlapping factor strata',optional=True)

    s=m3['system_benchmark_summary']
    fig=canvas('M3 processing time by stage','Summed independent runs of five members • not one elapsed run',3.8)
    keys=['candidate_gen_time_sec','feature_eng_time_sec','train_time_sec','inference_time_sec']; names=['Candidates','Features','Training','Inference']
    ax=axis(fig,(.22,.26,.61,.46)); dots(ax,names,[s[k] for k in keys],fmt='{:.2f} s',limits=(0,1800),xlabel='Summed stage time (seconds)')
    foot(fig,f"Wall time sum: {s['total_wall_time_sec']:,.2f} s; stages: {sum(s[k] for k in keys):,.2f} s.\nUnattributed: {s['unattributed_wall_time_sec']:,.2f} s; cause is not assigned.\nPeak RAM: {s['peak_ram_mb']:,.2f} MB; final outputs: {s['final_storage_mb']:.2f} MB.")
    save(fig,'13_m3_system_efficiency',['m3/m3_summary.json'],['system_benchmark_summary'],'Five independent member runs summed',optional=True)

    # Composite previews onto the requested paper; exported individual PNGs stay transparent.
    thumb_w, margin = 1000, 36
    row_heights = [round(max(r['inches'][1] / r['inches'][0] for r in records[i:i+3]) * (thumb_w-2*margin)) + 110 for i in range(0,len(records),3)]
    row_tops = np.cumsum([0] + row_heights[:-1]).tolist()
    sheet=Image.new('RGB',(3*thumb_w,sum(row_heights)),PAPER)
    draw=ImageDraw.Draw(sheet)
    font=ImageFont.truetype(matplotlib.font_manager.findfont('DejaVu Sans'),19)
    for i,record in enumerate(records):
        p=out/record['directory']/(record['name']+'.png')
        with Image.open(p) as src:
            assert src.mode=='RGBA' and src.getpixel((0,0))[3]==0
            assert abs(src.info['dpi'][0]-args.dpi)<.05
            src.thumbnail((thumb_w-2*margin,row_heights[i//3]-110))
            x=(i%3)*thumb_w+margin; y=row_tops[i//3]+75
            sheet.paste(src,(x,y),src)
        draw.text(((i%3)*thumb_w+margin,row_tops[i//3]+20),record['directory']+' / '+record['name'],font=font,fill=INK)
    sheet.save(out/'contact_sheet.png',dpi=(150,150))
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'inputs').rglob('*')) if p.is_file()}
    manifest={'palette':dict(ink=INK,secondary=SECONDARY,gray=GRAY,fill=FILL,paper=PAPER),
              'm2_pr':16,'source_main_commit':'509530151ed6339ade7c99d42c80aea28a9c8db8',
              'inputs_sha256':hashes,'figures':records,'validation':'passed'}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(f'Validated source identities; exported {len(records)} SVG/transparent PNG pairs at {args.dpi} DPI.\n{out / "contact_sheet.png"}')


if __name__=='__main__':
    main()
