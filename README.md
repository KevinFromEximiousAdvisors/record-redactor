# PHI Redactor v2

A Python command-line application for redacting Protected Health Information (PHI) from PDF documents.

This repository implements a detect-then-redact pipeline that combines:

- **Azure Document Intelligence** for OCR and word-level bounding boxes
- **Microsoft Presidio** with the `StanfordAIMI/stanford-deidentifier-base` clinical NER model
- **PyMuPDF** for applying permanent black redaction rectangles

The goal is to improve accuracy by using a clinically-trained NER model that distinguishes **PATIENT_NAME** from **PROVIDER_NAME** and by mapping entity spans to word bounding boxes from Azure DI.

## What this project does

This project scans PDF documents in `input/`, detects PHI entities, and permanently redacts the corresponding text regions in `output/`.

It is intentionally designed to:

- use **word-level OCR bounding boxes** rather than character-level heuristics
- map **Presidio entity offsets** to Azure word coordinates
- merge multi-word spans into bounding rectangles
- support **PATIENT_NAME redaction** while observing provider/staff names
- log results to `logs/redaction_log.csv`

## Why this is different

Most redaction workflows either rely on generic OCR text search or standard spaCy NER. This project is different because:

- it uses **Azure DI** for spatially-aware text extraction
- it uses a **clinically-trained transformer model** for medical entity detection
- it treats provider/staff names as non-redactable (`PROVIDER_NAME`)
- it preserves explicit control over which entities are redacted vs. observed

## Repository

Remote repo: https://github.com/KevinFromEximiousAdvisors/record-redactor

## Prerequisites

- Python 3.10+
- Azure Document Intelligence resource
- Internet access for the first run to download the transformer model (~500MB)

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

Configure `.env` with your Azure endpoint and key:

```bash
AZURE_DI_ENDPOINT=https://your-resource.cognitiveservices.azure.com/
AZURE_DI_KEY=your-key-here
```

## Run

Place PDFs in `input/` and run:

```bash
python batch.py
```

Output PDFs are written to `output/` with `.redacted.pdf` suffix.

## Architecture

- `ocr.py` — Azure DI OCR plus word polygons
- `assembler.py` — text assembly and character-to-word indexing
- `detector.py` — Presidio PHI detection
- `resolver.py` — entity-to-bounding-box mapping
- `redactor.py` — PyMuPDF permanent redaction
- `logger.py` — CSV result logging
- `batch.py` — orchestrates the full pipeline

## Configuration

- `config.py`
  - `TARGET_ENTITIES` → entities to redact
  - `OBSERVE_ONLY_ENTITIES` → entities to detect but not redact
  - `CONFIDENCE_THRESHOLD` → min detection score
  - `BBOX_PADDING_INCHES` → padding around redactions
  - `STAGE_ONLY` → annotation-only mode

- `config/nlp_engine.yaml`
  - configures Presidio to use the Stanford clinical deidentifier transformer
  - maps Stanford labels like `PATIENT`, `STAFF`, and `HCW`

- `config/phi_recognizers.yaml`
  - defines regex-based recognizers for SSNs, DOBs, MRNs, claim numbers, and phone numbers

## Stage mode

Set `STAGE_ONLY = True` in `config.py` to add annotation boxes without permanently applying them. Useful for QA before committing to redaction.

## Logging

Each processed file appends one row to `logs/redaction_log.csv` with:

- `timestamp`
- `filename`
- `status`
- `pages`
- `total_redactions`
- `redacted_by_type`
- `observed_by_type`
- `stage_only`
- `message`

## Testing

Run tests with:

```bash
python -m pytest tests/
```

The repo includes both lightweight regression tests and a real service integration test.

## Notes

- First run downloads the Stanford deidentifier model from Hugging Face.
- GPU is recommended for large documents; CPU works but is slower.
- Provider names are intentionally detected but not redacted.

## References

- [Presidio PDF Annotation Sample](https://microsoft.github.io/presidio/samples/python/example_pdf_annotation/)
- [Azure AI Document Processing Redaction Sample](https://github.com/azure-samples/azure-ai-document-processing-samples/blob/main/samples/python/redaction/document-redaction-gpt.ipynb)
- [StanfordAIMI Stanford Deidentifier](https://huggingface.co/StanfordAIMI/stanford-deidentifier-base)
- [Stanford Deidentifier Paper](https://doi.org/10.1093/jamia/ocac219)
