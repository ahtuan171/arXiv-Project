"""Read and reconcile committed M3 evidence for the book; no model fitting."""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / 'docs/review-evidence/m3/five-member-run'


def ranking_metrics(ranks, *, total_entries):
    """Ranks for GT-bearing queries; None means GT absent from top five."""
    if not ranks or total_entries < len(ranks):
        raise ValueError('Invalid evaluation denominators')
    rr = sum(1/r for r in ranks if r is not None and 1 <= r <= 5)
    return {'all_mrr': rr/total_entries, 'positive_mrr': rr/len(ranks),
            **{f'hit@{k}': sum(r is not None and 1 <= r <= k for r in ranks)/len(ranks) for k in (1,3,5)}}


def load_evidence(root=DATA):
    root = Path(root)
    summary = json.loads((root/'m3_summary.json').read_text())
    coverage = json.loads((root/'test_candidate_coverage.json').read_text())
    if summary['schema_version'] != 3:
        raise ValueError('Expected M3 schema 3')
    def read(name, indexed=False):
        return pd.read_csv(root/name, index_col=0 if indexed else None, keep_default_na=False)
    data = dict(summary=summary, coverage=coverage,
                parts=read('metrics_by_partition.csv', True),
                groups=read('metrics_manual_vs_auto.csv', True),
                benchmark=read('model_benchmark_5members_mean.csv').set_index('model'),
                auc=read('feature_auc.csv', True)['roc_auc'],
                ablation=read('ablation_study.csv'), errors=read('error_factors.csv'))
    validate(data)
    return data


def validate(d):
    s, parts, groups = d['summary'], d['parts'], d['groups']
    def equal(a,b,where):
        if not math.isclose(float(a),float(b),rel_tol=1e-12,abs_tol=1e-12):
            raise ValueError(f'Inconsistent {where}: {a} != {b}')
    for name in parts.index:
        r=parts.loc[name]
        equal(r.entries,r.positive_entries+r.no_groundtruth,'GT denominator')
        equal(r['MRR@5_all']*r.entries,r['MRR@5_pos']*r.positive_entries,'MRR denominator')
        for field,value in s['metrics_by_partition'][name].items():
            equal(r[field],value,'partition JSON/CSV')
    for field in ['publications','entries','positive_entries','no_groundtruth']:
        equal(parts.loc[['train','valid','test'],field].sum(),parts.loc['ALL',field],'partition total')
        for split in ['train','valid','test']:
            equal(sum(groups.loc[f'{split}_{source}',field] for source in ['manual','automatic']),parts.loc[split,field],'source total')
    for name in groups.index:
        for field,value in s['metrics_manual_vs_auto'][name].items():
            equal(groups.loc[name,field],value,'source JSON/CSV')
    members=s['labelling_quota_summary']['per_member']
    if len(members)!=5: raise ValueError('Expected five members')
    for source,key in [('manual','manual'),('automatic','auto')]:
        for field,member_field in [('publications','papers'),('entries','total_entries'),('positive_entries','positives')]:
            equal(groups.loc[[f'{p}_{source}' for p in ['train','valid','test']],field].sum(),
                  sum(m[f'{key}_{member_field}'] for m in members.values()),'member quotas')
    for model,row in d['benchmark'].iterrows():
        for field,value in s['model_benchmark_mean_5members'][model].items():equal(row[field],value,'model benchmark')
    for key,expected in [('ablation',s['ablation_study']),('errors',s['error_analysis']['rows'])]:
        actual=d[key].to_dict(orient='records')
        if len(actual)!=len(expected):raise ValueError('Row count mismatch')
        for a,b in zip(actual,expected):
            for field,value in b.items():
                if isinstance(value,(float,int)) and not isinstance(value,bool):equal(a[field],value,key)
                elif str(a[field]).lower()!=str(value).lower():raise ValueError(f'Inconsistent {key}.{field}')
    manual,auto=(groups.loc['test_'+source,'positive_entries'] for source in ['manual','automatic'])
    for _,row in d['ablation'].iterrows():
        equal(row['Test MRR@5_pos (All)'],(manual*row['Test MRR@5_pos (Manual)']+auto*row['Test MRR@5_pos (Auto)'])/(manual+auto),'ablation weighted mean')
    if set(d['auc'].index)!=set(s['feature_definitions']['supplemental']):raise ValueError('Incomplete 14-feature AUC')
    if len(s['feature_definitions']['production'])!=16:raise ValueError('Expected 16 production features')
    cov=d['coverage'];equal(cov['positive_queries_observed'],parts.loc['test','positive_entries'],'coverage denominator')
    for source in ['manual','automatic']:equal(cov['source_groups'][source],groups.loc['test_'+source,'positive_entries'],'coverage source')
    timing=s['system_benchmark_summary']
    equal(timing['total_wall_time_sec'],sum(timing[k] for k in ['candidate_gen_time_sec','feature_eng_time_sec','train_time_sec','inference_time_sec','unattributed_wall_time_sec']),'timing reconciliation')
    for _,rows in d['errors'].groupby('factor',sort=False):
        equal(rows.n.sum(),parts.loc['ALL','positive_entries'],'error strata')
        equal(rows.non_rank1_count.sum(),14,'non-rank1 total')
        for _,r in rows.iterrows():equal(r.non_rank1_per_10k,10000*r.non_rank1_count/r.n,'error rate')
