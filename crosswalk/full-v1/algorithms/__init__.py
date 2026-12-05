"""Pass 6 algorithms 1-10 + claim-evidence heuristic + Pass 7 algorithms A-F.

Registry of the ten Part 3 algorithms built on the Pass 6 knowledge graph
(``graph/``) plus the Claim-Evidence Consistency Heuristic (a consistency
check, not a proof), plus the six Pass 7 algorithms (A–F) built on the
schema-v2 graph. Standard library only, no network, deterministic.

Importing this package does not run any algorithm; use
``python3 -m algorithms.cli <algorithm-id>`` or import a module and
call its ``run()``.
"""

from . import alg1_dependency
from . import alg2_divergence
from . import alg3_evidence
from . import alg4_blast_radius
from . import alg5_uncertainty
from . import adversarial
from . import blind_spot
from . import change_propagation
from . import claim_evidence
from . import collision_detection
from . import contradiction
from . import control_survivability
from . import coverage_optimizer
from . import divergence_engine
from . import evidence_integrity
from . import source_integrity
from . import volatility_forecasting

ALGORITHMS = {
    "1": {
        "name": alg1_dependency.ALGORITHM_NAME,
        "module": "algorithms.alg1_dependency",
        "classification": alg1_dependency.CLASSIFICATION,
        "run": alg1_dependency.run,
    },
    "obligation-dependency": {
        "name": alg1_dependency.ALGORITHM_NAME,
        "module": "algorithms.alg1_dependency",
        "classification": alg1_dependency.CLASSIFICATION,
        "run": alg1_dependency.run,
    },
    "2": {
        "name": alg2_divergence.ALGORITHM_NAME,
        "module": "algorithms.alg2_divergence",
        "classification": alg2_divergence.CLASSIFICATION,
        "run": alg2_divergence.run,
    },
    "regulatory-divergence": {
        "name": alg2_divergence.ALGORITHM_NAME,
        "module": "algorithms.alg2_divergence",
        "classification": alg2_divergence.CLASSIFICATION,
        "run": alg2_divergence.run,
    },
    "3": {
        "name": alg3_evidence.ALGORITHM_NAME,
        "module": "algorithms.alg3_evidence",
        "classification": alg3_evidence.CLASSIFICATION,
        "run": alg3_evidence.run,
    },
    "evidence-sufficiency": {
        "name": alg3_evidence.ALGORITHM_NAME,
        "module": "algorithms.alg3_evidence",
        "classification": alg3_evidence.CLASSIFICATION,
        "run": alg3_evidence.run,
    },
    "4": {
        "name": alg4_blast_radius.ALGORITHM_NAME,
        "module": "algorithms.alg4_blast_radius",
        "classification": alg4_blast_radius.CLASSIFICATION,
        "run": alg4_blast_radius.run,
    },
    "blast-radius": {
        "name": alg4_blast_radius.ALGORITHM_NAME,
        "module": "algorithms.alg4_blast_radius",
        "classification": alg4_blast_radius.CLASSIFICATION,
        "run": alg4_blast_radius.run,
    },
    "5": {
        "name": alg5_uncertainty.ALGORITHM_NAME,
        "module": "algorithms.alg5_uncertainty",
        "classification": alg5_uncertainty.CLASSIFICATION,
        "run": alg5_uncertainty.run,
    },
    "uncertainty-propagation": {
        "name": alg5_uncertainty.ALGORITHM_NAME,
        "module": "algorithms.alg5_uncertainty",
        "classification": alg5_uncertainty.CLASSIFICATION,
        "run": alg5_uncertainty.run,
    },
    "6": {
        "name": collision_detection.ALGORITHM["name"],
        "module": "algorithms.collision_detection",
        "classification": collision_detection.ALGORITHM["classification"],
        "run": collision_detection.run,
    },
    "collision-detection": {
        "name": collision_detection.ALGORITHM["name"],
        "module": "algorithms.collision_detection",
        "classification": collision_detection.ALGORITHM["classification"],
        "run": collision_detection.run,
    },
    "7": {
        "name": volatility_forecasting.ALGORITHM["name"],
        "module": "algorithms.volatility_forecasting",
        "classification": volatility_forecasting.ALGORITHM["classification"],
        "run": volatility_forecasting.run,
    },
    "volatility-forecasting": {
        "name": volatility_forecasting.ALGORITHM["name"],
        "module": "algorithms.volatility_forecasting",
        "classification": volatility_forecasting.ALGORITHM["classification"],
        "run": volatility_forecasting.run,
    },
    "8": {
        "name": control_survivability.ALGORITHM["name"],
        "module": "algorithms.control_survivability",
        "classification": control_survivability.ALGORITHM["classification"],
        "run": control_survivability.run,
    },
    "control-survivability": {
        "name": control_survivability.ALGORITHM["name"],
        "module": "algorithms.control_survivability",
        "classification": control_survivability.ALGORITHM["classification"],
        "run": control_survivability.run,
    },
    "9": {
        "name": source_integrity.ALGORITHM["name"],
        "module": "algorithms.source_integrity",
        "classification": source_integrity.ALGORITHM["classification"],
        "run": source_integrity.run,
    },
    "source-integrity": {
        "name": source_integrity.ALGORITHM["name"],
        "module": "algorithms.source_integrity",
        "classification": source_integrity.ALGORITHM["classification"],
        "run": source_integrity.run,
    },
    "10": {
        "name": coverage_optimizer.ALGORITHM["name"],
        "module": "algorithms.coverage_optimizer",
        "classification": coverage_optimizer.ALGORITHM["classification"],
        "run": coverage_optimizer.run,
    },
    "coverage-optimizer": {
        "name": coverage_optimizer.ALGORITHM["name"],
        "module": "algorithms.coverage_optimizer",
        "classification": coverage_optimizer.ALGORITHM["classification"],
        "run": coverage_optimizer.run,
    },
    "claim-evidence": {
        "name": claim_evidence.ALGORITHM["name"],
        "module": "algorithms.claim_evidence",
        "classification": claim_evidence.ALGORITHM["classification"],
        "run": claim_evidence.run,
    },
    # Pass 7 algorithms A-F (schema-v2 graph).
    "A": {
        "name": contradiction.ALGORITHM["name"],
        "module": "algorithms.contradiction",
        "classification": contradiction.ALGORITHM["classification"],
        "run": contradiction.run,
    },
    "contradiction": {
        "name": contradiction.ALGORITHM["name"],
        "module": "algorithms.contradiction",
        "classification": contradiction.ALGORITHM["classification"],
        "run": contradiction.run,
    },
    "B": {
        "name": change_propagation.ALGORITHM_NAME,
        "module": "algorithms.change_propagation",
        "classification": change_propagation.CLASSIFICATION,
        "run": change_propagation.run,
    },
    "change-propagation": {
        "name": change_propagation.ALGORITHM_NAME,
        "module": "algorithms.change_propagation",
        "classification": change_propagation.CLASSIFICATION,
        "run": change_propagation.run,
    },
    "C": {
        "name": divergence_engine.ALGORITHM_NAME,
        "module": "algorithms.divergence_engine",
        "classification": divergence_engine.CLASSIFICATION,
        "run": divergence_engine.run,
    },
    "cross-jurisdictional-divergence": {
        "name": divergence_engine.ALGORITHM_NAME,
        "module": "algorithms.divergence_engine",
        "classification": divergence_engine.CLASSIFICATION,
        "run": divergence_engine.run,
    },
    "D": {
        "name": evidence_integrity.ALGORITHM_NAME,
        "module": "algorithms.evidence_integrity",
        "classification": evidence_integrity.CLASSIFICATION,
        "run": evidence_integrity.run,
    },
    "evidence-integrity": {
        "name": evidence_integrity.ALGORITHM_NAME,
        "module": "algorithms.evidence_integrity",
        "classification": evidence_integrity.CLASSIFICATION,
        "run": evidence_integrity.run,
    },
    "E": {
        "name": blind_spot.ALGORITHM_NAME,
        "module": "algorithms.blind_spot",
        "classification": blind_spot.CLASSIFICATION,
        "run": blind_spot.run,
    },
    "blind-spot": {
        "name": blind_spot.ALGORITHM_NAME,
        "module": "algorithms.blind_spot",
        "classification": blind_spot.CLASSIFICATION,
        "run": blind_spot.run,
    },
    "F": {
        "name": adversarial.ALGORITHM_NAME,
        "module": "algorithms.adversarial",
        "classification": adversarial.CLASSIFICATION,
        "run": adversarial.run,
    },
    "adversarial": {
        "name": adversarial.ALGORITHM_NAME,
        "module": "algorithms.adversarial",
        "classification": adversarial.CLASSIFICATION,
        "run": adversarial.run,
    },
}

__all__ = ["ALGORITHMS"]
