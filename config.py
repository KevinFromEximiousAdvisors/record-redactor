import os
from dotenv import load_dotenv
load_dotenv()

# Azure Document Intelligence
AZURE_DI_ENDPOINT = os.getenv("AZURE_DI_ENDPOINT")
AZURE_DI_KEY = os.getenv("AZURE_DI_KEY")

# Directories
INPUT_DIR  = "input"
OUTPUT_DIR = "output"
TEMP_DIR   = "temp"
LOG_DIR    = "logs"

# Presidio config files
NLP_ENGINE_CONFIG    = "config/nlp_engine.yaml"
RECOGNIZER_CONFIG    = "config/phi_recognizers.yaml"

# Detection settings
CONFIDENCE_THRESHOLD = 0.5       # drop entities below this score
BBOX_PADDING_INCHES  = 0.028     # ~2 points padding around each redaction box

# Entities to detect and redact
# PROVIDER_NAME is intentionally excluded — provider names are not PHI
TARGET_ENTITIES = [
    "PATIENT_NAME",              # patient name from Stanford PATIENT label
    "US_SSN",
    "DATE_OF_BIRTH",
    "MEDICAL_RECORD_NUMBER",
    "CLAIM_NUMBER",
    "PHONE_NUMBER",
]

# Entities detected but NOT redacted (logged for review only)
OBSERVE_ONLY_ENTITIES = [
    "PROVIDER_NAME",             # provider/staff names — do not redact
    "LOCATION",
    "ORGANIZATION",
]

# Redaction appearance
REDACTION_FILL_COLOR = (0, 0, 0)  # black

# Stage mode: if True, add annotations but do NOT call apply_redactions()
# Use for visual review before committing to permanent redaction
STAGE_ONLY = False