"""Interactive and CLI entry point for the Productivity Management System."""

from __future__ import annotations

import argparse
from typing import List, Optional

from analytics import (
    DEFAULT_CHARTS_DIR,
    DEFAULT_REPORT_PATH,
    ProductivityAnalytics,
    generate_sample_dataset,
    run_analytics_pipeline,
)
from task_manager import (
    DEFAULT_DATA_PATH,
    VALID_PRIORITIES,
    VALID_STATUSES,
    Task,
    TaskManager,
)


def format_task_table(tasks: List[Task]) -> str:
    """Render tasks as a clean aligned text table."""
    if not tasks:
        return "No matching tasks found."

    header = (
        f"{'ID':<10} {'Title':<34} {'Category':<14} "
        f"{'Priority':<9} {'Status':<12} {'Due Date':<11} {'Est/Act':<10}"
    )
    divider = "-" * len(header)
    rows = [header, divider]
    for t in tasks:
        title = t.title if len(t.title) <= 32 else t.title[:29] + "..."
        due = t.due_date or "-"
        hours = f"{t.estimated_hours:.1f}/{t.actual_hours:.1f}h"
        rows.append(
            f"{t.id:<10} {title:<34} {t.category:<14} "
            f"{t.priority:<9} {t.status:<12} {due:<11} {hours:<10}"
        )
    return "\n".join(rows)


def _prompt_choice(label: str, options: tuple[str, ...], default: str) -> str:
    """Prompt the user to pick one of the allowed options."""
    opts_display = "/".join(options)
    raw = input(f"{label} ({opts_display}) [{default}]: ").strip()
    if not raw:
        return default
    for opt in options:
        if raw.lower() == opt.lower():
            return opt
    raise ValueError(f"Invalid selection {raw!r}. Expected one of {options}.")


def interactive_menu(manager: TaskManager) -> None:
    """Run the interactive terminal menu for managing tasks and analytics."""
    menu = """
=== Productivity Management System ===
1. List all tasks
2. Add a new task
3. Update task status / details
4. Complete a task
5. Delete a task
6. Search or filter tasks
7. View overdue tasks
8. View productivity analytics report
9. Generate analytics charts & summary JSON
10. Load sample demo dataset (overwrites current tasks)
0. Exit
"""
    while True:
        print(menu)
        choice = input("Select an option: ").strip()

        try:
            if choice == "1":
                print("\n" + format_task_table(manager.list_tasks()))
            elif choice == "2":
                title = input("Title: ").strip()
                description = input("Description (optional): ").strip()
                category = input("Category [General]: ").strip() or "General"
                priority = _prompt_choice("Priority", VALID_PRIORITIES, "Medium")
                due_date = input("Due date YYYY-MM-DD (optional): ").strip() or None
                est_raw = input("Estimated hours [1.0]: ").strip()
                est = float(est_raw) if est_raw else 1.0
                tags_raw = input("Tags (comma-separated, optional): ").strip()
                tags = [t.strip() for t in tags_raw.split(",") if t.strip()]
                task = manager.add_task(
                    title=title,
                    description=description,
                    category=category,
                    priority=priority,
                    due_date=due_date,
                    estimated_hours=est,
                    tags=tags,
                )
                print(f"Added task [{task.id}] {task.title}")
            elif choice == "3":
                task_id = input("Task ID to update: ").strip()
                task = manager.get_task(task_id)
                print(f"Updating [{task.id}] {task.title} (leave blank to keep current)")
                updates = {}
                new_title = input(f"Title [{task.title}]: ").strip()
                if new_title:
                    updates["title"] = new_title
                new_cat = input(f"Category [{task.category}]: ").strip()
                if new_cat:
                    updates["category"] = new_cat
                new_pri = input(f"Priority {VALID_PRIORITIES} [{task.priority}]: ").strip()
                if new_pri:
                    updates["priority"] = new_pri
                new_status = input(f"Status {VALID_STATUSES} [{task.status}]: ").strip()
                if new_status:
                    updates["status"] = new_status
                new_due = input(f"Due date [{task.due_date or 'none'}]: ").strip()
                if new_due:
                    updates["due_date"] = new_due
                updated = manager.update_task(task_id, **updates)
                print(f"Updated [{updated.id}] -> status={updated.status}")
            elif choice == "4":
                task_id = input("Task ID to mark completed: ").strip()
                hrs_raw = input("Actual hours spent (blank = use existing/estimate): ").strip()
                hrs = float(hrs_raw) if hrs_raw else None
                completed = manager.complete_task(task_id, actual_hours=hrs)
                print(f"Completed [{completed.id}] {completed.title} ({completed.actual_hours}h)")
            elif choice == "5":
                task_id = input("Task ID to delete: ").strip()
                removed = manager.delete_task(task_id)
                print(f"Deleted [{removed.id}] {removed.title}")
            elif choice == "6":
                status = input(f"Filter status {VALID_STATUSES} (optional): ").strip() or None
                priority = input(f"Filter priority {VALID_PRIORITIES} (optional): ").strip() or None
                category = input("Filter category (optional): ").strip() or None
                search = input("Keyword search (optional): ").strip() or None
                matches = manager.list_tasks(
                    status=status, priority=priority, category=category, search=search
                )
                print("\n" + format_task_table(matches))
            elif choice == "7":
                overdue = manager.get_overdue_tasks()
                print("\n" + format_task_table(overdue))
            elif choice == "8":
                analytics = ProductivityAnalytics(manager)
                print("\n" + analytics.generate_report())
            elif choice == "9":
                analytics = ProductivityAnalytics(manager)
                summary = analytics.save_summary_json(DEFAULT_REPORT_PATH)
                charts = analytics.generate_charts(DEFAULT_CHARTS_DIR)
                print(f"Saved summary JSON: {summary}")
                for chart in charts:
                    print(f"Generated chart: {chart}")
            elif choice == "10":
                generate_sample_dataset(manager.storage_path, overwrite=True)
                manager.load()
                print(f"Loaded {len(manager.list_tasks())} sample tasks.")
            elif choice == "0":
                print("Goodbye!")
                break
            else:
                print("Invalid option. Please choose 0-10.")
        except (ValueError, KeyError) as exc:
            print(f"Error: {exc}")


def build_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser for non-interactive and interactive workflows."""
    parser = argparse.ArgumentParser(
        description="Modular Python Productivity Management System"
    )
    parser.add_argument(
        "--data-file",
        default=str(DEFAULT_DATA_PATH),
        help="Path to the JSON task storage file.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all stored tasks and exit.",
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="Print the productivity analytics report and exit.",
    )
    parser.add_argument(
        "--charts",
        action="store_true",
        help="Generate analytics charts and summary JSON (seeding sample data if empty).",
    )
    parser.add_argument(
        "--seed",
        action="store_true",
        help="Populate sample dataset (overwrites existing tasks in --data-file).",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)
    manager = TaskManager(storage_path=args.data_file)

    if args.seed:
        generate_sample_dataset(storage_path=args.data_file, overwrite=True)
        manager.load()
        print(f"Seeded {len(manager.list_tasks())} sample tasks into {args.data_file}.")

    if args.list:
        print(format_task_table(manager.list_tasks()))
        return 0

    if args.report:
        print(ProductivityAnalytics(manager).generate_report())
        return 0

    if args.charts:
        outcome = run_analytics_pipeline(storage_path=args.data_file)
        print(outcome["report"])
        print(f"\nSummary JSON: {outcome['summary_file']}")
        for chart in outcome["charts"]:
            print(f"Chart generated: {chart}")
        return 0

    if not args.seed:
        interactive_menu(manager)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
