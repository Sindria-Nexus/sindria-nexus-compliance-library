"""Unit-test package marker (Pass 7.2 Phase 4).

Makes ``tests/`` a regular package so ``python3 -m unittest discover``
works from any working directory when the package root is on ``sys.path``
(e.g. ``PYTHONPATH=<pkg> python3 -m unittest discover -s <pkg>/tests
-t <pkg>``). Without this file the distributed layout only works with
the package root as the working directory: ``discover`` raises
``ImportError: Start directory is not importable`` from anywhere else
(reproduced 2026-12-04). The in-root invocation is unchanged: 588/588
before and after adding this file.
"""
