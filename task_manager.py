"""Core task management module with JSON persistence and validation."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date, datetime
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import uuid

VALID_PRIORITIES = ("Low", "Medium", "High", "Critical")
VALID_STATUSES = ("Pending", "In Progress", "Completed", "Cancelled")
DEFAULT_DATA_PATH = Path("data") / "tasks.json"


def _parse_iso_date(value: str, field_name: str = "due_date") -> str:
    """Validate and normalize an ISO-8601 date string (YYYY-MM-DD)."""
    try:
        parsed = date.fromisoformat(value.strip())
    except (ValueError, AttributeError) as exc:
        raise ValueError(
            f"{field_name} must be a valid ISO date (YYYY-MM-DD), got {value!r}."
        ) from exc
    return parsed.isoformat()


def _parse_iso_datetime(value: str, field_name: str) -> str:
    """Validate an ISO-8601 datetime string."""
    try:
        datetime.fromisoformat(value.strip())
    except (ValueError, AttributeError) as exc:
        raise ValueError(
            f"{field_name} must be a valid ISO datetime, got {value!r}."
        ) from exc
    return value.strip()


@dataclass
class Task:
    """Represents a single trackable productivity task."""

    title: str
    category: str = "General"
    priority: str = "Medium"
    status: str = "Pending"
    description: str = ""
    due_date: Optional[str] = None
    estimated_hours: float = 1.0
    actual_hours: float = 0.0
    tags: List[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    created_at: str = field(
        default_factory=lambda: datetime.now().replace(microsecond=0).isoformat()
    )
    completed_at: Optional[str] = None

    def __post_init__(self) -> None:
        self.title = self.title.strip()
        if not self.title:
            raise ValueError("Task title cannot be empty.")

        self.category = self.category.strip() or "General"
        self.description = self.description.strip()

        if self.priority not in VALID_PRIORITIES:
            raise ValueError(
                f"Invalid priority {self.priority!r}. Must be one of {VALID_PRIORITIES}."
            )

        if self.status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid status {self.status!r}. Must be one of {VALID_STATUSES}."
            )

        if self.due_date is not None and self.due_date != "":
            self.due_date = _parse_iso_date(self.due_date, "due_date")
        else:
            self.due_date = None

        self.estimated_hours = float(self.estimated_hours)
        self.actual_hours = float(self.actual_hours)
        if self.estimated_hours < 0:
            raise ValueError("estimated_hours cannot be negative.")
        if self.actual_hours < 0:
            raise ValueError("actual_hours cannot be negative.")

        cleaned_tags = []
        seen = set()
        for tag in self.tags:
            normalized = str(tag).strip().lower()
            if normalized and normalized not in seen:
                seen.add(normalized)
                cleaned_tags.append(normalized)
        self.tags = cleaned_tags

        self.created_at = _parse_iso_datetime(self.created_at, "created_at")
        if self.completed_at is not None and self.completed_at != "":
            self.completed_at = _parse_iso_datetime(self.completed_at, "completed_at")
        else:
            self.completed_at = None

        if self.status == "Completed" and self.completed_at is None:
            self.completed_at = datetime.now().replace(microsecond=0).isoformat()

    def is_overdue(self, reference_date: Optional[date] = None) -> bool:
        """Return True if the task is open and past its due date."""
        if self.due_date is None or self.status in ("Completed", "Cancelled"):
            return False
        ref = reference_date or date.today()
        return date.fromisoformat(self.due_date) < ref

    def to_dict(self) -> Dict[str, Any]:
        """Serialize the task into a JSON-compatible dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "Task":
        """Reconstruct a validated Task from a dictionary."""
        return cls(
            id=payload["id"],
            title=payload["title"],
            description=payload.get("description", ""),
            category=payload.get("category", "General"),
            priority=payload.get("priority", "Medium"),
            status=payload.get("status", "Pending"),
            due_date=payload.get("due_date"),
            estimated_hours=payload.get("estimated_hours", 1.0),
            actual_hours=payload.get("actual_hours", 0.0),
            tags=payload.get("tags", []),
            created_at=payload.get(
                "created_at", datetime.now().replace(microsecond=0).isoformat()
            ),
            completed_at=payload.get("completed_at"),
        )


