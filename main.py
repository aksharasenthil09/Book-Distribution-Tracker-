"""Launch the original Tkinter application from any working directory."""
from pathlib import Path
import runpy
import sys

if __name__ == "__main__":
    source_dir = Path(__file__).resolve().parent / "src"
    sys.path.insert(0, str(source_dir))
    runpy.run_path(str(source_dir / "main.py"), run_name="__main__")
