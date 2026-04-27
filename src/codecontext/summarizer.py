from __future__ import annotations

from collections import Counter

from codecontext.models import RepositorySnapshot, RepositorySummary


ENTRY_POINT_NAMES = {"app.py", "main.py", "predict.py", "train.py", "cli.py"}


def summarize_repository(snapshot: RepositorySnapshot) -> RepositorySummary:
    kind_counts = Counter(record.kind for record in snapshot.files)
    entry_points = sorted(record.relative_path for record in snapshot.files if _is_entry_point(record.relative_path))
    test_files = sorted(record.relative_path for record in snapshot.files if _is_test_file(record.relative_path))
    top_level_directories = sorted(
        {record.relative_path.split("/", 1)[0] for record in snapshot.files if "/" in record.relative_path}
    )

    return RepositorySummary(
        total_files=len(snapshot.files),
        kind_counts=dict(sorted(kind_counts.items())),
        entry_points=entry_points,
        test_files=test_files,
        top_level_directories=top_level_directories,
    )


def _is_entry_point(relative_path: str) -> bool:
    name = relative_path.rsplit("/", 1)[-1]
    return name in ENTRY_POINT_NAMES


def _is_test_file(relative_path: str) -> bool:
    name = relative_path.rsplit("/", 1)[-1]
    return relative_path.startswith("tests/") or name.startswith("test_") or name.endswith("_test.py")
