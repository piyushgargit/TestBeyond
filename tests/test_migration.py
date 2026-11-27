# -*- coding: utf-8 -*-
"""
Automated unit tests for safe, idempotent SQLite schema migration.
Verifies legacy database upgrades and fresh database initialization.
STRICTLY USES TEMPORARY IN-MEMORY SQLITE DATABASES - DOES NOT TOUCH PRODUCTION DB.
"""

import unittest
from sqlalchemy import create_engine, text, inspect
from agent.database import init_db, migrate_sqlite_schema, MIGRATION_COLUMNS


class TestDatabaseMigration(unittest.TestCase):
    def test_version_history_triggers_prevent_direct_sql_mutation(self):
        from sqlalchemy.exc import IntegrityError
        engine = create_engine("sqlite:///:memory:")
        init_db(target_engine=engine)
        init_db(target_engine=engine)
        with engine.begin() as conn:
            conn.execute(text("INSERT INTO script_versions (script_id,version_number,content,content_hash,generation_reason,validation_status,created_at) VALUES (1,1,'original','hash','baseline','PENDING',CURRENT_TIMESTAMP)"))
        for statement in ("UPDATE script_versions SET content='changed' WHERE id=1", "DELETE FROM script_versions WHERE id=1"):
            with self.assertRaises(IntegrityError):
                with engine.begin() as conn:
                    conn.execute(text(statement))
        with engine.connect() as conn:
            self.assertEqual(conn.execute(text("SELECT content FROM script_versions WHERE id=1")).scalar(), 'original')
        engine.dispose()

    def test_verified_backup_copy_migrates_without_changing_original(self):
        import hashlib
        import shutil
        import tempfile
        from pathlib import Path
        backup = Path(__file__).resolve().parents[1] / 'qa_agent.pre-versioning-20261125-123027.db'
        if not backup.is_file():
            self.skipTest('Verified local backup is not present')
        before = hashlib.sha256(backup.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / 'copy.db'
            shutil.copy2(backup, copy)
            engine = create_engine('sqlite:///' + copy.as_posix())
            init_db(engine); init_db(engine)
            with engine.connect() as conn:
                self.assertEqual(conn.execute(text('PRAGMA integrity_check')).scalar(), 'ok')
                self.assertEqual(conn.execute(text('SELECT count(*) FROM generated_scripts WHERE current_version_id IS NULL')).scalar(), 0)
                self.assertEqual(conn.execute(text("SELECT count(*) FROM sqlite_master WHERE type='trigger' AND name LIKE 'immutable_%'")).scalar(), 8)
            from sqlalchemy.exc import IntegrityError
            with self.assertRaises(IntegrityError):
                with engine.begin() as conn:
                    conn.execute(text("UPDATE script_versions SET content='altered' WHERE id=(SELECT min(id) FROM script_versions)"))
            engine.dispose()
        self.assertEqual(hashlib.sha256(backup.read_bytes()).hexdigest(), before)
    def test_legacy_database_migration(self):
        """
        Create a legacy SQLite database schema lacking the 4 new columns,
        insert legacy records, run init_db(), and verify:
        1. Existing records survive migration intact.
        2. Missing columns are added.
        3. Existing columns are not duplicated.
        4. Running migration multiple times is safe and idempotent.
        """
        # Create an isolated in-memory SQLite engine
        legacy_engine = create_engine("sqlite:///:memory:")

        # 1. Create legacy test_cases table without the 4 new columns
        with legacy_engine.connect() as conn:
            conn.execute(text("""
                CREATE TABLE user_stories (
                    work_item_id INTEGER PRIMARY KEY,
                    title VARCHAR(512) NOT NULL,
                    state VARCHAR(64),
                    board_column VARCHAR(128),
                    last_processed_rev INTEGER DEFAULT 0,
                    ac_hash VARCHAR(64),
                    current_stage VARCHAR(64) DEFAULT 'INGESTED',
                    created_at DATETIME,
                    updated_at DATETIME
                );
            """))
            conn.execute(text("""
                CREATE TABLE test_cases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ado_test_case_id INTEGER,
                    story_id INTEGER NOT NULL,
                    title VARCHAR(512) NOT NULL,
                    steps_json TEXT NOT NULL,
                    priority VARCHAR(32) DEFAULT '2',
                    source VARCHAR(64) DEFAULT 'Explicit Requirement',
                    feasibility_status VARCHAR(64) DEFAULT 'PENDING',
                    block_reason TEXT,
                    created_at DATETIME,
                    FOREIGN KEY (story_id) REFERENCES user_stories(work_item_id)
                );
            """))
            # Insert legacy records
            conn.execute(text("""
                INSERT INTO user_stories (work_item_id, title)
                VALUES (101, 'Legacy Story');
            """))
            conn.execute(text("""
                INSERT INTO test_cases (ado_test_case_id, story_id, title, steps_json, priority)
                VALUES (5001, 101, 'Legacy Test Case Title', '[{"action": "click", "expected_result": "done"}]', '1');
            """))
            conn.commit()

        # Verify initial legacy columns lack the 4 new columns
        with legacy_engine.connect() as conn:
            initial_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(test_cases)")).fetchall()}
            for col in MIGRATION_COLUMNS:
                self.assertNotIn(col, initial_cols)

        # 2. Run init_db on the legacy database
        init_db(target_engine=legacy_engine)

        # 3. Verify missing columns were added and existing columns survived
        with legacy_engine.connect() as conn:
            migrated_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(test_cases)")).fetchall()}
            for col in MIGRATION_COLUMNS:
                self.assertIn(col, migrated_cols)

            # 4. Verify existing record survived intact
            record = conn.execute(text("SELECT id, ado_test_case_id, title, priority, description FROM test_cases WHERE id=1")).fetchone()
            self.assertIsNotNone(record)
            self.assertEqual(record[1], 5001)
            self.assertEqual(record[2], "Legacy Test Case Title")
            self.assertEqual(record[3], "1")
            self.assertIsNone(record[4])  # Newly added column is NULL for legacy records

        # 5. Run init_db a second time to verify idempotency and no errors or column duplications
        init_db(target_engine=legacy_engine)

        with legacy_engine.connect() as conn:
            second_check_cols = [row[1] for row in conn.execute(text("PRAGMA table_info(test_cases)")).fetchall()]
            # Ensure each column appears exactly once
            self.assertEqual(len(second_check_cols), len(set(second_check_cols)))
            for col in MIGRATION_COLUMNS:
                self.assertEqual(second_check_cols.count(col), 1)

        legacy_engine.dispose()

    def test_fresh_database_initialization(self):
        """Verify that a completely new database initializes successfully with all columns."""
        fresh_engine = create_engine("sqlite:///:memory:")
        init_db(target_engine=fresh_engine)

        with fresh_engine.connect() as conn:
            cols = {row[1] for row in conn.execute(text("PRAGMA table_info(test_cases)")).fetchall()}
            for col in MIGRATION_COLUMNS:
                self.assertIn(col, cols)
            self.assertIn("title", cols)
            self.assertIn("steps_json", cols)

        fresh_engine.dispose()


if __name__ == "__main__":
    unittest.main()
