from pathlib import Path

from codecontext.scanner import RepositoryScanner


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_scanner_collects_supported_files_and_skips_ignored_directories(tmp_path):
    write_text(
        tmp_path / "app.py",
        "import os\nfrom pathlib import Path\n\nclass Runner:\n    pass\n\ndef main():\n    return Path.cwd()\n",
    )
    write_text(tmp_path / "README.md", "# Demo\n")
    write_text(tmp_path / "configs" / "train.yaml", "epochs: 10\n")
    write_text(tmp_path / "__pycache__" / "ignored.py", "def hidden():\n    pass\n")
    (tmp_path / "weights.pt").write_bytes(b"\x00\x01model")

    snapshot = RepositoryScanner().scan(tmp_path)

    paths = {record.relative_path for record in snapshot.files}
    assert paths == {"README.md", "app.py", "configs/train.yaml"}
    assert snapshot.root == tmp_path.resolve()

    app_record = snapshot.get_file("app.py")
    assert app_record is not None
    assert app_record.kind == "python"
    assert app_record.symbols.functions == ["main"]
    assert app_record.symbols.classes == ["Runner"]
    assert app_record.symbols.imports == ["os", "pathlib.Path"]


def test_scanner_marks_unparseable_python_without_crashing(tmp_path):
    write_text(tmp_path / "broken.py", "def broken(:\n    pass\n")

    snapshot = RepositoryScanner().scan(tmp_path)

    broken = snapshot.get_file("broken.py")
    assert broken is not None
    assert broken.kind == "python"
    assert broken.symbols.parse_error is not None
