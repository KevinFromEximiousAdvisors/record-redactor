import config
import os
import glob
from ocr import ocr
from assembler import assemble
from detector import detect
from resolver import resolve
from redactor import redact
from logger import log_result


def main():
    pdf_files = glob.glob(os.path.join(config.INPUT_DIR, "*.pdf"))
    if not pdf_files:
        print("No PDF files found in input directory.")
        return

    for pdf_path in pdf_files:
        try:
            print(f"Processing {os.path.basename(pdf_path)}...")

            word_map, page_dims = ocr(pdf_path)
            assemblies = assemble(word_map, page_dims)

            all_entities = []
            for assembly in assemblies:
                entities = detect(assembly["text"], assembly["page"])
                all_entities.extend(entities)

            redaction_map = resolve(all_entities, assemblies)
            observed_entities = [e for e in all_entities if e["entity_type"] in config.OBSERVE_ONLY_ENTITIES]

            output_path = os.path.join(config.OUTPUT_DIR, os.path.basename(pdf_path).replace('.pdf', '.redacted.pdf'))
            redact(pdf_path, redaction_map, page_dims, output_path)

            pages = len(page_dims)
            log_result(os.path.basename(pdf_path), "success", pages, redaction_map, observed_entities)

            # Print summary
            redacted_counts = {}
            for r in redaction_map:
                redacted_counts[r["entity_type"]] = redacted_counts.get(r["entity_type"], 0) + 1

            observed_counts = {}
            for o in observed_entities:
                observed_counts[o["entity_type"]] = observed_counts.get(o["entity_type"], 0) + 1

            print(f"✓ {os.path.basename(pdf_path)} — {pages} pages | {len(redaction_map)} redactions applied")
            print(f"  PATIENT_NAME: {redacted_counts.get('PATIENT_NAME', 0)}  US_SSN: {redacted_counts.get('US_SSN', 0)}  DATE_OF_BIRTH: {redacted_counts.get('DATE_OF_BIRTH', 0)}  MRN: {redacted_counts.get('MEDICAL_RECORD_NUMBER', 0)}  CLAIM_NUMBER: {redacted_counts.get('CLAIM_NUMBER', 0)}  PHONE: {redacted_counts.get('PHONE_NUMBER', 0)}")
            print(f"  OBSERVED (not redacted): PROVIDER_NAME: {observed_counts.get('PROVIDER_NAME', 0)}  LOCATION: {observed_counts.get('LOCATION', 0)}")

        except Exception as e:
            log_result(os.path.basename(pdf_path), "error", 0, [], [], str(e))
            print(f"✗ {os.path.basename(pdf_path)} — Error: {e}")


if __name__ == "__main__":
    main()