import sqlite3

import pytest
from sqlalchemy import create_engine

from agent.database import init_db
from scripts.migrate_script_versions import assert_existing_rows_preserved, migrate


def test_migration_keeps_verified_backup_and_refuses_overwrite(tmp_path):
    database = tmp_path / 'agent.db'
    backup = tmp_path / 'before.db'
    engine = create_engine('sqlite:///' + database.as_posix())
    init_db(engine)
    engine.dispose()
    result = migrate(database, backup)
    assert result['integrity'] == 'ok' and result['triggers'] == 8
    with sqlite3.connect(backup) as conn:
        assert conn.execute('pragma integrity_check').fetchone()[0] == 'ok'
    before = backup.read_bytes()
    with pytest.raises(ValueError, match='new path'):
        migrate(database, backup)
    assert backup.read_bytes() == before


def test_row_comparison_detects_changes_even_when_counts_match(tmp_path):
    first = tmp_path / 'first.db'
    second = tmp_path / 'second.db'
    for path, value in ((first, 'before'), (second, 'after')):
        with sqlite3.connect(path) as conn:
            conn.execute('create table existing (id integer primary key, value text)')
            conn.execute('insert into existing values (1, ?)', (value,))
    with pytest.raises(RuntimeError, match='Existing rows changed'):
        assert_existing_rows_preserved(first, second)


def test_migration_refuses_running_execution(tmp_path):
    database = tmp_path / 'busy.db'
    backup = tmp_path / 'busy-backup.db'
    with sqlite3.connect(database) as conn:
        conn.execute('create table execution_runs (id integer, status text)')
        conn.execute("insert into execution_runs values (1, 'Running')")
    with pytest.raises(ValueError, match='execution is running'):
        migrate(database, backup)
    with sqlite3.connect(database) as conn:
        assert conn.execute('select status from execution_runs').fetchone()[0] == 'Running'


def test_migration_command_rehearses_on_preserved_backup_copy(tmp_path):
    import hashlib
    import shutil
    from pathlib import Path
    preserved = Path(__file__).resolve().parents[1] / 'qa_agent.pre-versioning-20261125-123027.db'
    if not preserved.exists():
        pytest.skip('Preserved development backup is unavailable')
    before = hashlib.sha256(preserved.read_bytes()).hexdigest()
    database = tmp_path / 'copy.db'
    shutil.copy2(preserved, database)
    result = migrate(database, tmp_path / 'new-backup.db')
    assert result['scripts'] > 0 and result['versions'] >= result['scripts']
    with sqlite3.connect(database) as conn:
        columns={row[1] for row in conn.execute('pragma table_info(bug_mappings)')}
        assert {'proposal_description','reproduction_steps','business_impact','expected_text','actual_text'} <= columns
    assert hashlib.sha256(preserved.read_bytes()).hexdigest() == before
