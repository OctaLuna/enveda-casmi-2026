"""Wrapper around a neural fingerprint predictor (MIST interface, SPEC-003).

The wrapper only validates and normalises what a backend returns. Real MIST
weights are not loaded here: they need explicit approval and a licence entry in
docs/DATA_SOURCES.md before a backend is wired in.
"""

from __future__ import annotations

from typing import Protocol

import numpy as np

from src.data.spectrum_parser import SpectrumRecord
from src.models.fingerprints.tanimoto_ranker import ECFP4_FP_SIZE


class FingerprintPredictor(Protocol):
    """Anything that maps an MS/MS spectrum to a predicted fingerprint vector."""

    def predict(self, spectrum: SpectrumRecord) -> np.ndarray: ...


class MistPredictor:
    """Validates fingerprints returned by an injected backend."""

    def __init__(
        self, backend: FingerprintPredictor, fingerprint_size: int = ECFP4_FP_SIZE
    ) -> None:
        self._backend = backend
        self._fingerprint_size = fingerprint_size

    def predict_fingerprint(self, spectrum: SpectrumRecord) -> np.ndarray:
        """Return a predicted fingerprint with values clipped to [0, 1].

        Raises:
            ValueError: If the backend returns the wrong size or non-finite values.
        """
        raw = np.asarray(self._backend.predict(spectrum), dtype=float)
        if raw.shape != (self._fingerprint_size,):
            raise ValueError(
                f"Expected fingerprint of {self._fingerprint_size} bits, got {raw.shape}"
            )
        if not np.all(np.isfinite(raw)):
            raise ValueError("Predicted fingerprint contains non-finite values")
        return np.clip(raw, 0.0, 1.0)
