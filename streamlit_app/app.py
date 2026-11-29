from pathlib import Path
from runpy import run_path

dashboard = Path(__file__).resolve().parents[1] / "dashboard.py"
run_path(str(dashboard), run_name="__main__")
