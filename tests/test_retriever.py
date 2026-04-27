from codecontext.models import ContextChunk
from codecontext.retriever import LexicalRetriever


def test_lexical_retriever_ranks_chunks_by_query_terms():
    chunks = [
        ContextChunk(
            relative_path="train.py",
            kind="python_symbol",
            content="def train_model(dataset_path):\n    return dataset_path\n",
            start_line=1,
            end_line=2,
            symbol_name="train_model",
        ),
        ContextChunk(
            relative_path="README.md",
            kind="text",
            content="Use this project for image inference.",
            start_line=1,
            end_line=1,
        ),
    ]

    results = LexicalRetriever(chunks).search("train dataset path", top_k=1)

    assert len(results) == 1
    assert results[0].chunk.relative_path == "train.py"
    assert results[0].score > 0


def test_lexical_retriever_returns_empty_list_when_nothing_matches():
    chunks = [
        ContextChunk(
            relative_path="README.md",
            kind="text",
            content="project overview",
            start_line=1,
            end_line=1,
        )
    ]

    results = LexicalRetriever(chunks).search("traceback cuda failure", top_k=3)

    assert results == []
