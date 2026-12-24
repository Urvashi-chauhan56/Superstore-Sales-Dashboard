from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"

SAMPLE_SUPERSTORE_PATH = DATA_DIR / "sample_superstore.csv"
DEFAULT_SEED = 42