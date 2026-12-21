import os
from pathlib import Path

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", Path(__file__).resolve().parents[1]))
VCMRS_ROOT = Path(os.environ.get("VCMRS_ROOT", PROJECT_ROOT.parent / "VCM-RS-v1.0"))
COMPRESSIONAI_VISION_ROOT = Path(os.environ.get("COMPRESSIONAI_VISION_ROOT", PROJECT_ROOT.parent / "CompressAI-Vision"))
DATA_ROOT = Path(os.environ.get("DATA_ROOT", PROJECT_ROOT / "data"))
DATA_SMALL_ROOT = Path(os.environ.get("DATA_SMALL_ROOT", PROJECT_ROOT / "data_small"))
RESULTS_ROOT = Path(os.environ.get("RESULTS_ROOT", PROJECT_ROOT / "results" / "raw"))
