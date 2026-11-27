"""Recover matching source snapshots from an explicitly named SQLite backup."""
import argparse
import hashlib
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent.database import SessionLocal
from agent.services.script_versions import recover_backup_source


def main(backup_path, session_factory=SessionLocal, story_ids=None):
    path = Path(backup_path).resolve(strict=True)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    provenance = f"sqlite-backup-sha256:{digest}"
    source = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)
    db = session_factory()
    try:
        rows = source.execute('SELECT id, story_id, test_case_id, script_content FROM generated_scripts').fetchall()
        if story_ids is not None:
            rows = [row for row in rows if row[1] in story_ids]
        recovered = unchanged = 0
        with db.begin():
            for script_id, story_id, case_id, content in rows:
                result = recover_backup_source(db, script_id, story_id, case_id, content, provenance)
                recovered += int(result is not None)
                unchanged += int(result is None)
        print(f'backup_digest={digest} matching_historical_records={recovered} unchanged={unchanged}')
    finally:
        db.close(); source.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('backup_path')
    parser.add_argument('--story', type=int, action='append', help='Limit recovery to specific story IDs')
    args = parser.parse_args()
    main(args.backup_path, story_ids=set(args.story) if args.story else None)
