"""Compatibility entry point for existing StayOnSpec checkouts."""
from pathlib import Path
import runpy


if __name__ == "__main__":
    script = Path(__file__).resolve().parent / "tools" / "stayonspec" / "audit.py"
    runpy.run_path(str(script), run_name="__main__")
