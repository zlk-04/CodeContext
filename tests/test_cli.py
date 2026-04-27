from pathlib import Path

from codecontext.cli import main


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_summary_command_prints_repository_summary(tmp_path, capsys):
    write_text(tmp_path / "app.py", "def main():\n    pass\n")
    write_text(tmp_path / "README.md", "# Demo\n")

    exit_code = main(["summary", str(tmp_path)])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "## Repository Summary" in output
    assert "- Total files: 2" in output
    assert "- Entry points: app.py" in output


def test_search_command_prints_matching_chunks(tmp_path, capsys):
    write_text(tmp_path / "train.py", "def train_model(dataset_path):\n    return dataset_path\n")

    exit_code = main(["search", str(tmp_path), "dataset path"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "train.py:1" in output
    assert "train_model" in output


def test_debug_command_prints_related_chunks(tmp_path, capsys):
    write_text(tmp_path / "src" / "pipeline.py", "def main():\n    load_dataset(config['data'])\n")
    traceback_path = tmp_path / "traceback.txt"
    write_text(
        traceback_path,
        """Traceback (most recent call last):
  File "src/pipeline.py", line 2, in main
    load_dataset(config["data"])
ValueError: invalid dataset path
""",
    )

    exit_code = main(["debug", str(tmp_path), str(traceback_path)])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "ValueError: invalid dataset path" in output
    assert "src/pipeline.py:1" in output
    assert "appears in traceback" in output
