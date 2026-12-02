"""Kept for convenience; the shared builder is explainer/build.py.

    .venv/bin/python videos/muon/build.py -q h   ==   .venv/bin/python -m explainer.build muon -q h
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.exit(subprocess.call([sys.executable, "-m", "explainer.build", "muon", *sys.argv[1:]], cwd=ROOT))
