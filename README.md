# Productivity Management System

A modular Python CLI and analytics toolkit for tracking tasks, deadlines, estimated vs. actual effort, and visual productivity trends.

## Features

- **Task Lifecycle Management (`task_manager.py`)**: Create, update, start, complete, delete, search, and filter tasks with strict input validation and JSON persistence.
- **Productivity Analytics & Charts (`analytics.py`)**: Compute completion rates, overdue counts, estimation efficiency, category breakdowns, daily completion trends, and a composite productivity score, plus export high-resolution PNG charts via `matplotlib`.
- **Interactive & Scriptable CLI (`main.py`)**: Full interactive terminal menu alongside `--list`, `--report`, `--charts`, and `--seed` flags.
- **Automated Test Suite (`test_cases.py`)**: Comprehensive `unittest` coverage for validation, persistence, filtering, KPIs, and chart generation.

## Project Structure

```text
productivity-management-system/
├── main.py              # Interactive & argparse CLI entry point
├── task_manager.py      # Task model, validation, and JSON TaskManager
├── analytics.py         # KPI engine, sample dataset seeder, and PNG charts
├── test_cases.py        # Unit test suite
├── requirements.txt     # Python dependencies
├── data/
│   ├── tasks.json              # Persisted task dataset
│   └── analytics_summary.json  # Exported metrics JSON
└── charts/
    ├── status_and_priority.png
    ├── category_performance.png
    └── productivity_trend.png
```

## Setup

```bash
python -m pip install -r requirements.txt
```

## Usage

### Run the Test Suite

```bash
python test_cases.py
```

### Generate Sample Data & Analytics Charts

```bash
python analytics.py
```

This seeds `data/tasks.json` (if empty), prints the productivity report, writes `data/analytics_summary.json`, and generates three charts in `charts/`:
- `charts/status_and_priority.png`
- `charts/category_performance.png`
- `charts/productivity_trend.png`

### Run the CLI Application

Interactive mode:

```bash
python main.py
```

Non-interactive flags:

```bash
python main.py --seed --list
python main.py --report
python main.py --charts
```
