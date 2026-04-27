from pathlib import Path

from codecontext.chunker import chunk_repository
from codecontext.scanner import RepositoryScanner


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_chunker_creates_symbol_chunks_for_python_functions_and_classes(tmp_path):
    write_text(
        tmp_path / "pipeline.py",
        "class Pipeline:\n"
        "    def run(self):\n"
        "        return 'ok'\n"
        "\n"
        "def train(data):\n"
        "    return len(data)\n",
    )

    snapshot = RepositoryScanner().scan(tmp_path)
    chunks = chunk_repository(snapshot)

    symbols = {(chunk.relative_path, chunk.symbol_name, chunk.start_line, chunk.end_line) for chunk in chunks}
    assert ("pipeline.py", "Pipeline", 1, 3) in symbols
    assert ("pipeline.py", "train", 5, 6) in symbols

    train_chunk = next(chunk for chunk in chunks if chunk.symbol_name == "train")
    assert train_chunk.kind == "python_symbol"
    assert "def train" in train_chunk.content


def test_chunker_creates_text_chunks_for_documentation_and_config(tmp_path):
    write_text(tmp_path / "README.md", "# Demo\n\nRun `python train.py`.\n")
    write_text(tmp_path / "configs" / "train.yaml", "epochs: 10\nbatch: 4\n")

    snapshot = RepositoryScanner().scan(tmp_path)
    chunks = chunk_repository(snapshot)

    chunk_keys = {(chunk.relative_path, chunk.kind) for chunk in chunks}
    assert ("README.md", "text") in chunk_keys
    assert ("configs/train.yaml", "text") in chunk_keys
