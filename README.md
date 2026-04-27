# CodeContext

CodeContext is a repository-aware coding assistant prototype for small and medium Python projects.

The project started from a practical problem: when reproducing deep learning repositories, many errors are not caused by one isolated code snippet. They often involve training scripts, configs, paths, dependency versions, model weights, and helper functions. General chat-based AI tools can explain pasted code, but they usually lack repository-level context.

CodeContext builds the foundation for a more grounded assistant:

- scan a Python repository
- extract files, functions, classes, and imports
- generate a deterministic repository summary
- split code and docs into retrievable context chunks
- retrieve relevant snippets with a dependency-free lexical baseline

## Project Structure

```text
codecontext-project/
  src/codecontext/   # Core package
  tests/             # Pytest tests
  docs/              # Design and implementation notes
  pyproject.toml     # Package metadata
  pytest.ini         # Test configuration
```

## Run Tests

```powershell
pytest
```

## Install Locally

```powershell
pip install -e .[dev]
```

After installation, the `codecontext` command is available in your terminal.

## CLI Demo

Print a repository summary:

```powershell
codecontext summary examples/demo_repo
```

Search repository context:

```powershell
codecontext search examples/demo_repo "dataset path"
```

Rank code chunks related to a traceback:

```powershell
codecontext debug examples/demo_repo examples/demo_traceback.txt
```

Expected debug output includes the exception and related `src/pipeline.py` chunks:

```text
ValueError: invalid dataset path: ./missing-dataset
src/pipeline.py:11 main score=9
reasons: appears in traceback, matches traceback function, matches error terms
src/pipeline.py:4 load_dataset score=6
```

## Current Status

The current milestone implements the local, standard-library foundation. Later milestones will add traceback-aware debugging, CLI commands, and optional LLM/RAG integration.
