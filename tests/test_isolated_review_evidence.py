import pytest

from scripts.record_isolated_review_evidence import verify_report


def test_report_mapping_requires_a_clean_pass_for_each_exact_file():
    records = [{'script_id':1,'file':'one.spec.ts'}, {'script_id':2,'file':'two.spec.ts'}]
    def suite(name, status='passed'):
        return {'file':f'generated/{name}', 'specs':[{'ok':status == 'passed',
                'tests':[{'results':[{'status':status}]}]}]}
    report = {'stats':{'unexpected':0,'skipped':0},'suites':[suite('one.spec.ts'),suite('two.spec.ts')]}
    verify_report(report,records)
    with pytest.raises(ValueError):verify_report({**report,'suites':[suite('one.spec.ts')]},records)
    with pytest.raises(ValueError):verify_report({**report,'suites':[suite('one.spec.ts'),suite('two.spec.ts','skipped')]},records)
    with pytest.raises(ValueError):verify_report({**report,'suites':[suite('one.spec.ts'),suite('two.spec.ts'),suite('two.spec.ts')]},records)
    with pytest.raises(ValueError):verify_report({**report,'stats':{'unexpected':0,'skipped':1}},records)
