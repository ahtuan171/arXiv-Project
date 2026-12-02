"""Regressions for report scopes, not production model performance."""
import json
from pathlib import Path
import sys
import unittest

BOOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BOOK))
from _m3_report import load_evidence, validate, ranking_metrics


class FinalReportTests(unittest.TestCase):
    def setUp(self):
        self.data=load_evidence()

    def test_mrr_missing_gt_and_missing_candidate_denominators(self):
        metrics=ranking_metrics([1,2,None],total_entries=4)
        self.assertEqual(metrics['positive_mrr'],.5)
        self.assertEqual(metrics['all_mrr'],.375)
        self.assertEqual(metrics['hit@1'],1/3)
        self.assertEqual(metrics['hit@3'],2/3)
        self.assertEqual(metrics['hit@5'],2/3)

    def test_invalid_metric_denominator_rejected(self):
        with self.assertRaises(ValueError):ranking_metrics([1,2],total_entries=1)

    def test_pooled_score_cannot_be_replaced_by_member_mean(self):
        self.data['parts'].loc['test','MRR@5_all']=.50156
        with self.assertRaisesRegex(ValueError,'MRR denominator'):validate(self.data)

    def test_source_counts_reconcile_with_member_quotas(self):
        self.data['summary']['labelling_quota_summary']['per_member']['24120238']['manual_total_entries']+=1
        with self.assertRaisesRegex(ValueError,'member quotas'):validate(self.data)

    def test_ablation_requires_canonical_weighted_scores(self):
        self.data['ablation'].loc[1,'Test MRR@5_pos (All)']=.9936440677966102
        with self.assertRaisesRegex(ValueError,'ablation'):validate(self.data)

    def test_runtime_must_include_unattributed_component(self):
        self.data['summary']['system_benchmark_summary']['unattributed_wall_time_sec']=0
        with self.assertRaisesRegex(ValueError,'timing reconciliation'):validate(self.data)

    def test_coverage_is_positive_query_scope(self):
        self.data['coverage']['positive_queries_observed']=472
        with self.assertRaisesRegex(ValueError,'coverage denominator'):validate(self.data)

    def test_error_rates_keep_raw_counts_and_denominators(self):
        self.data['errors'].loc[0,'non_rank1_per_10k']=0
        self.data['summary']['error_analysis']['rows'][0]['non_rank1_per_10k']=0
        with self.assertRaisesRegex(ValueError,'error rate'):validate(self.data)

    def test_all_fourteen_features_required(self):
        self.data['auc']=self.data['auc'].drop('year_missing')
        with self.assertRaisesRegex(ValueError,'14-feature'):validate(self.data)

    def test_notebooks_compile_and_code_is_collapsed(self):
        for path in BOOK.glob('*.ipynb'):
            for i,cell in enumerate(json.loads(path.read_text())['cells']):
                if cell['cell_type']=='code':
                    source=''.join(cell['source'])
                    compile(source,f'{path}:{i}','exec')
                    self.assertIn('hide-input',cell['metadata'].get('tags',[]))
                    self.assertNotIn('include_plotlyjs="cdn"',source)
                    self.assertNotIn('run_experiment(',source)
                    self.assertNotIn('run_m3_pipeline(',source)



class PresentationAssetTests(unittest.TestCase):
    def test_duplicate_inline_scripts_do_not_redeclare_constants(self):
        sys.path.insert(0, str(BOOK / '_ext'))
        from offline_assets import deduplicate_scripts
        from types import SimpleNamespace
        first=SimpleNamespace(filename=None, attributes={'body':'const A=1'})
        duplicate=SimpleNamespace(filename='', attributes={'body':'const A=1'})
        distinct=SimpleNamespace(filename=None, attributes={'body':'const B=2'})
        context={'script_files':[first,duplicate,distinct]}
        deduplicate_scripts(None,None,None,context,None)
        self.assertEqual(context['script_files'],[first,distinct])


if __name__=='__main__':unittest.main()
