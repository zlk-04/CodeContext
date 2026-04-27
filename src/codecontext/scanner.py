from __future__ import annotations

import ast
from pathlib import Path

from codecontext.models import FileRecord, PythonSymbols, RepositorySnapshot


class RepositoryScanner:
    """Scan small Python repositories into deterministic file records."""

    SUPPORTED_SUFFIXES = {".py", ".md", ".yaml", ".yml", ".json", ".toml", ".txt"}
    IGNORED_DIRS = {
        ".git",
        ".idea",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        ".venv",
        "__pycache__",
        "build",
        "dist",
        "runs",
    }

    def scan(self, root: str | Path) -> RepositorySnapshot:
        resolved_root = Path(root).resolve()
        records: list[FileRecord] = []

        for path in sorted(resolved_root.rglob("*")):
            if not path.is_file():
                continue
            if self._is_ignored(path, resolved_root):
                continue
            if path.suffix.lower() not in self.SUPPORTED_SUFFIXES:
                continue

            content = path.read_text(encoding="utf-8", errors="replace")
            relative_path = path.relative_to(resolved_root).as_posix()
            kind = self._kind_for(path)
            symbols = self._extract_python_symbols(content) if kind == "python" else PythonSymbols()
            records.append(
                FileRecord(
                    relative_path=relative_path,
                    absolute_path=path.resolve(),
                    suffix=path.suffix.lower(),
                    kind=kind,
                    content=content,
                    symbols=symbols,
                )
            )

        return RepositorySnapshot(root=resolved_root, files=records)

    def _is_ignored(self, path: Path, root: Path) -> bool:
        return any(part in self.IGNORED_DIRS for part in path.relative_to(root).parts[:-1])

    def _kind_for(self, path: Path) -> str:
        suffix = path.suffix.lower()
        if suffix == ".py":
            return "python"
        if suffix == ".md":
            return "documentation"
        if suffix in {".yaml", ".yml", ".json", ".toml"}:
            return "config"
        return "text"

    def _extract_python_symbols(self, content: str) -> PythonSymbols:
        try:
            tree = ast.parse(content)
        except SyntaxError as exc:
            return PythonSymbols(parse_error=str(exc))

        functions: list[str] = []
        classes: list[str] = []
        imports: list[str] = []

        for node in ast.iter_child_nodes(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.append(node.name)
            elif isinstance(node, ast.ClassDef):
                classes.append(node.name)
            elif isinstance(node, ast.Import):
                imports.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.extend(f"{node.module}.{alias.name}" for alias in node.names)

        return PythonSymbols(functions=functions, classes=classes, imports=imports)
