import os
from backend.ingestion import ingest_file


def test_ingest_file(tmp_path):
    p = tmp_path / "sample.txt"
    p.write_text("hello world")
    meta = ingest_file(str(p))
    assert meta["source"] == str(p)
