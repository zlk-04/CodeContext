# CodeContext Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a first usable version of CodeContext, a Python repository understanding assistant that can scan a project, extract code structure, retrieve relevant context, and support later LLM-based debugging workflows.

**Architecture:** Start with a small, dependency-light core package under `src/codecontext/`. The first milestone uses only Python standard library modules for repository scanning, metadata extraction, and summaries. Later milestones add retrieval, LLM adapters, debugging workflows, and a Streamlit demo on top of that stable core.

**Tech Stack:** Python, `pathlib`, `ast`, `pytest`, optional later `faiss`/`chromadb`, optional later OpenAI-compatible API clients, optional later Streamlit.

---

## File Structure

- `src/codecontext/__init__.py`: package exports.
- `src/codecontext/models.py`: shared dataclasses such as file records, code symbols, repository summaries, and text chunks.
- `src/codecontext/scanner.py`: repository scanning, file filtering, text reading, and Python symbol extraction.
- `src/codecontext/summarizer.py`: deterministic repository summary generation.
- `src/codecontext/chunker.py`: chunking logic for code and docs.
- `src/codecontext/retriever.py`: lexical/vector retrieval abstraction.
- `src/codecontext/debugger.py`: later traceback parsing and related-file ranking.
- `src/codecontext/cli.py`: later command-line entry point.
- `tests/test_scanner.py`: scanner tests with temporary repositories.
- `tests/test_summarizer.py`: summary tests.

## Task 1: Repository Scanner

**Files:**
- Create: `src/codecontext/__init__.py`
- Create: `src/codecontext/models.py`
- Create: `src/codecontext/scanner.py`
- Create: `tests/test_scanner.py`

- [ ] **Step 1: Write failing tests for scanning a small repository**

Test a temporary repository containing Python, Markdown, YAML, ignored cache folders, and a binary-like file. Verify supported files are included, ignored folders are skipped, relative paths are stable, and Python functions/classes/imports are extracted.

- [ ] **Step 2: Run scanner tests and confirm failure**

Run: `pytest tests/test_scanner.py -q`

Expected: fail because the `codecontext` package does not exist yet.

- [ ] **Step 3: Implement scanner dataclasses and logic**

Implement `RepositoryScanner.scan(path)` returning a `RepositorySnapshot` with file records and extracted Python symbols. Keep the first version deterministic and standard-library only.

- [ ] **Step 4: Run scanner tests and confirm pass**

Run: `pytest tests/test_scanner.py -q`

Expected: pass.

## Task 2: Repository Summary

**Files:**
- Create: `src/codecontext/summarizer.py`
- Create: `tests/test_summarizer.py`
- Modify: `src/codecontext/__init__.py`

- [ ] **Step 1: Write failing tests for summary generation**

Verify the summary reports total files, language/config/doc counts, likely entry points, test files, and top-level directories.

- [ ] **Step 2: Run summary tests and confirm failure**

Run: `pytest tests/test_summarizer.py -q`

Expected: fail because summarizer is not implemented.

- [ ] **Step 3: Implement deterministic summary generation**

Implement `summarize_repository(snapshot)` that returns a structured summary object and a Markdown renderer.

- [ ] **Step 4: Run scanner and summary tests**

Run: `pytest tests/test_scanner.py tests/test_summarizer.py -q`

Expected: pass.

## Task 3: Chunking for Retrieval

**Files:**
- Create: `src/codecontext/chunker.py`
- Create: `tests/test_chunker.py`

- [ ] **Step 1: Write tests for chunking Python symbols and text files**
- [ ] **Step 2: Implement chunk objects with file path, symbol name, line range, and content**
- [ ] **Step 3: Verify chunking tests pass**

## Task 4: Lightweight Retrieval

**Files:**
- Create: `src/codecontext/retriever.py`
- Create: `tests/test_retriever.py`

- [ ] **Step 1: Write tests for lexical retrieval over chunks**
- [ ] **Step 2: Implement dependency-free lexical scoring as the baseline**
- [ ] **Step 3: Verify retrieval tests pass**

## Task 5: Traceback-Aware Debugging

**Files:**
- Create: `src/codecontext/debugger.py`
- Create: `tests/test_debugger.py`

- [ ] **Step 1: Write tests for parsing Python tracebacks**
- [ ] **Step 2: Implement traceback parser and related-file ranking**
- [ ] **Step 3: Verify debugger tests pass**

## Task 6: CLI Demo

**Files:**
- Create: `src/codecontext/cli.py`
- Create: `tests/test_cli.py`

- [ ] **Step 1: Write tests for summary and search CLI commands**
- [ ] **Step 2: Implement CLI using `argparse`**
- [ ] **Step 3: Verify CLI tests pass**

## Task 7: Resume and Interview Materials

**Files:**
- Create: `docs/codecontext-resume.md`

- [ ] **Step 1: Write project summary for resume**
- [ ] **Step 2: Write interview explanation for background, design, innovation, and limitations**
- [ ] **Step 3: Add a short demo script for recording a project video**

## Verification

Run after each milestone:

```powershell
pytest
```

For the first milestone, no network or external model API is required.
