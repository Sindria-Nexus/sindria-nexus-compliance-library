#!/usr/bin/env python3
"""Demonstrate the in-process shared-state hazard (Pass 7.2 Phase 4).

``tests/test_monitoring.py`` replaces ``socket.getaddrinfo`` process-wide
in ``setUpModule`` (restored only by ``tearDownModule``). While that stub
is live, no other code in the same process can resolve a public hostname.
A combined runner that executed the suites in one Python process would
therefore break any later stage that needs DNS — which is why
``scripts/run_full_suite.py`` runs each stage as an isolated subprocess.

Run from the package root::

    python3 tests/repro_getaddrinfo_stub.py

Exit 0 when the hazard is demonstrated (public DNS fails under the stub
and works again after ``tearDownModule``); exit 1 otherwise. No files
are modified and no network request is actually issued — the stub raises
``gaierror`` before any lookup.
"""

import socket
import sys
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG_ROOT))

import tests.test_monitoring as tm  # noqa: E402


def main():
    before = socket.getaddrinfo.__module__ == "socket"
    tm.setUpModule()
    try:
        socket.getaddrinfo("example.com", 443)
        during_fails = False
    except socket.gaierror:
        during_fails = True
    finally:
        tm.tearDownModule()
    after = socket.getaddrinfo.__module__ == "socket"
    print(f"stdlib getaddrinfo before setUpModule: {before}")
    print(f"public DNS fails while stub is live:  {during_fails}")
    print(f"stdlib getaddrinfo after tearDownModule: {after}")
    ok = before and during_fails and after
    print("HAZARD DEMONSTRATED" if ok else "UNEXPECTED RESULT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
