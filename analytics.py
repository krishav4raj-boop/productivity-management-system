"""Productivity analytics, sample data seeding, and matplotlib chart generation."""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from task_manager import (
    DEFAULT_DATA_PATH,
    VALID_PRIORITIES,
    VALID_STATUSES,
    Task,
    TaskManager,
)

DEFAULT_CHARTS_DIR = Path("charts")
DEFAULT_REPORT_PATH = Path("data") / "analytics_summary.json"


def generate_sample_dataset(
    storage_path: str | Path = DEFAULT_DATA_PATH,
    reference_date: Optional[date] = None,
    overwrite: bool = False,
) -> TaskManager:
    """Populate a realistic multi-category task dataset for demos and charts."""
    ref = reference_date or date.today()
    manager = TaskManager(storage_path=storage_path)
    if manager.list_tasks() and not overwrite:
        return manager

    if overwrite:
        manager.clear_tasks()

    sample_specs = [
        {
            "task_id": "tsk-001",
            "title": "Design modular REST API schema",
            "description": "Define OpenAPI contracts for tasks and user profiles.",
            "category": "Engineering",
            "priority": "High",
            "status": "Completed",
            "due_offset": -8,
            "created_offset": -12,
            "completed_offset": -8,
            "estimated_hours": 5.0,
            "actual_hours": 4.5,
            "tags": ["api", "architecture"],
        },
        {
            "task_id": "tsk-002",
            "title": "Implement JWT authentication middleware",
            "description": "Add token verification and refresh rotation.",
            "category": "Engineering",
            "priority": "Critical",
            "status": "Completed",
            "due_offset": -6,
            "created_offset": -11,
            "completed_offset": -7,
            "estimated_hours": 6.0,
            "actual_hours": 7.0,
            "tags": ["security", "backend"],
        },
        {
            "task_id": "tsk-003",
            "title": "Write automated unit test suite",
            "description": "Cover task CRUD, validation, and analytics edge cases.",
            "category": "Engineering",
            "priority": "High",
            "status": "Completed",
            "due_offset": -4,
            "created_offset": -9,
            "completed_offset": -5,
            "estimated_hours": 4.0,
            "actual_hours": 3.5,
            "tags": ["testing", "quality"],
        },
        {
            "task_id": "tsk-004",
            "title": "Prepare Q4 roadmap presentation",
            "description": "Summarize milestones, staffing, and delivery risks.",
            "category": "Planning",
            "priority": "High",
            "status": "Completed",
            "due_offset": -5,
            "created_offset": -10,
            "completed_offset": -5,
            "estimated_hours": 3.5,
            "actual_hours": 4.0,
            "tags": ["roadmap", "leadership"],
        },
        {
            "task_id": "tsk-005",
            "title": "Conduct weekly sprint retrospective",
            "description": "Capture velocity insights and team action items.",
            "category": "Planning",
            "priority": "Medium",
            "status": "Completed",
            "due_offset": -3,
            "created_offset": -6,
            "completed_offset": -4,
            "estimated_hours": 1.5,
            "actual_hours": 1.5,
            "tags": ["agile", "team"],
        },
        {
            "task_id": "tsk-006",
            "title": "Publish API onboarding guide",
            "description": "Document quickstart curl and Python SDK examples.",
            "category": "Documentation",
            "priority": "Medium",
            "status": "Completed",
            "due_offset": -2,
            "created_offset": -7,
            "completed_offset": -3,
            "estimated_hours": 3.0,
            "actual_hours": 2.5,
            "tags": ["docs", "onboarding"],
        },
        {
            "task_id": "tsk-007",
            "title": "Optimize database query indexes",
            "description": "Eliminate sequential scans on task filter queries.",
            "category": "Engineering",
            "priority": "Critical",
            "status": "Completed",
            "due_offset": -1,
            "created_offset": -5,
            "completed_offset": -2,
            "estimated_hours": 4.5,
            "actual_hours": 5.0,
            "tags": ["performance", "database"],
        },
        {
            "task_id": "tsk-008",
            "title": "Review customer feedback digest",
            "description": "Triage top 20 usability requests from beta cohort.",
            "category": "Research",
            "priority": "Medium",
            "status": "Completed",
            "due_offset": -1,
            "created_offset": -4,
            "completed_offset": -1,
            "estimated_hours": 2.5,
            "actual_hours": 2.0,
            "tags": ["ux", "feedback"],
        },
        {
            "task_id": "tsk-009",
            "title": "Build interactive analytics dashboard",
            "description": "Integrate completion trends and workload charts.",
            "category": "Engineering",
            "priority": "High",
            "status": "In Progress",
            "due_offset": 2,
            "created_offset": -3,
            "completed_offset": None,
            "estimated_hours": 6.0,
            "actual_hours": 3.5,
            "tags": ["analytics", "charts"],
        },
        {
            "task_id": "tsk-010",
            "title": "Draft security compliance checklist",
            "description": "Map controls to SOC2 readiness requirements.",
            "category": "Documentation",
            "priority": "High",
            "status": "In Progress",
            "due_offset": 3,
            "created_offset": -4,
            "completed_offset": None,
            "estimated_hours": 4.0,
            "actual_hours": 2.0,
            "tags": ["security", "compliance"],
        },
        {
            "task_id": "tsk-011",
            "title": "Benchmark async worker queue",
            "description": "Measure throughput under 500 concurrent jobs.",
            "category": "Research",
            "priority": "Medium",
            "status": "Pending",
            "due_offset": -2,
            "created_offset": -6,
            "completed_offset": None,
            "estimated_hours": 3.0,
            "actual_hours": 0.0,
            "tags": ["benchmark", "async"],
        },
        {
            "task_id": "tsk-012",
            "title": "Configure CI release workflow",
            "description": "Automate linting, tests, and package build checks.",
            "category": "Operations",
            "priority": "High",
            "status": "Pending",
            "due_offset": 1,
            "created_offset": -2,
            "completed_offset": None,
            "estimated_hours": 3.0,
            "actual_hours": 0.0,
            "tags": ["ci", "devops"],
        },
        {
            "task_id": "tsk-013",
            "title": "Audit cloud staging costs",
            "description": "Identify idle compute instances and storage snapshots.",
            "category": "Operations",
            "priority": "Low",
            "status": "Completed",
            "due_offset": -2,
            "created_offset": -6,
            "completed_offset": -2,
            "estimated_hours": 2.0,
            "actual_hours": 1.5,
            "tags": ["finops", "cloud"],
        },
        {
            "task_id": "tsk-014",
            "title": "Evaluate notification webhook providers",
            "description": "Compare delivery SLA and retry guarantees.",
            "category": "Research",
            "priority": "Low",
            "status": "Cancelled",
            "due_offset": 4,
            "created_offset": -5,
            "completed_offset": None,
            "estimated_hours": 2.0,
            "actual_hours": 0.5,
            "tags": ["webhooks"],
        },
        {
            "task_id": "tsk-015",
            "title": "Schedule cross-team architecture sync",
            "description": "Align data pipeline contracts before Q1 kickoff.",
            "category": "Planning",
            "priority": "Medium",
            "status": "Pending",
            "due_offset": 5,
            "created_offset": -1,
            "completed_offset": None,
            "estimated_hours": 1.5,
            "actual_hours": 0.0,
            "tags": ["alignment", "planning"],
        },
    ]

    for spec in sample_specs:
        created_dt = datetime.combine(
            ref + timedelta(days=spec["created_offset"]), datetime.min.time()
        ).replace(hour=9, minute=30)
        completed_dt = None
        if spec["completed_offset"] is not None:
            completed_dt = datetime.combine(
                ref + timedelta(days=spec["completed_offset"]), datetime.min.time()
            ).replace(hour=17, minute=0)

        manager.add_task(
            task_id=spec["task_id"],
            title=spec["title"],
            description=spec["description"],
            category=spec["category"],
            priority=spec["priority"],
            status=spec["status"],
            due_date=(ref + timedelta(days=spec["due_offset"])).isoformat(),
            estimated_hours=spec["estimated_hours"],
            actual_hours=spec["actual_hours"],
            tags=spec["tags"],
            created_at=created_dt.isoformat(),
            completed_at=completed_dt.isoformat() if completed_dt else None,
        )

    return manager


