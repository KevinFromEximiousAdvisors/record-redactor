import os
import fitz
import config
import batch


def create_sample_pdf(path: str):
    doc = fitz.open()
    page = doc.new_page(width=612, height=792)
    page.insert_text((72, 72), "John Doe 123-45-6789", fontsize=12)
    doc.save(path)
    doc.close()


def test_batch_pipeline_creates_redacted_output(tmp_path, monkeypatch):
    input_dir = tmp_path / "input"
    output_dir = tmp_path / "output"
    log_dir = tmp_path / "logs"
    input_dir.mkdir()
    output_dir.mkdir()
    log_dir.mkdir()

    monkeypatch.setattr(config, "INPUT_DIR", str(input_dir))
    monkeypatch.setattr(config, "OUTPUT_DIR", str(output_dir))
    monkeypatch.setattr(config, "LOG_DIR", str(log_dir))
    monkeypatch.setattr(config, "STAGE_ONLY", True)

    pdf_path = input_dir / "sample.pdf"
    create_sample_pdf(str(pdf_path))

    def fake_ocr(path: str):
        assert path == str(pdf_path)
        word_map = [
            {"page": 1, "text": "John", "polygon": [1, 1, 2, 1, 2, 2, 1, 2], "confidence": 0.99},
            {"page": 1, "text": "Doe", "polygon": [2.1, 1, 3.1, 1, 3.1, 2, 2.1, 2], "confidence": 0.99},
            {"page": 1, "text": "123-45-6789", "polygon": [1, 3, 4, 3, 4, 4, 1, 4], "confidence": 0.99},
        ]
        page_dims = [{"page": 1, "width": 8.5, "height": 11.0}]
        return word_map, page_dims

    def fake_detect(text: str, page: int):
        assert page == 1
        assert "John" in text
        assert "123-45-6789" in text
        return [
            {
                "page": 1,
                "entity_type": "US_SSN",
                "start": 9,
                "end": 20,
                "score": 0.95,
                "text": "123-45-6789",
            }
        ]

    monkeypatch.setattr(batch, "ocr", fake_ocr)
    monkeypatch.setattr(batch, "detect", fake_detect)

    batch.main()

    output_pdf = output_dir / "sample.redacted.pdf"
    assert output_pdf.exists(), "Redacted PDF must be created"

    log_path = log_dir / "redaction_log.csv"
    assert log_path.exists(), "Log file must be created"

    log_text = log_path.read_text()
    assert "sample.pdf" in log_text
    assert "success" in log_text
    assert "US_SSN" in log_text
