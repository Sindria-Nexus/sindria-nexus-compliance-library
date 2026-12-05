"""Sindria Nexus crosswalk — source-monitoring framework (Pass 6).

Public-source change detection for the ISO/IEC 42001 crosswalk package.
This package watches the official sources cited in each framework's
``docs/sources.md`` and reports when their content changes; a human
reviews every change before anything in the datasets is touched.

Contents:

``adapters.py``   SourceAdapter interface + one adapter per framework.
``politeness.py`` Robots.txt, rate limiting, timeouts, size caps, backoff.
``monitor.py``    Snapshot store, hash change detection, review queue, CLI.
``normalize.py``  Content normalisation + line fingerprints (Pass 7).
``classify_change.py`` Version comparison + change classifier (Pass 7).
``impact.py``     Requirement-level impact identification (Pass 7).
``pipeline.py``   Discovery, pipeline run, history, status, reports (Pass 7).
``config.json``   The seeded source list (cited sources only).
``review_queue.json``  Append-only human review queue (seeded empty).
``snapshots/``    One JSON record per source per check.

Standard library only. No network access except through
``politeness.fetch_url``. Never executes or evaluates retrieved content;
retrieved bytes are parsed as text/JSON only.
"""

__version__ = "1.0.0"
