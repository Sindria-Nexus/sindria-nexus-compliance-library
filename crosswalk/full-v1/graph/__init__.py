"""Public API for the Sindria Nexus crosswalk knowledge graph (Pass 7,
schema v2).

Importable as ``graph`` from the package root::

    from graph import build_graph, load_graph, validate, impact, propagate
    from graph import detect_cycles, find_orphans, export_json, export_graphml
    from graph import detect_conflicts, dependency_analysis, check_integrity

Imports are lazy (PEP 562) so that ``python3 -m graph.build`` does not
trigger a duplicate-import warning: importing the package itself loads
nothing but the schema constants.

See graph/INTERFACE.md for the full interface contract and graph/README.md
for the schema, inventory, and design decisions.
"""

import importlib

from graph.schema import (
    EDGE_MEANINGS,
    EDGE_TYPES,
    GRAPH_VERSION,
    NODE_MEANINGS,
    NODE_TYPES,
    SCHEMA_VERSION,
)

_LAZY = {
    "BuildError": "graph.build",
    "build_graph": "graph.build",
    "check_integrity": "graph.engine",
    "dependency_analysis": "graph.engine",
    "detect_conflicts": "graph.engine",
    "detect_cycles": "graph.engine",
    "find_orphans": "graph.engine",
    "impact": "graph.engine",
    "impact_with_uncertainty": "graph.engine",
    "load_graph": "graph.engine",
    "lookup_provenance": "graph.engine",
    "neighbors": "graph.engine",
    "propagate": "graph.engine",
    "provenance_chain": "graph.engine",
    "provenance_summary": "graph.engine",
    "subrequirements": "graph.engine",
    "uncertainty_summary": "graph.engine",
    "validate": "graph.engine",
    "export_graphml": "graph.export",
    "export_json": "graph.export",
    "load_graphml": "graph.export",
    "load_json": "graph.export",
}

__all__ = [
    "BuildError",
    "EDGE_MEANINGS",
    "EDGE_TYPES",
    "GRAPH_VERSION",
    "NODE_MEANINGS",
    "NODE_TYPES",
    "SCHEMA_VERSION",
    "build_graph",
    "check_integrity",
    "dependency_analysis",
    "detect_conflicts",
    "detect_cycles",
    "export_graphml",
    "export_json",
    "find_orphans",
    "impact",
    "impact_with_uncertainty",
    "load_graph",
    "load_graphml",
    "load_json",
    "lookup_provenance",
    "neighbors",
    "propagate",
    "provenance_chain",
    "provenance_summary",
    "subrequirements",
    "uncertainty_summary",
    "validate",
]


def __getattr__(name):
    if name in _LAZY:
        module = importlib.import_module(_LAZY[name])
        return getattr(module, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
