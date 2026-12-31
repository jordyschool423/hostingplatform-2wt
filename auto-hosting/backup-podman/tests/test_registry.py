import unittest
import sqlite3
import tempfile

from pathlib import Path
from controller.db.registry import initialize_db


class TestRegistry(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        initialize_db(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def insert_deployment(self, student_id, project_id, port):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO deployments
                (student_id, project_id, pod_name, port, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    student_id,
                    project_id,
                    f"hosting-{student_id}-{project_id}",
                    port,
                    "running",
                    "2026-01-01"
                )
            )

    def test_database_initialization(self):
        with sqlite3.connect(self.db_path) as conn:
            result = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='deployments'"
            ).fetchone()

        self.assertEqual(result, ("deployments",))

    def test_repeated_initialization_preserves_data(self):
        self.insert_deployment("student123", "project456", 8000)

        initialize_db(self.db_path)

        with sqlite3.connect(self.db_path) as conn:
            result = conn.execute(
                "SELECT student_id FROM deployments WHERE port = 8000"
            ).fetchone()

        self.assertEqual(result, ("student123",))

    def test_duplicate_port_rejected(self):
        self.insert_deployment("student123", "project456", 8000)

        with self.assertRaises(sqlite3.IntegrityError):
            self.insert_deployment("student456", "project789", 8000)

    def test_invalid_port_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.insert_deployment("student123", "project456", 9000)