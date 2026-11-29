"""Add all Crosscut src dirs to PYTHONPATH for tests."""
import sys
from pathlib import Path

_root = Path(__file__).resolve().parents[2]
for _d in sorted(_root.iterdir()):
    _src = _d / "src"
    if _src.is_dir() and _d.name not in ("frontend",):
        sys.path.insert(0, str(_src))
