from codecontext.debugger import rank_related_chunks, parse_traceback
from codecontext.models import ContextChunk


def test_parse_traceback_extracts_exception_type_message_and_frames():
    traceback_text = """Traceback (most recent call last):
  File "train.py", line 12, in <module>
    main()
  File "src/pipeline.py", line 8, in main
    load_dataset(config["data"])
ValueError: invalid dataset path
"""

    parsed = parse_traceback(traceback_text)

    assert parsed.exception_type == "ValueError"
    assert parsed.message == "invalid dataset path"
    assert [(frame.file_path, frame.line_number, frame.function_name) for frame in parsed.frames] == [
        ("train.py", 12, "<module>"),
        ("src/pipeline.py", 8, "main"),
    ]


def test_rank_related_chunks_prioritizes_traceback_files_and_error_terms():
    traceback_text = """Traceback (most recent call last):
  File "train.py", line 12, in <module>
    main()
  File "src/pipeline.py", line 8, in main
    load_dataset(config["data"])
ValueError: invalid dataset path
"""
    chunks = [
        ContextChunk(
            relative_path="src/pipeline.py",
            kind="python_symbol",
            content="def main():\n    load_dataset(config['data'])\n",
            start_line=1,
            end_line=2,
            symbol_name="main",
        ),
        ContextChunk(
            relative_path="README.md",
            kind="text",
            content="This project supports image inference.",
            start_line=1,
            end_line=1,
        ),
    ]

    results = rank_related_chunks(parse_traceback(traceback_text), chunks, top_k=2)

    assert results[0].chunk.relative_path == "src/pipeline.py"
    assert results[0].reasons == ["appears in traceback", "matches traceback function", "matches error terms"]
