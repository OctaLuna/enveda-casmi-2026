"""Soft Tanimoto ranking of candidate structures against predicted fingerprints.

Predicted fingerprints (for example from MIST) are continuous vectors. The soft
Tanimoto similarity reduces to the standard Tanimoto coefficient when both
vectors are binary. Candidate fingerprints are ECFP4 bit vectors, with the same
radius and size as the structural splits in ``src/data/splitter.py``.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from functools import lru_cache
from typing import Any

import numpy as np

from src.data.candidate_db import CandidateRecord
from src.data.splitter import ECFP4_FP_SIZE, ECFP4_RADIUS
from src.models.interfaces import CandidatePrediction

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def _ecfp4_generator() -> Any:
    from rdkit.Chem import rdFingerprintGenerator

    return rdFingerprintGenerator.GetMorganGenerator(
        radius=ECFP4_RADIUS, fpSize=ECFP4_FP_SIZE
    )


def soft_tanimoto(predicted: np.ndarray, reference: np.ndarray) -> float:
    """Return the soft Tanimoto similarity between two vectors of equal length.

    Computes ``dot / (|p|^2 + |r|^2 - dot)``. Returns 0.0 when the denominator is zero.

    Raises:
        ValueError: If the vectors have different shapes.
    """
    predicted = np.asarray(predicted, dtype=float)
    reference = np.asarray(reference, dtype=float)
    if predicted.shape != reference.shape:
        raise ValueError(
            f"Fingerprint dimension mismatch: {predicted.shape} vs {reference.shape}"
        )

    dot = float(np.dot(predicted, reference))
    denominator = (
        float(np.dot(predicted, predicted) + np.dot(reference, reference)) - dot
    )
    if denominator == 0.0:
        return 0.0
    return dot / denominator


def ecfp4_fingerprint(smiles: str) -> np.ndarray | None:
    """Return the ECFP4 bit vector (2048 bits) for a SMILES, or None if unparseable."""
    from rdkit import Chem

    molecule = Chem.MolFromSmiles(smiles.strip())
    if molecule is None:
        return None
    return _ecfp4_generator().GetFingerprintAsNumPy(molecule).astype(np.uint8)


def rank_candidates(
    predicted: np.ndarray,
    candidates: Sequence[CandidateRecord],
    k: int = 25,
) -> list[CandidatePrediction]:
    """Rank candidates by soft Tanimoto similarity to a predicted fingerprint.

    Candidates sharing an InChIKey14 are kept once. Ties are broken by SMILES so
    the output is deterministic. Candidates whose SMILES cannot be parsed are
    skipped with a warning.

    Args:
        predicted: Predicted fingerprint vector, length ``ECFP4_FP_SIZE``.
        candidates: Candidate records, typically from ``CandidateDatabase.get_candidates``.
        k: Maximum number of ranked candidates to return.

    Returns:
        Up to ``k`` ``CandidatePrediction`` items with one-based ranks.

    Raises:
        ValueError: If ``k`` is less than 1 or the predicted fingerprint has the wrong size.
    """
    if k < 1:
        raise ValueError(f"k must be at least 1, got {k}")

    predicted = np.asarray(predicted, dtype=float)
    if predicted.shape != (ECFP4_FP_SIZE,):
        raise ValueError(
            f"Predicted fingerprint must have {ECFP4_FP_SIZE} bits, got {predicted.shape}"
        )

    scored: dict[str, tuple[float, str]] = {}
    for candidate in candidates:
        if candidate.inchikey14 in scored:
            continue
        reference = ecfp4_fingerprint(candidate.smiles)
        if reference is None:
            logger.warning(
                "Skipping unparseable candidate SMILES: %s", candidate.smiles
            )
            continue
        score = soft_tanimoto(predicted, reference)
        scored[candidate.inchikey14] = (score, candidate.smiles)

    ordered = sorted(scored.values(), key=lambda item: (-item[0], item[1]))[:k]
    return [
        CandidatePrediction(smiles=smiles, score=score, rank=position)
        for position, (score, smiles) in enumerate(ordered, start=1)
    ]
