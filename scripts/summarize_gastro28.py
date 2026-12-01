#!/usr/bin/env python3
"""Collect Gastro28 context JSON and context-frame coverage into Markdown."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from egsi.dataset import main


if __name__ == "__main__":
    main()
