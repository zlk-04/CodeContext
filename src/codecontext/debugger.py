from __future__ import annotations

import re

from codecontext.models import ContextChunk, ParsedTraceback, RankedChunk, TracebackFrame


FRAME_PATTERN = re.compile(r'^\s*File "([^"]+)", line (\d+), in (.+)$')
EXCEPTION_PATTERN = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*):\s*(.*)$")
TOKEN_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*|\d+")


def parse_traceback(traceback_text: str) -> ParsedTraceback:
    frames: list[TracebackFrame] = []
    exception_type = ""
    message = ""
    pending_frame: TracebackFrame | None = None

    for raw_line in traceback_text.splitlines():
        frame_match = FRAME_PATTERN.match(raw_line)
        if frame_match:
            pending_frame = TracebackFrame(
                file_path=frame_match.group(1).replace("\\", "/"),
                line_number=int(frame_match.group(2)),
                function_name=frame_match.group(3).strip(),
            )
            frames.append(pending_frame)
            continue

        exception_match = EXCEPTION_PATTERN.match(raw_line.strip())
        if exception_match:
            exception_type = exception_match.group(1)
            message = exception_match.group(2)
            pending_frame = None
            continue

        if pending_frame and raw_line.startswith("    "):
            frames[-1] = TracebackFrame(
                file_path=pending_frame.file_path,
                line_number=pending_frame.line_number,
                function_name=pending_frame.function_name,
                code_line=raw_line.strip(),
            )
            pending_frame = frames[-1]

    return ParsedTraceback(exception_type=exception_type, message=message, frames=frames)


def rank_related_chunks(parsed: ParsedTraceback, chunks: list[ContextChunk], top_k: int = 5) -> list[RankedChunk]:
    traceback_paths = {frame.file_path for frame in parsed.frames}
    traceback_functions = {frame.function_name for frame in parsed.frames}
    traceback_code = " ".join(frame.code_line for frame in parsed.frames)
    error_terms = set(_tokenize(f"{parsed.exception_type} {parsed.message} {traceback_code}"))

    ranked: list[RankedChunk] = []
    for chunk in chunks:
        score = 0.0
        reasons: list[str] = []

        if chunk.relative_path in traceback_paths:
            score += 5.0
            reasons.append("appears in traceback")

        if chunk.symbol_name and chunk.symbol_name in traceback_functions:
            score += 3.0
            reasons.append("matches traceback function")

        chunk_terms = set(_tokenize(f"{chunk.relative_path} {chunk.symbol_name or ''} {chunk.content}"))
        if error_terms.intersection(chunk_terms):
            score += 1.0
            reasons.append("matches error terms")

        if score > 0:
            ranked.append(RankedChunk(chunk=chunk, score=score, reasons=reasons))

    ranked.sort(key=lambda result: (-result.score, result.chunk.relative_path, result.chunk.start_line))
    return ranked[:top_k]


def _tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_PATTERN.findall(text)]
