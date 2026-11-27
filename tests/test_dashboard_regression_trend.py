from pathlib import Path
import subprocess


def test_regression_trend_renders_recorded_counts_and_empty_state():
    root=Path(__file__).resolve().parents[1]
    script=r'''
const fs=require('fs');
const html=fs.readFileSync(process.argv[1],'utf8');
const match=html.match(/function renderRegressionTrend\(items\) \{([\s\S]*?)\n    \}/);
if (!match) throw Error('Trend function missing');
const target={innerHTML:'',textContent:''};
global.document={getElementById:()=>target};
new Function('items',match[1])([]);
if (target.textContent !== 'No regression runs recorded.') throw Error('Missing empty state');
new Function('items',match[1])([{id:2,execution_type:'REGRESSION',passed_tests:2,failed_tests:1,skipped_tests:0,blocked_tests:0},{id:1,execution_type:'REGRESSION',passed_tests:1,failed_tests:0,skipped_tests:1,blocked_tests:0}]);
if (!target.innerHTML.includes('2 passed · 1 failed') || target.innerHTML.indexOf('Run #1') > target.innerHTML.indexOf('Run #2')) throw Error('Incorrect trend counts or chronology');
'''
    result=subprocess.run(['node','-e',script,str(root/'agent'/'templates'/'dashboard.html')],capture_output=True,text=True,timeout=15)
    assert result.returncode==0,result.stderr
