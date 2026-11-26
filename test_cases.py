"""Unit tests for task_manager, analytics, and CLI formatting."""

from __future__ import annotations

from datetime import date, timedelta
import json
from pathlib import Path
import tempfile
import unittest

from analytics import ProductivityAnalytics, generate_sample_dataset, run_analytics_pipeline
from main import format_task_table
from task_manager import Task, TaskManager


class TestTaskValidationAndLifecycle(unittest.TestCase):
    """Tests for Task validation and TaskManager CRUD persistence."""

    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.storage_file = Path(self.tmp_dir.name) / "tasks.json"
        self.manager = TaskManager(storage_path=self.storage_file)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_add_and_persist_task(self) -> None:
        task = self.manager.add_task(
            title="Implement caching layer",
            category="Engineering",
            priority="High",
            due_date="2026-12-01",
            estimated_hours=4.0,
            tags=["Backend", "Perf", "perf"],
        )
        self.assertEqual(task.status, "Pending")
        self.assertEqual(task.tags, ["backend", "perf"])
        self.assertTrue(self.storage_file.exists())

        reloaded = TaskManager(storage_path=self.storage_file)
        fetched = reloaded.get_task(task.id)
        self.assertEqual(fetched.title, "Implement caching layer")
        self.assertEqual(fetched.priority, "High")

    def test_validation_rejects_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            self.manager.add_task(title="   ")
        with self.assertRaises(ValueError):
            self.manager.add_task(title="Bad priority", priority="Urgent")
        with self.assertRaises(ValueError):
            self.manager.add_task(title="Bad date", due_date="11/26/2026")
        with self.assertRaises(ValueError):
            self.manager.add_task(title="Negative hours", estimated_hours=-1.5)

    def test_start_complete_update_and_delete(self) -> None:
        task = self.manager.add_task(
            title="Write release notes",
            category="Documentation",
            estimated_hours=2.0,
        )
        started = self.manager.start_task(task.id)
        self.assertEqual(started.status, "In Progress")
        self.assertIsNone(started.completed_at)

        completed = self.manager.complete_task(task.id, actual_hours=1.5)
        self.assertEqual(completed.status, "Completed")
        self.assertEqual(completed.actual_hours, 1.5)
        self.assertIsNotNone(completed.completed_at)

        updated = self.manager.update_task(task.id, priority="Low")
        self.assertEqual(updated.priority, "Low")

        removed = self.manager.delete_task(task.id)
        self.assertEqual(removed.id, task.id)
        with self.assertRaises(KeyError):
            self.manager.get_task(task.id)

    def test_filtering_search_and_overdue(self) -> None:
        today = date(2026, 11, 26)
        self.manager.add_task(
            title="Overdue report",
            category="Planning",
            priority="Critical",
            status="Pending",
            due_date=(today - timedelta(days=2)).isoformat(),
            tags=["q4"],
        )
        self.manager.add_task(
            title="Completed milestone",
            category="Planning",
            priority="Medium",
            status="Completed",
            due_date=(today - timedelta(days=5)).isoformat(),
            tags=["q4"],
        )
        self.manager.add_task(
            title="Future API refactor",
            category="Engineering",
            priority="High",
            status="In Progress",
            due_date=(today + timedelta(days=3)).isoformat(),
            tags=["api"],
        )

        overdue = self.manager.get_overdue_tasks(reference_date=today)
        self.assertEqual(len(overdue), 1)
        self.assertEqual(overdue[0].title, "Overdue report")

        filtered = self.manager.list_tasks(category="planning", tag="q4")
        self.assertEqual(len(filtered), 2)

        searched = self.manager.list_tasks(search="refactor")
        self.assertEqual(len(searched), 1)
        self.assertEqual(searched[0].category, "Engineering")


class TestAnalyticsAndCharts(unittest.TestCase):
    """Tests for KPI calculations, sample data generation, and chart outputs."""

    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.base_path = Path(self.tmp_dir.name)
        self.data_file = self.base_path / "tasks.json"
        self.charts_dir = self.base_path / "charts"
        self.report_file = self.base_path / "summary.json"

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_sample_dataset_and_metrics(self) -> None:
        ref = date(2026, 11, 26)
        manager = generate_sample_dataset(
            storage_path=self.data_file,
            reference_date=ref,
            overwrite=True,
        )
        tasks = manager.list_tasks()
        self.assertEqual(len(tasks), 15)

        analytics = ProductivityAnalytics(manager)
        metrics = analytics.summary_metrics(reference_date=ref)
        self.assertEqual(metrics["total_tasks"], 15)
        self.assertEqual(metrics["completed_tasks"], 9)
        self.assertEqual(metrics["cancelled_tasks"], 1)
        self.assertEqual(metrics["overdue_tasks"], 1)
        self.assertAlmostEqual(metrics["completion_rate_pct"], 64.3, places=1)
        self.assertGreater(metrics["productivity_score"], 0)

        categories = analytics.category_breakdown()
        self.assertIn("Engineering", categories)
        self.assertIn("Planning", categories)

        trend = analytics.daily_completion_trend()
        self.assertTrue(len(trend) >= 5)

    def test_pipeline_generates_charts_and_summary(self) -> None:
        outcome = run_analytics_pipeline(
            storage_path=self.data_file,
            charts_dir=self.charts_dir,
            report_path=self.report_file,
        )
        self.assertEqual(outcome["task_count"], 15)
        self.assertTrue(self.report_file.exists())

        summary_payload = json.loads(self.report_file.read_text(encoding="utf-8"))
        self.assertIn("summary", summary_payload)
        self.assertIn("categories", summary_payload)

        self.assertEqual(len(outcome["charts"]), 3)
        for chart_path in outcome["charts"]:
            p = Path(chart_path)
            self.assertTrue(p.exists(), f"Missing chart file: {p}")
            self.assertGreater(p.stat().st_size, 1000, f"Chart file too small: {p}")

    def test_cli_table_formatter(self) -> None:
        self.assertEqual(format_task_table([]), "No matching tasks found.")
        t = Task(title="Verify table output", category="QA", priority="Low")
        rendered = format_task_table([t])
        self.assertIn("Verify table output", rendered)
        self.assertIn("QA", rendered)


if __name__ == "__main__":
    unittest.main(verbosity=2)
