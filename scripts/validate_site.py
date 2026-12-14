"""Run the combined US02 source build/validation, preserving previous strict guards."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name('validate_combined_v2.py')),run_name="__main__")
