import os
import fitz
import pytest
import config
from ocr import ocr
from assembler import assemble
from detector import detect
from resolver import resolve
from redactor import redact
from logger import log_result


def create_sample_pdf(path: str):
    doc = fitz.open()
    page = doc.new_page(width=612, height=792)
    page.insert_text((72, 72), "SSN: 123-45-6789", fontsize=14)
    page.insert_text((72, 100), "Patient: Jane Smith", fontsize=14)
    doc.save(path)
    doc.close()


@pytest.mark.skipif(
    not config.AZURE_DI_ENDPOINT or not config.AZURE_DI_KEY,
    reason="Azure credentials not configured for integration tests"
)
def test_full_service_integration(tmp_path, monkeypatch):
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

    word_map, page_dims = ocr(str(pdf_path))
    assert word_map, "OCR must return word map data"
    assert page_dims, "OCR must return page dimensions"

    assemblies = assemble(word_map, page_dims)
    assert assemblies, "Assembler must produce page assemblies"

    entities = []
    for assembly in assemblies:
        entities.extend(detect(assembly["text"], assembly["page"]))

    assert entities, "Detector should find at least one entity"

    redaction_map = resolve(entities, assemblies)
    output_file = output_dir / "sample.redacted.pdf"
    redact(str(pdf_path), redaction_map, page_dims, str(output_file))

    assert output_file.exists(), "Redacted PDF must be created"
    assert output_file.stat().st_size > 0, "Redacted PDF must not be empty"

    log_result("sample.pdf", "success", len(page_dims), redaction_map, [e for e in entities if e["entity_type"] in config.OBSERVE_ONLY_ENTITIES])
    log_path = log_dir / "redaction_log.csv"
    assert log_path.exists(), "Log file must be created"
    assert "sample.pdf" in log_path.read_text()