from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class PythonSymbols:
    functions: list[str] = field(default_factory=list)
    classes: list[str] = field(default_factory=list)
    imports: list[str] = field(default_factory=list)
    parse_error: str | None = None


@dataclass(frozen=True)
class FileRecord:
    relative_path: str
    absolute_path: Path
    suffix: str
    kind: str
    content: str
    symbols: PythonSymbols = field(default_factory=PythonSymbols)


@dataclass(frozen=True)
class RepositorySnapshot:
    root: Path
    files: list[FileRecord]

    def get_file(self, relative_path: str) -> FileRecord | None:
        normalized = relative_path.replace("\\", "/")
        for record in self.files:
            if record.relative_path == normalized:
                return record
        return None


@dataclass(frozen=True)
class RepositorySummary:
    total_files: int
    kind_counts: dict[str, int]
    entry_points: list[str]
    test_files: list[str]
    top_level_directories: list[str]

    def to_markdown(self) -> str:
        kind_lines = [f"  - {kind}: {count}" for kind, count in sorted(self.kind_counts.items())]
        entry_points = ", ".join(self.entry_points) if self.entry_points else "None detected"
        test_files = ", ".join(self.test_files) if self.test_files else "None detected"
        top_level_directories = ", ".join(self.top_level_directories) if self.top_level_directories else "None detected"
        return "\n".join(
            [
                "## Repository Summary",
                "",
                f"- Total files: {self.total_files}",
                "- File kinds:",
                *kind_lines,
                f"- Entry points: {entry_points}",
                f"- Test files: {test_files}",
                f"- Top-level directories: {top_level_directories}",
            ]
        )


@dataclass(frozen=True)
class ContextChunk:
    relative_path: str
    kind: str
    content: str
    start_line: int
    end_line: int
    symbol_name: str | None = None


@dataclass(frozen=True)
class SearchResult:
    chunk: ContextChunk
    score: float


@dataclass(frozen=True)
class TracebackFrame:
    file_path: str
    line_number: int
    function_name: str
    code_line: str = ""


@dataclass(frozen=True)
class ParsedTraceback:
    exception_type: str
    message: str
    frames: list[TracebackFrame]


@dataclass(frozen=True)
class RankedChunk:
    chunk: ContextChunk
    score: float
    reasons: list[str]
