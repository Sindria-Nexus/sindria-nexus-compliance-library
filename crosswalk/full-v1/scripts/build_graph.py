#!/usr/bin/env python3
"""Thin wrapper: build the crosswalk knowledge graph.

Run from the package root (consistent with scripts/regulatory_intelligence.py
and the other package scripts)::

    python3 scripts/build_graph.py [--pkg-root .] [--out-dir graph]

Forwards to graph.build.main.
"""

import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG))

from graph.build import main

if __name__ == "__main__":
    sys.exit(main())
