from __future__ import annotations

import re
from collections import Counter

from codecontext.models import ContextChunk, SearchResult


TOKEN_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*|\d+")


class LexicalRetriever:
    """Dependency-free retrieval baseline for early CodeContext demos."""

    def __init__(self, chunks: list[ContextChunk]):
        self._chunks = chunks
        self._chunk_tokens = [Counter(_tokenize(_searchable_text(chunk))) for chunk in chunks]

    def search(self, query: str, top_k: int = 5) -> list[SearchResult]:
        query_terms = set(_tokenize(query))
        if not query_terms or top_k <= 0:
            return []

        results: list[SearchResult] = []
        for chunk, token_counts in zip(self._chunks, self._chunk_tokens):
            score = sum(token_counts[term] for term in query_terms)
            if score > 0:
                results.append(SearchResult(chunk=chunk, score=float(score)))

        results.sort(key=lambda result: (-result.score, result.chunk.relative_path, result.chunk.start_line))
        return results[:top_k]


def _searchable_text(chunk: ContextChunk) -> str:
    symbol = chunk.symbol_name or ""
    return f"{chunk.relative_path} {symbol} {chunk.content}"


def _tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    for raw_token in TOKEN_PATTERN.findall(text):
        token = raw_token.lower()
        tokens.append(token)
        if "_" in token:
            tokens.extend(part for part in token.split("_") if part)
    return tokens
