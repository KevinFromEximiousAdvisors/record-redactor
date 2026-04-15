# PHI Redactor v2

A Python command-line application for redacting Protected Health Information (PHI) from PDF documents using a detect-then-redact architecture with Azure Document Intelligence, Microsoft Presidio, and PyMuPDF.

## Overview

This tool processes PDF files to identify and redact PHI entities such as patient names, social security numbers, dates of birth, medical record numbers, claim numbers, and phone numbers. It uses:

- **Azure Document Intelligence** for OCR and word-level bounding box extraction
- **Microsoft Presidio** with the StanfordAIMI clinical deidentifier transformer model for PHI detection
- **PyMuPDF** for applying permanent black redactions to identified regions

The key innovation is the use of a clinically-trained NER model that distinguishes patient names from provider/staff names, avoiding over-redaction of non-PHI provider information.

## Prerequisites

- Python 3.10+
- Azure subscription with Document Intelligence resource
- Internet connection for initial model download (~500MB)

## Setup

1. Clone or create the project directory
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```
4. Configure Azure credentials in `.env`:
   ```
   AZURE_DI_ENDPOINT=https://your-resource.cognitiveservices.azure.com/
   AZURE_DI_KEY=your-key-here
   ```

## Usage

1. Place PDF files in the `input/` directory
2. Run the batch processor:
   ```bash
   python batch.py
   ```
3. Redacted PDFs will be saved in `output/` with `.redacted.pdf` suffix
4. Review logs in `logs/redaction_log.csv`

## Configuration

- **Detection Threshold**: Adjust `CONFIDENCE_THRESHOLD` in `config.py` (default 0.5)
- **Redaction Padding**: Modify `BBOX_PADDING_INCHES` in `config.py` (default 0.028 inches)
- **Entity Types**: Customize `TARGET_ENTITIES` and `OBSERVE_ONLY_ENTITIES` in `config.py`
- **Patterns**: Edit `config/phi_recognizers.yaml` for regex-based recognizers
- **NLP Model**: Tune `config/nlp_engine.yaml` for NER model settings

## Stage Mode

Set `STAGE_ONLY = True` in `config.py` for visual review. This adds colored annotation boxes without permanently removing content. Use for QA before committing to permanent redaction.

## Logging

Each processed file generates a CSV log entry with:
- Timestamp
- Filename
- Status (success/error)
- Page count
- Redaction counts by entity type
- Observed entities (detected but not redacted)

## Performance Notes

- First run downloads the Stanford deidentifier model (~500MB)
- GPU recommended for large documents; CPU works but slower
- Processing time scales with PDF size and complexity

## References

- [Presidio PDF Annotation Sample](https://microsoft.github.io/presidio/samples/python/example_pdf_annotation/)
- [Azure AI Document Processing Redaction Sample](https://github.com/azure-samples/azure-ai-document-processing-samples/blob/main/samples/python/redaction/document-redaction-gpt.ipynb)
- [StanfordAIMI Stanford Deidentifier](https://huggingface.co/StanfordAIMI/stanford-deidentifier-base)
- [Stanford Deidentifier Paper](https://doi.org/10.1093/jamia/ocac219)