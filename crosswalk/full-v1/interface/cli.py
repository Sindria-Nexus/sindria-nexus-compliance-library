"""Thin CLI wrapper for the crosswalk interface server.

Usage (from the package root)::

    python3 -m interface.cli [--port 8765]
    python3 -m interface.cli --export <outdir>

All behaviour lives in interface.server; this module only forwards.
"""

import sys

from interface.server import main

if __name__ == "__main__":
    sys.exit(main())
