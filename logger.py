import config
import csv
import datetime
import json
import os
from typing import List, Dict


def log_result(filename: str, status: str, pages: int, redaction_map: List[Dict], observed_entities: List[Dict], message: str = ""):
    """
    Log processing result to CSV.
    """
    timestamp = datetime.datetime.now().isoformat()

    total_redactions = len(redaction_map)

    redacted_by_type = {}
    for item in redaction_map:
        redacted_by_type[item["entity_type"]] = redacted_by_type.get(item["entity_type"], 0) + 1

    observed_by_type = {}
    for entity in observed_entities:
        observed_by_type[entity["entity_type"]] = observed_by_type.get(entity["entity_type"], 0) + 1

    row = {
        "timestamp": timestamp,
        "filename": filename,
        "status": status,
        "pages": pages,
        "total_redactions": total_redactions,
        "redacted_by_type": json.dumps(redacted_by_type),
        "observed_by_type": json.dumps(observed_by_type),
        "stage_only": config.STAGE_ONLY,
        "message": message
    }

    log_path = os.path.join(config.LOG_DIR, "redaction_log.csv")
    file_exists = os.path.exists(log_path)

    with open(log_path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)