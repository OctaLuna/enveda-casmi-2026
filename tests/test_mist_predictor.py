"""Unit tests for the MIST fingerprint predictor wrapper (SPEC-003, DEV3-2.1)."""

import numpy as np
import pytest

from src.data.spectrum_parser import SpectrumRecord
from src.models.fingerprints.mist_predictor import MistPredictor
from src.models.fingerprints.tanimoto_ranker import ECFP4_FP_SIZE


class FakeBackend:
    """Stands in for the real MIST model; returns a fixed vector and records calls."""

    def __init__(self, output: np.ndarray):
        self.output = output
        self.calls: list[str] = []

    def predict(self, spectrum: SpectrumRecord) -> np.ndarray:
        self.calls.append(spectrum.spectrum_id)
        return self.output


@pytest.fixture
def spectrum() -> SpectrumRecord:
    return SpectrumRecord(
        molecule_id="mol_001",
        spectrum_id="spec_001",
        ms2_mzs=[91.05, 105.07, 165.09],
        ms2_normalized_intensities=[0.4, 0.3, 1.0],
        precursor_mz=300.12,
        adduct="[M+H]+",
        collision_energy_ev=30.0,
    )


def test_predict_delegates_to_backend_and_returns_vector(spectrum):
    expected = np.linspace(0.0, 1.0, ECFP4_FP_SIZE)
    backend = FakeBackend(expected)

    result = MistPredictor(backend).predict_fingerprint(spectrum)

    assert backend.calls == ["spec_001"]
    assert result.shape == (ECFP4_FP_SIZE,)
    np.testing.assert_allclose(result, expected)


def test_predict_rejects_wrong_dimension(spectrum):
    backend = FakeBackend(np.zeros(ECFP4_FP_SIZE + 1))

    with pytest.raises(ValueError):
        MistPredictor(backend).predict_fingerprint(spectrum)


def test_predict_rejects_non_finite_values(spectrum):
    output = np.zeros(ECFP4_FP_SIZE)
    output[10] = np.nan
    backend = FakeBackend(output)

    with pytest.raises(ValueError):
        MistPredictor(backend).predict_fingerprint(spectrum)


def test_predict_clips_values_to_unit_interval(spectrum):
    output = np.full(ECFP4_FP_SIZE, 1.5)
    output[0] = -0.2
    backend = FakeBackend(output)

    result = MistPredictor(backend).predict_fingerprint(spectrum)

    assert result.min() >= 0.0
    assert result.max() <= 1.0
