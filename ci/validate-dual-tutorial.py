#!/usr/bin/env python3
"""Compatibility entry point; all Markdown tutorials now share one validator."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('validate-tutorials.py')), run_name='__main__')