class ProductivityAnalytics:
    """Computes productivity KPIs, category metrics, trends, and charts."""

    def __init__(self, tasks: List[Task] | TaskManager) -> None:
        if isinstance(tasks, TaskManager):
            self.tasks = tasks.list_tasks()
        else:
            self.tasks = list(tasks)

    def summary_metrics(self, reference_date: Optional[date] = None) -> Dict[str, Any]:
        """Compute high-level task and time productivity metrics."""
        ref = reference_date or date.today()
        total = len(self.tasks)
        status_counts = Counter(t.status for t in self.tasks)
        completed = status_counts.get("Completed", 0)
        in_progress = status_counts.get("In Progress", 0)
        pending = status_counts.get("Pending", 0)
        cancelled = status_counts.get("Cancelled", 0)
        active_denominator = total - cancelled

        completion_rate = (
            round((completed / active_denominator) * 100, 1)
            if active_denominator > 0
            else 0.0
        )
        overdue_count = sum(1 for t in self.tasks if t.is_overdue(ref))

        completed_tasks = [t for t in self.tasks if t.status == "Completed"]
        total_estimated = round(sum(t.estimated_hours for t in self.tasks), 2)
        total_actual = round(sum(t.actual_hours for t in self.tasks), 2)

        completed_est = sum(t.estimated_hours for t in completed_tasks)
        completed_act = sum(t.actual_hours for t in completed_tasks)
        estimation_efficiency = (
            round((completed_est / completed_act) * 100, 1)
            if completed_act > 0
            else 0.0
        )
        avg_completion_hours = (
            round(completed_act / len(completed_tasks), 2)
            if completed_tasks
            else 0.0
        )

        # Productivity score (0-100): blends completion rate, on-time ratio, and efficiency
        on_time_ratio = (
            max(0.0, (active_denominator - overdue_count) / active_denominator) * 100
            if active_denominator > 0
            else 0.0
        )
        capped_efficiency = min(estimation_efficiency, 100.0) if completed_tasks else 0.0
        productivity_score = round(
            0.5 * completion_rate + 0.3 * on_time_ratio + 0.2 * capped_efficiency, 1
        )

        return {
            "total_tasks": total,
            "completed_tasks": completed,
            "in_progress_tasks": in_progress,
            "pending_tasks": pending,
            "cancelled_tasks": cancelled,
            "completion_rate_pct": completion_rate,
            "overdue_tasks": overdue_count,
            "total_estimated_hours": total_estimated,
            "total_actual_hours": total_actual,
            "estimation_efficiency_pct": estimation_efficiency,
            "avg_completion_hours": avg_completion_hours,
            "productivity_score": productivity_score,
        }

    def category_breakdown(self) -> Dict[str, Dict[str, Any]]:
        """Aggregate task counts, completion rates, and hours per category."""
        grouped: Dict[str, List[Task]] = defaultdict(list)
        for task in self.tasks:
            grouped[task.category].append(task)

        result: Dict[str, Dict[str, Any]] = {}
        for category in sorted(grouped):
            items = grouped[category]
            completed = sum(1 for t in items if t.status == "Completed")
            active = sum(1 for t in items if t.status != "Cancelled")
            est_hours = round(sum(t.estimated_hours for t in items), 2)
            act_hours = round(sum(t.actual_hours for t in items), 2)
            rate = round((completed / active) * 100, 1) if active > 0 else 0.0
            result[category] = {
                "total": len(items),
                "completed": completed,
                "completion_rate_pct": rate,
                "estimated_hours": est_hours,
                "actual_hours": act_hours,
            }
        return result

    def priority_distribution(self) -> Dict[str, Dict[str, int]]:
        """Return status counts grouped by priority level."""
        dist: Dict[str, Dict[str, int]] = {
            priority: {status: 0 for status in VALID_STATUSES}
            for priority in VALID_PRIORITIES
        }
        for task in self.tasks:
            dist[task.priority][task.status] += 1
        return dist

    def daily_completion_trend(self) -> List[Dict[str, Any]]:
        """Group completed tasks and hours logged chronologically by date."""
        by_day: Dict[str, Dict[str, Any]] = defaultdict(
            lambda: {"completed_count": 0, "actual_hours": 0.0}
        )
        for task in self.tasks:
            if task.status == "Completed" and task.completed_at:
                day = task.completed_at[:10]
                by_day[day]["completed_count"] += 1
                by_day[day]["actual_hours"] = round(
                    by_day[day]["actual_hours"] + task.actual_hours, 2
                )

        return [
            {
                "date": day,
                "completed_count": by_day[day]["completed_count"],
                "actual_hours": by_day[day]["actual_hours"],
            }
            for day in sorted(by_day)
        ]

    def generate_report(self, reference_date: Optional[date] = None) -> str:
        """Render a human-readable productivity analytics report."""
        metrics = self.summary_metrics(reference_date=reference_date)
        categories = self.category_breakdown()
        trend = self.daily_completion_trend()

        lines = [
            "=== Productivity Management Analytics Report ===",
            f"Total Tasks          : {metrics['total_tasks']}",
            f"Completed            : {metrics['completed_tasks']}",
            f"In Progress          : {metrics['in_progress_tasks']}",
            f"Pending              : {metrics['pending_tasks']}",
            f"Cancelled            : {metrics['cancelled_tasks']}",
            f"Overdue              : {metrics['overdue_tasks']}",
            f"Completion Rate      : {metrics['completion_rate_pct']}%",
            f"Estimated Hours      : {metrics['total_estimated_hours']}h",
            f"Actual Hours Logged  : {metrics['total_actual_hours']}h",
            f"Estimation Efficiency: {metrics['estimation_efficiency_pct']}%",
            f"Avg Completion Time  : {metrics['avg_completion_hours']}h/task",
            f"Productivity Score   : {metrics['productivity_score']} / 100",
            "",
            "--- Category Breakdown ---",
        ]
        if not categories:
            lines.append("No tasks recorded yet.")
        else:
            for name, stats in categories.items():
                lines.append(
                    f"- {name:<15} | {stats['completed']}/{stats['total']} completed "
                    f"({stats['completion_rate_pct']}%) | "
                    f"Est: {stats['estimated_hours']}h | Act: {stats['actual_hours']}h"
                )

        lines.append("")
        lines.append("--- Daily Completion Trend ---")
        if not trend:
            lines.append("No completed tasks recorded yet.")
        else:
            for entry in trend:
                lines.append(
                    f"- {entry['date']} | {entry['completed_count']} task(s) | "
                    f"{entry['actual_hours']}h logged"
                )

        return "\n".join(lines)

    def save_summary_json(
        self,
        output_path: str | Path = DEFAULT_REPORT_PATH,
        reference_date: Optional[date] = None,
    ) -> Path:
        """Write computed metrics, category breakdown, and trends to JSON."""
        dest = Path(output_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "summary": self.summary_metrics(reference_date=reference_date),
            "categories": self.category_breakdown(),
            "priority_distribution": self.priority_distribution(),
            "daily_completion_trend": self.daily_completion_trend(),
        }
        dest.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        return dest

    def generate_charts(
        self,
        output_dir: str | Path = DEFAULT_CHARTS_DIR,
    ) -> List[Path]:
        """Generate PNG visualization charts and return their file paths."""
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        created_files: List[Path] = []
        created_files.append(self._plot_status_and_priority(out_dir / "status_and_priority.png"))
        created_files.append(self._plot_category_performance(out_dir / "category_performance.png"))
        created_files.append(self._plot_productivity_trend(out_dir / "productivity_trend.png"))
        return created_files

    def _plot_status_and_priority(self, path: Path) -> Path:
        """Create side-by-side status overview and priority stacked bar chart."""
        status_counts = Counter(t.status for t in self.tasks)
        priority_dist = self.priority_distribution()

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        fig.suptitle("Task Status & Priority Overview", fontsize=14, fontweight="bold")

        statuses = list(VALID_STATUSES)
        counts = [status_counts.get(s, 0) for s in statuses]
        status_colors = ["#F59E0B", "#3B82F6", "#10B981", "#9CA3AF"]
        bars = ax1.bar(statuses, counts, color=status_colors, edgecolor="#1F2937")
        ax1.set_title("Tasks by Status")
        ax1.set_ylabel("Number of Tasks")
        ax1.grid(axis="y", linestyle="--", alpha=0.4)
        for bar, value in zip(bars, counts):
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.1,
                str(value),
                ha="center",
                va="bottom",
                fontsize=9,
            )

        priorities = list(VALID_PRIORITIES)
        bottom = [0] * len(priorities)
        for status, color in zip(statuses, status_colors):
            vals = [priority_dist[p][status] for p in priorities]
            ax2.bar(priorities, vals, bottom=bottom, label=status, color=color, edgecolor="#1F2937")
            bottom = [b + v for b, v in zip(bottom, vals)]

        ax2.set_title("Priority Distribution by Status")
        ax2.set_ylabel("Number of Tasks")
        ax2.legend(loc="upper right", fontsize=8)
        ax2.grid(axis="y", linestyle="--", alpha=0.4)

        fig.tight_layout()
        fig.savefig(path, dpi=150)
        plt.close(fig)
        return path

    def _plot_category_performance(self, path: Path) -> Path:
        """Create category completion rate and hours comparison charts."""
        categories = self.category_breakdown()
        names = list(categories.keys()) or ["No Data"]
        est_hours = [categories[c]["estimated_hours"] for c in categories] or [0]
        act_hours = [categories[c]["actual_hours"] for c in categories] or [0]
        rates = [categories[c]["completion_rate_pct"] for c in categories] or [0]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        fig.suptitle("Category Workload & Completion Rate", fontsize=14, fontweight="bold")

        x = range(len(names))
        width = 0.35
        ax1.bar([i - width / 2 for i in x], est_hours, width, label="Estimated Hours", color="#6366F1")
        ax1.bar([i + width / 2 for i in x], act_hours, width, label="Actual Hours", color="#14B8A6")
        ax1.set_xticks(list(x))
        ax1.set_xticklabels(names, rotation=20, ha="right")
        ax1.set_ylabel("Hours")
        ax1.set_title("Estimated vs Actual Hours by Category")
        ax1.legend()
        ax1.grid(axis="y", linestyle="--", alpha=0.4)

        bars = ax2.barh(names, rates, color="#0EA5E9", edgecolor="#0F172A")
        ax2.set_xlim(0, 110)
        ax2.set_xlabel("Completion Rate (%)")
        ax2.set_title("Completion Rate by Category")
        ax2.grid(axis="x", linestyle="--", alpha=0.4)
        for bar, rate in zip(bars, rates):
            ax2.text(
                rate + 1.5,
                bar.get_y() + bar.get_height() / 2,
                f"{rate}%",
                va="center",
                fontsize=9,
            )

        fig.tight_layout()
        fig.savefig(path, dpi=150)
        plt.close(fig)
        return path

    def _plot_productivity_trend(self, path: Path) -> Path:
        """Create daily task completion count and logged hours trend chart."""
        trend = self.daily_completion_trend()
        dates = [item["date"] for item in trend] or [date.today().isoformat()]
        counts = [item["completed_count"] for item in trend] or [0]
        hours = [item["actual_hours"] for item in trend] or [0.0]

        fig, ax1 = plt.subplots(figsize=(10, 5))
        fig.suptitle("Daily Productivity & Completion Trend", fontsize=14, fontweight="bold")

        ax1.bar(dates, hours, color="#93C5FD", alpha=0.8, label="Hours Logged")
        ax1.set_ylabel("Hours Logged", color="#1D4ED8")
        ax1.tick_params(axis="x", rotation=25)
        ax1.grid(axis="y", linestyle="--", alpha=0.4)

        ax2 = ax1.twinx()
        ax2.plot(
            dates,
            counts,
            color="#059669",
            marker="o",
            linewidth=2.5,
            label="Tasks Completed",
        )
        ax2.set_ylabel("Tasks Completed", color="#059669")
        ax2.set_ylim(0, max(counts) + 1)

        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")

        fig.tight_layout()
        fig.savefig(path, dpi=150)
        plt.close(fig)
        return path


def run_analytics_pipeline(
    storage_path: str | Path = DEFAULT_DATA_PATH,
    charts_dir: str | Path = DEFAULT_CHARTS_DIR,
    report_path: str | Path = DEFAULT_REPORT_PATH,
    seed_if_empty: bool = True,
) -> Dict[str, Any]:
    """Ensure sample data exists, compute analytics, save summary JSON and charts."""
    manager = TaskManager(storage_path=storage_path)
    if seed_if_empty and not manager.list_tasks():
        manager = generate_sample_dataset(storage_path=storage_path)

    analytics = ProductivityAnalytics(manager)
    report_text = analytics.generate_report()
    summary_file = analytics.save_summary_json(output_path=report_path)
    chart_files = analytics.generate_charts(output_dir=charts_dir)
    return {
        "report": report_text,
        "summary_file": str(summary_file),
        "charts": [str(p) for p in chart_files],
        "task_count": len(manager.list_tasks()),
    }


if __name__ == "__main__":
    result = run_analytics_pipeline()
    print(result["report"])
    print("\nSaved analytics summary:", result["summary_file"])
    print("Generated charts:")
    for chart in result["charts"]:
        print(f" - {chart}")
