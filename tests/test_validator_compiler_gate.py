from pathlib import Path
from unittest.mock import patch
import subprocess

from agent.services.code_validator import TypeScriptValidator


def test_missing_project_compiler_is_not_validation_success(tmp_path):
    directory = tmp_path / 'tests' / 'generated'
    directory.mkdir(parents=True)
    source = directory / 'test.spec.ts'
    source.write_text("import { test } from '@playwright/test';\ntest('example', () => {});", encoding='utf-8')
    result = TypeScriptValidator.validate_script(str(source))
    assert result['valid'] is False
    assert 'compiler not found' in result['errors']


def test_compiler_launch_failure_or_timeout_is_not_success(tmp_path):
    for error in (OSError('missing node'), subprocess.TimeoutExpired('tsc', 10)):
        with patch('agent.services.code_validator.subprocess.run', side_effect=error):
            result = TypeScriptValidator._run_local_tsc_check(tmp_path, Path('tsc'))
        assert result['success'] is False
        assert 'could not complete' in result['output']
