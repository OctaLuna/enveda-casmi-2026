"""Unit tests for soft Tanimoto similarity and candidate ranking (SPEC-003)."""

import logging

import numpy as np
import pytest
from rdkit import Chem

from src.data import splitter
from src.data.candidate_db import CandidateRecord
from src.models.fingerprints import tanimoto_ranker
from src.models.fingerprints.tanimoto_ranker import (
    ecfp4_fingerprint,
    rank_candidates,
    soft_tanimoto,
)

ETHANOL = "CCO"
METHANOL = "CO"
CAFFEINE = "Cn1cnc2c1c(=O)n(c(=O)n2C)C"


def _record(smiles: str, inchikey14: str) -> CandidateRecord:
    return CandidateRecord(
        inchikey14=inchikey14,
        smiles=smiles,
        formula="",
        exact_mass=0.0,
        sources=["PubChem"],
    )


def test_soft_tanimoto_identical_vectors_is_one():
    vector = np.array([1.0, 0.0, 1.0, 1.0])
    assert soft_tanimoto(vector, vector) == pytest.approx(1.0)


def test_soft_tanimoto_disjoint_binary_vectors_is_zero():
    assert soft_tanimoto(
        np.array([1.0, 1.0, 0.0, 0.0]), np.array([0.0, 0.0, 1.0, 1.0])
    ) == pytest.approx(0.0)


def test_soft_tanimoto_known_binary_value():
    # dot=1, |a|²=2, |b|²=2 -> 1 / (2 + 2 - 1) = 1/3
    value = soft_tanimoto(
        np.array([1.0, 1.0, 0.0, 0.0]), np.array([1.0, 0.0, 1.0, 0.0])
    )
    assert value == pytest.approx(1.0 / 3.0)


def test_soft_tanimoto_zero_vectors_returns_zero():
    zeros = np.zeros(8)
    assert soft_tanimoto(zeros, zeros) == 0.0


def test_soft_tanimoto_rejects_dimension_mismatch():
    with pytest.raises(ValueError):
        soft_tanimoto(np.zeros(4), np.zeros(5))


def test_ecfp4_fingerprint_has_2048_bits_and_is_binary():
    fingerprint = ecfp4_fingerprint(ETHANOL)
    assert fingerprint is not None
    assert fingerprint.shape == (2048,)
    assert set(np.unique(fingerprint)).issubset({0, 1})


def test_ecfp4_fingerprint_invalid_smiles_returns_none():
    assert ecfp4_fingerprint("not_a_smiles(((") is None


def test_rank_candidates_puts_identical_structure_first():
    predicted = ecfp4_fingerprint(ETHANOL).astype(float)
    candidates = [
        _record(METHANOL, "AAAAAAAAAAAAAA"),
        _record(ETHANOL, "BBBBBBBBBBBBBB"),
        _record(CAFFEINE, "CCCCCCCCCCCCCC"),
    ]

    ranking = rank_candidates(predicted, candidates, k=3)

    assert ranking[0].smiles == ETHANOL
    assert ranking[0].rank == 1
    assert ranking[0].score == pytest.approx(1.0)
    assert [item.rank for item in ranking] == [1, 2, 3]
    scores = [item.score for item in ranking]
    assert scores == sorted(scores, reverse=True)


def test_rank_candidates_deduplicates_by_inchikey14():
    predicted = ecfp4_fingerprint(ETHANOL).astype(float)
    candidates = [
        _record(ETHANOL, "SAMEKEY14SAMEKE"),
        _record(ETHANOL, "SAMEKEY14SAMEKE"),
        _record(METHANOL, "OTHERKEY14OTHER"),
    ]

    ranking = rank_candidates(predicted, candidates, k=25)

    assert len(ranking) == 2
    assert len({item.smiles for item in ranking}) == 2


def test_rank_candidates_truncates_to_k():
    predicted = ecfp4_fingerprint(ETHANOL).astype(float)
    candidates = [_record(ETHANOL, f"KEY{i:011d}") for i in range(10)]
    candidates += [_record(METHANOL, f"OTH{i:011d}") for i in range(10)]

    assert len(rank_candidates(predicted, candidates, k=5)) == 5


def test_rank_candidates_ties_are_sorted_by_smiles():
    predicted = np.zeros(2048)
    candidates = [
        _record(METHANOL, "KEYAAAAAAAAAAA"),
        _record(ETHANOL, "KEYBBBBBBBBBBB"),
    ]

    ranking = rank_candidates(predicted, candidates, k=2)

    assert [item.smiles for item in ranking] == sorted([METHANOL, ETHANOL])


def test_rank_candidates_skips_unparseable_smiles():
    predicted = ecfp4_fingerprint(ETHANOL).astype(float)
    candidates = [
        _record("not_a_smiles(((", "BADKEY14BADKEY"),
        _record(ETHANOL, "GOODKEY14GOODK"),
    ]

    ranking = rank_candidates(predicted, candidates, k=25)

    assert [item.smiles for item in ranking] == [ETHANOL]


@pytest.mark.parametrize("bad_k", [0, -3])
def test_rank_candidates_rejects_non_positive_k(bad_k):
    with pytest.raises(ValueError):
        rank_candidates(np.zeros(2048), [], k=bad_k)


def test_rank_candidates_rejects_wrong_fingerprint_dimension():
    with pytest.raises(ValueError):
        rank_candidates(np.zeros(1024), [_record(ETHANOL, "KEYAAAAAAAAAAA")])


def test_rank_candidates_default_k_is_25():
    predicted = ecfp4_fingerprint(ETHANOL).astype(float)
    candidates = [_record(ETHANOL, f"KEY{i:011d}") for i in range(30)]

    assert len(rank_candidates(predicted, candidates)) == 25


def test_rank_candidates_logs_warning_for_unparseable_smiles(caplog):
    with caplog.at_level(logging.WARNING):
        rank_candidates(np.zeros(2048), [_record("not_a_smiles(((", "BADKEY14BADKEY")])

    assert "unparseable" in caplog.text


def test_ecfp4_fingerprint_matches_splitter_ecfp4():
    expected = splitter._ecfp4_generator().GetFingerprintAsNumPy(
        Chem.MolFromSmiles(CAFFEINE)
    )
    np.testing.assert_array_equal(ecfp4_fingerprint(CAFFEINE), expected)
    assert tanimoto_ranker.ECFP4_RADIUS == splitter.ECFP4_RADIUS
    assert tanimoto_ranker.ECFP4_FP_SIZE == splitter.ECFP4_FP_SIZE
