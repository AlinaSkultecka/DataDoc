from pathlib import Path


# Project root directory.
BASE_DIR = Path(__file__).resolve().parent.parent

# Application directories.
DATA_DIR = BASE_DIR / "data"

RAW_DATA_DIR = DATA_DIR / "raw"

PROCESSED_DATA_DIR = DATA_DIR / "processed"

TEMP_DATA_DIR = DATA_DIR / "temp"

# Evaluation directories.
EVALUATION_DIR = BASE_DIR / "evaluation"

EVALUATION_RESULTS_DIR = EVALUATION_DIR / "results"