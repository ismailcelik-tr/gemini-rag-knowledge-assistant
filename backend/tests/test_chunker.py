from app.services.chunker import TextChunker


def test_chunker_splits_text_with_overlap() -> None:
    chunker = TextChunker(chunk_size=10, chunk_overlap=2)

    chunks = chunker.split(document_id="doc_test", text="abcdefghijklmnopqrstuvwxyz")

    assert len(chunks) == 3
    assert chunks[0].content == "abcdefghij"
    assert chunks[1].content == "ijklmnopqr"
    assert chunks[2].content == "qrstuvwxyz"
    assert all(chunk.document_id == "doc_test" for chunk in chunks)


def test_chunker_returns_empty_list_for_blank_text() -> None:
    chunker = TextChunker()

    assert chunker.split(document_id="doc_test", text="  \n\t") == []