class TaskManager:
    """Manages task lifecycle operations and JSON storage."""

    def __init__(self, storage_path: str | Path = DEFAULT_DATA_PATH) -> None:
        self.storage_path = Path(storage_path)
        self._tasks: Dict[str, Task] = {}
        self.load()

    def load(self) -> None:
        """Load tasks from the JSON storage file if it exists."""
        if not self.storage_path.exists():
            self._tasks = {}
            return

        raw = self.storage_path.read_text(encoding="utf-8").strip()
        if not raw:
            self._tasks = {}
            return

        records = json.loads(raw)
        self._tasks = {}
        for item in records:
            task = Task.from_dict(item)
            self._tasks[task.id] = task

    def save(self) -> None:
        """Persist all tasks to the JSON storage file."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        payload = [task.to_dict() for task in self._tasks.values()]
        self.storage_path.write_text(
            json.dumps(payload, indent=2) + "\n", encoding="utf-8"
        )

    def add_task(
        self,
        title: str,
        category: str = "General",
        priority: str = "Medium",
        status: str = "Pending",
        description: str = "",
        due_date: Optional[str] = None,
        estimated_hours: float = 1.0,
        actual_hours: float = 0.0,
        tags: Optional[List[str]] = None,
        task_id: Optional[str] = None,
        created_at: Optional[str] = None,
        completed_at: Optional[str] = None,
    ) -> Task:
        """Create, store, and persist a new task."""
        kwargs: Dict[str, Any] = {
            "title": title,
            "category": category,
            "priority": priority,
            "status": status,
            "description": description,
            "due_date": due_date,
            "estimated_hours": estimated_hours,
            "actual_hours": actual_hours,
            "tags": tags or [],
        }
        if task_id is not None:
            if task_id in self._tasks:
                raise ValueError(f"Task with id {task_id!r} already exists.")
            kwargs["id"] = task_id
        if created_at is not None:
            kwargs["created_at"] = created_at
        if completed_at is not None:
            kwargs["completed_at"] = completed_at

        task = Task(**kwargs)
        self._tasks[task.id] = task
        self.save()
        return task

    def get_task(self, task_id: str) -> Task:
        """Retrieve a task by ID or raise KeyError."""
        if task_id not in self._tasks:
            raise KeyError(f"Task {task_id!r} not found.")
        return self._tasks[task_id]

    def update_task(self, task_id: str, **updates: Any) -> Task:
        """Update fields on an existing task and persist changes."""
        existing = self.get_task(task_id)
        data = existing.to_dict()
        allowed_fields = {
            "title",
            "description",
            "category",
            "priority",
            "status",
            "due_date",
            "estimated_hours",
            "actual_hours",
            "tags",
            "completed_at",
        }
        unknown = set(updates.keys()) - allowed_fields
        if unknown:
            raise ValueError(f"Unsupported task update fields: {sorted(unknown)}")

        data.update(updates)
        if updates.get("status") in ("Pending", "In Progress", "Cancelled") and (
            "completed_at" not in updates
        ):
            data["completed_at"] = None

        updated = Task.from_dict(data)
        self._tasks[task_id] = updated
        self.save()
        return updated

    def start_task(self, task_id: str) -> Task:
        """Mark a task as In Progress."""
        return self.update_task(task_id, status="In Progress", completed_at=None)

    def complete_task(
        self,
        task_id: str,
        actual_hours: Optional[float] = None,
        completed_at: Optional[str] = None,
    ) -> Task:
        """Mark a task as Completed and optionally record actual hours spent."""
        task = self.get_task(task_id)
        hours = task.actual_hours if actual_hours is None else actual_hours
        if hours == 0.0 and actual_hours is None:
            hours = task.estimated_hours
        stamp = (
            completed_at
            if completed_at is not None
            else datetime.now().replace(microsecond=0).isoformat()
        )
        return self.update_task(
            task_id,
            status="Completed",
            actual_hours=hours,
            completed_at=stamp,
        )

    def delete_task(self, task_id: str) -> Task:
        """Delete a task by ID and persist changes."""
        removed = self.get_task(task_id)
        del self._tasks[task_id]
        self.save()
        return removed

    def list_tasks(
        self,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        category: Optional[str] = None,
        tag: Optional[str] = None,
        search: Optional[str] = None,
    ) -> List[Task]:
        """Return tasks filtered by optional criteria."""
        if status is not None and status not in VALID_STATUSES:
            raise ValueError(f"Invalid status filter {status!r}.")
        if priority is not None and priority not in VALID_PRIORITIES:
            raise ValueError(f"Invalid priority filter {priority!r}.")

        tasks = list(self._tasks.values())
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        if priority is not None:
            tasks = [t for t in tasks if t.priority == priority]
        if category is not None:
            cat_lower = category.strip().lower()
            tasks = [t for t in tasks if t.category.lower() == cat_lower]
        if tag is not None:
            tag_lower = tag.strip().lower()
            tasks = [t for t in tasks if tag_lower in t.tags]
        if search is not None:
            needle = search.strip().lower()
            tasks = [
                t
                for t in tasks
                if needle in t.title.lower() or needle in t.description.lower()
            ]
        return tasks

    def get_overdue_tasks(self, reference_date: Optional[date] = None) -> List[Task]:
        """Return all open tasks whose due date precedes reference_date."""
        ref = reference_date or date.today()
        return [task for task in self._tasks.values() if task.is_overdue(ref)]

    def clear_tasks(self) -> None:
        """Remove all tasks and persist an empty store."""
        self._tasks = {}
        self.save()
