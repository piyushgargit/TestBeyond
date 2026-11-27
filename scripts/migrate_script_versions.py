"""Back up and migrate a quiescent local SQLite QA Agent database.

Stop the intended QA Agent service before invoking this command. The backup
is created exclusively and checked before any schema change is attempted.
"""
import argparse
import hashlib
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import create_engine, text
from agent.database import init_db


def assert_existing_rows_preserved(database: Path, backup: Path):
    """Compare every original table using its original columns and row counts."""
    def quote(identifier):
        return '"' + identifier.replace('"', '""') + '"'

    with sqlite3.connect(database.as_uri() + '?mode=ro', uri=True) as conn:
        conn.execute('ATTACH DATABASE ? AS before_migration', (backup.as_uri() + '?mode=ro',))
        tables = [r[0] for r in conn.execute("SELECT name FROM before_migration.sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
        for table in tables:
            name = quote(table)
            columns = [row[1] for row in conn.execute(f'PRAGMA before_migration.table_info({name})')]
            projection = ', '.join(quote(column) for column in columns)
            old = f'before_migration.{name}'
            new = f'main.{name}'
            if conn.execute(f'SELECT count(*) FROM {old}').fetchone()[0] != conn.execute(f'SELECT count(*) FROM {new}').fetchone()[0]:
                raise RuntimeError(f'Existing row count changed during migration: {table}')
            for left, right in ((old, new), (new, old)):
                sql = f'SELECT {projection} FROM {left} EXCEPT SELECT {projection} FROM {right} LIMIT 1'
                if conn.execute(sql).fetchone() is not None:
                    raise RuntimeError(f'Existing rows changed during migration: {table}')


def migrate(database: Path, backup: Path):
    database, backup = database.resolve(), backup.resolve()
    if not database.is_file():
        raise ValueError("Database does not exist")
    if database == backup or backup.exists():
        raise ValueError("Backup must be a new path distinct from the database")
    # Exclusive creation prevents replacing any existing user backup.
    with backup.open("xb"):
        pass
    try:
        source = sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)
        try:
            if source.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("Source database integrity check failed")
            tables = {r[0] for r in source.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if "execution_runs" in tables and source.execute("SELECT count(*) FROM execution_runs WHERE status='Running'").fetchone()[0]:
                raise ValueError("An execution is running; migration requires a quiescent service")
            target = sqlite3.connect(backup)
            try:
                source.backup(target)
                if target.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise ValueError("Backup integrity check failed")
            finally:
                target.close()
        finally:
            source.close()
        backup_hash = hashlib.sha256(backup.read_bytes()).hexdigest()
        engine = create_engine("sqlite:///" + database.as_posix())
        try:
            init_db(engine)
            init_db(engine)
            with engine.connect() as conn:
                integrity = conn.execute(text("PRAGMA integrity_check")).scalar()
                missing = conn.execute(text("SELECT count(*) FROM generated_scripts WHERE current_version_id IS NULL")).scalar()
                scripts = conn.execute(text("SELECT count(*) FROM generated_scripts")).scalar()
                versions = conn.execute(text("SELECT count(*) FROM script_versions")).scalar()
                triggers = conn.execute(text("SELECT count(*) FROM sqlite_master WHERE type='trigger' AND name LIKE 'immutable_%'")).scalar()
            if integrity != "ok" or missing or triggers != 8:
                raise RuntimeError(f"Post-migration check failed: integrity={integrity}, missing={missing}, triggers={triggers}")
            assert_existing_rows_preserved(database, backup)
            if hashlib.sha256(backup.read_bytes()).hexdigest() != backup_hash:
                raise RuntimeError("Backup changed during migration")
            return {"backup": str(backup), "backup_sha256": backup_hash,
                    "scripts": scripts, "versions": versions, "triggers": triggers, "integrity": integrity}
        finally:
            engine.dispose()
    except Exception:
        # Preserve even an incomplete backup for inspection; never overwrite or
        # delete the original database in an error handler.
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("backup", type=Path)
    args = parser.parse_args()
    print(migrate(args.database, args.backup))
