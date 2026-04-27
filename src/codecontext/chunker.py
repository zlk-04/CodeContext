from __future__ import annotations

import ast

from codecontext.models import ContextChunk, FileRecord, RepositorySnapshot


def chunk_repository(snapshot: RepositorySnapshot) -> list[ContextChunk]:
    chunks: list[ContextChunk] = []
    for record in snapshot.files:
        if record.kind == "python" and record.symbols.parse_error is None:
            chunks.extend(_chunk_python_file(record))
        else:
            chunks.append(_chunk_text_file(record))
    return chunks


def _chunk_python_file(record: FileRecord) -> list[ContextChunk]:
    tree = ast.parse(record.content)
    lines = record.content.splitlines()
    chunks: list[ContextChunk] = []

    for node in ast.iter_child_nodes(tree):
        if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        start_line = node.lineno
        end_line = getattr(node, "end_lineno", node.lineno)
        content = "\n".join(lines[start_line - 1 : end_line])
        chunks.append(
            ContextChunk(
                relative_path=record.relative_path,
                kind="python_symbol",
                content=content,
                start_line=start_line,
                end_line=end_line,
                symbol_name=node.name,
            )
        )

    if chunks:
        return chunks
    return [_chunk_text_file(record)]


def _chunk_text_file(record: FileRecord) -> ContextChunk:
    line_count = max(1, len(record.content.splitlines()))
    return ContextChunk(
        relative_path=record.relative_path,
        kind="text",
        content=record.content,
        start_line=1,
        end_line=line_count,
    )
