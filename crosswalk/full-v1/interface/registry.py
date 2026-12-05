"""Algorithm endpoint registry for the Pass 7 interface.

Maps each Pass 7 algorithm endpoint to the module that implements
it, so the server can resolve an endpoint lazily — at request time,
not at import time. That matters because the six algorithms are
being built in parallel: a module that does not exist yet must make
its endpoint answer 503 "algorithm not yet available" (an honest,
machine-readable statement that the endpoint, its validation and
its schema are real but the engine is not built), never a crash and
never a fabricated result.

Registry entry fields:

``endpoint``    the route (informational; the route table in
                ``interface/server.py`` is authoritative).
``module``      dotted module path, imported lazily.
``function``    the entry-point name inside the module.
``name``        human-readable algorithm name.
``algorithm``   Pass 7 letter (A–F).
``description`` one line on what the algorithm does.
``status``      "available" once its module exists in the tree;
                recorded here as documentation only — the live check
                is :func:`is_available`, which inspects the tree.

Entry-point contract for a Pass 7 algorithm module
--------------------------------------------------
A module must expose ``run()`` — either ``run()`` with no arguments
or ``run(pkg_root=...)``. The handler inspects the signature and
passes ``pkg_root`` only when the function accepts it, plus the
endpoint's own parameters (see ``params`` in each entry). The
result must be a JSON-serialisable dict. If the dict carries a
top-level list under ``"findings"``, ``"pairs"``,
``"requirements"``, ``"cases"`` or ``"items"``, the handler
paginates it with the request's ``limit`` / ``offset`` (see
``interface/server.py``); anything else is returned as-is.

Adding an algorithm: when a parallel agent lands a module, no
registry change is needed — the endpoint flips from 503 to live
automatically the moment the module is importable. If a module
needs request parameters beyond pagination, add them to the
registry entry's ``params`` and to the handler in ``server.py``;
do not invent parameters for a module that does not exist yet.
"""

import importlib
import importlib.util

# Endpoint slug -> registry entry. Slugs are the last path segment of
# /api/algorithms/<slug>; they are validated against this table, never
# used as import paths directly.
ALGORITHM_ENDPOINTS = {
    "contradiction": {
        "endpoint": "/api/algorithms/contradiction",
        "module": "algorithms.contradiction",
        "function": "run",
        "name": "Gap/Strength Contradiction Detector",
        "algorithm": "A",
        "description": ("Lexical consistency check between a mapping "
                        "row's Match_Strength verdict and its Gap / "
                        "Rationale / Evidence_Examples prose."),
        "params": ["kind", "limit", "offset"],
        "status": "available",
    },
    "change-propagation": {
        "endpoint": "/api/algorithms/change-propagation",
        "module": "algorithms.change_propagation",
        "function": "run",
        "name": "Change Propagation",
        "algorithm": "B",
        "description": ("Propagates a change at one node through the "
                        "knowledge graph to the requirements and "
                        "controls it can reach."),
        "params": ["node", "change_kind", "limit", "offset"],
        "status": "available",
    },
    "cross-jurisdictional-divergence": {
        "endpoint": "/api/algorithms/cross-jurisdictional-divergence",
        "module": "algorithms.divergence_engine",
        "function": "run",
        "name": "Regulatory Divergence Engine",
        "algorithm": "C",
        "description": ("Measures where frameworks diverge on the "
                        "same underlying duty, and by how much."),
        "params": ["pair", "limit", "offset"],
        "status": "available",
    },
    "evidence-integrity": {
        "endpoint": "/api/algorithms/evidence-integrity",
        "module": "algorithms.evidence_integrity",
        "function": "run",
        "name": "Evidence Integrity",
        "algorithm": "D",
        "description": ("Checks whether the evidence cited for a "
                        "mapping is intact, reachable and consistent "
                        "with the claim it supports."),
        "params": ["limit", "offset"],
        "status": "available",
    },
    "blind-spot": {
        "endpoint": "/api/algorithms/blind-spot",
        "module": "algorithms.blind_spot",
        "function": "run",
        "name": "Blind Spot Detector",
        "algorithm": "E",
        "description": ("Finds requirements and controls the "
                        "crosswalk never evaluated against each "
                        "other."),
        "params": ["status", "category", "limit", "offset"],
        "status": "available",
    },
    "adversarial": {
        "endpoint": "/api/algorithms/adversarial",
        "module": "algorithms.adversarial",
        "function": "run",
        "name": "Adversarial Evaluation",
        "algorithm": "F",
        "description": ("Adversarial cases against the crosswalk: "
                        "missing ids, contradictory dates, circular "
                        "dependencies, superseded provisions."),
        "params": ["limit", "offset"],
        "status": "available",
    },
}


class AlgorithmUnavailable(Exception):
    """The endpoint is registered but its module is not built yet."""

    def __init__(self, slug, module):
        super().__init__(
            f"algorithm {slug!r} is not yet available: module "
            f"{module!r} has not been built yet")
        self.slug = slug
        self.module = module


def is_available(slug):
    """True if the endpoint's module exists in the tree.

    Uses ``find_spec`` (no import), so checking availability never
    executes module code. Raises KeyError on an unknown slug.
    """
    entry = ALGORITHM_ENDPOINTS[slug]
    return importlib.util.find_spec(entry["module"]) is not None


def resolve(slug):
    """Return the (module, entry-point callable) for an endpoint.

    Raises KeyError on an unknown slug, :class:`AlgorithmUnavailable`
    when the module does not exist yet, and AttributeError when the
    module exists but has no such entry point (a builder error, not
    a client error — the server reports it as 500).
    """
    entry = ALGORITHM_ENDPOINTS[slug]
    if importlib.util.find_spec(entry["module"]) is None:
        raise AlgorithmUnavailable(slug, entry["module"])
    module = importlib.import_module(entry["module"])
    return module, getattr(module, entry["function"])


def index():
    """Registry summary for GET /api/algorithms: one entry per
    endpoint with its live availability (checked, not assumed)."""
    out = []
    for slug, entry in ALGORITHM_ENDPOINTS.items():
        out.append({
            "slug": slug,
            "endpoint": entry["endpoint"],
            "algorithm": entry["algorithm"],
            "name": entry["name"],
            "description": entry["description"],
            "available": is_available(slug),
        })
    return out
