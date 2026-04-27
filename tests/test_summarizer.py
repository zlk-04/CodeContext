from pathlib import Path

from codecontext.scanner import RepositoryScanner
from codecontext.summarizer import summarize_repository


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_summary_counts_repository_file_types_and_entry_points(tmp_path):
    write_text(tmp_path / "train.py", "def train():\n    pass\n")
    write_text(tmp_path / "predict.py", "def predict():\n    pass\n")
    write_text(tmp_path / "src" / "pipeline.py", "class Pipeline:\n    pass\n")
    write_text(tmp_path / "tests" / "test_pipeline.py", "def test_pipeline():\n    pass\n")
    write_text(tmp_path / "README.md", "# Demo\n")
    write_text(tmp_path / "configs" / "train.yaml", "epochs: 10\n")

    snapshot = RepositoryScanner().scan(tmp_path)
    summary = summarize_repository(snapshot)

    assert summary.total_files == 6
    assert summary.kind_counts == {"config": 1, "documentation": 1, "python": 4}
    assert summary.entry_points == ["predict.py", "train.py"]
    assert summary.test_files == ["tests/test_pipeline.py"]
    assert summary.top_level_directories == ["configs", "src", "tests"]


def test_summary_renders_markdown_with_key_sections(tmp_path):
    write_text(tmp_path / "app.py", "def main():\n    pass\n")
    write_text(tmp_path / "README.md", "# Demo\n")

    snapshot = RepositoryScanner().scan(tmp_path)
    markdown = summarize_repository(snapshot).to_markdown()

    assert "## Repository Summary" in markdown
    assert "- Total files: 2" in markdown
    assert "- Entry points: app.py" in markdown
