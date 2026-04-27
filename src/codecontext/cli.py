from __future__ import annotations

import argparse
from pathlib import Path

from codecontext.chunker import chunk_repository
from codecontext.debugger import parse_traceback, rank_related_chunks
from codecontext.retriever import LexicalRetriever
from codecontext.scanner import RepositoryScanner
from codecontext.summarizer import summarize_repository


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "summary":
        return _summary(args.repo)
    if args.command == "search":
        return _search(args.repo, args.query, args.top_k)
    if args.command == "debug":
        return _debug(args.repo, args.traceback_file, args.top_k)

    parser.print_help()
    return 1


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="codecontext")
    subparsers = parser.add_subparsers(dest="command")

    summary = subparsers.add_parser("summary", help="Print a repository summary.")
    summary.add_argument("repo", type=Path)

    search = subparsers.add_parser("search", help="Search repository context chunks.")
    search.add_argument("repo", type=Path)
    search.add_argument("query")
    search.add_argument("--top-k", type=int, default=5)

    debug = subparsers.add_parser("debug", help="Rank code chunks related to a Python traceback.")
    debug.add_argument("repo", type=Path)
    debug.add_argument("traceback_file", type=Path)
    debug.add_argument("--top-k", type=int, default=5)

    return parser


def _summary(repo: Path) -> int:
    snapshot = RepositoryScanner().scan(repo)
    print(summarize_repository(snapshot).to_markdown())
    return 0


def _search(repo: Path, query: str, top_k: int) -> int:
    snapshot = RepositoryScanner().scan(repo)
    chunks = chunk_repository(snapshot)
    results = LexicalRetriever(chunks).search(query, top_k=top_k)

    for result in results:
        chunk = result.chunk
        symbol = f" {chunk.symbol_name}" if chunk.symbol_name else ""
        print(f"{chunk.relative_path}:{chunk.start_line}{symbol} score={result.score:g}")
        print(_preview(chunk.content))
    return 0


def _debug(repo: Path, traceback_file: Path, top_k: int) -> int:
    traceback_text = traceback_file.read_text(encoding="utf-8")
    parsed = parse_traceback(traceback_text)
    snapshot = RepositoryScanner().scan(repo)
    chunks = chunk_repository(snapshot)
    results = rank_related_chunks(parsed, chunks, top_k=top_k)

    print(f"{parsed.exception_type}: {parsed.message}".strip())
    for result in results:
        chunk = result.chunk
        reasons = ", ".join(result.reasons)
        symbol = f" {chunk.symbol_name}" if chunk.symbol_name else ""
        print(f"{chunk.relative_path}:{chunk.start_line}{symbol} score={result.score:g}")
        print(f"reasons: {reasons}")
        print(_preview(chunk.content))
    return 0


def _preview(content: str, max_lines: int = 3) -> str:
    lines = content.strip().splitlines()[:max_lines]
    return "\n".join(f"  {line}" for line in lines)


if __name__ == "__main__":
    raise SystemExit(main())
