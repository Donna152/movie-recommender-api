"""Settings, read from environment variables (or a local .env file)."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

ARTIFACTS_DIR = Path(os.getenv("ARTIFACTS_DIR", BASE_DIR / "artifacts"))
TMDB_API_KEY = os.getenv("TMDB_API_KEY", "")
TMDB_TIMEOUT = float(os.getenv("TMDB_TIMEOUT", "5"))
POSTER_BASE_URL = "https://image.tmdb.org/t/p/w500"
DEFAULT_TOP_N = 12
MAX_TOP_N = 20  # the artifacts store the top-20 neighbours per movie
