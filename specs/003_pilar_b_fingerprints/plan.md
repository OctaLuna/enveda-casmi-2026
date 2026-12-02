# Plan Técnico: 003_pilar_b_fingerprints

## 1. Componentes
- `src/models/fingerprints/tanimoto_ranker.py`
  - `soft_tanimoto(predicted: np.ndarray, reference: np.ndarray) -> float`
  - `ecfp4_fingerprint(smiles: str) -> np.ndarray | None` (ECFP4, 2048 bits, RDKit)
  - `rank_candidates(predicted: np.ndarray, candidates: Sequence[CandidateRecord], k: int = 25) -> list[CandidatePrediction]`
- `src/models/fingerprints/mist_predictor.py`
  - `class FingerprintPredictor(Protocol)`: `predict(spectrum: SpectrumRecord) -> np.ndarray`
  - `class MistPredictor`: envoltorio que delega en un predictor inyectado. Sin pesos reales en esta fase.
- Salida tipada: `CandidatePrediction` de `src/models/interfaces.py`, contrato compartido con Leonardo.

## 2. Decisiones
- **Tanimoto blanda**: permite comparar fingerprints continuos que predice MIST, y en binario coincide con Tanimoto estándar.
- **Dimensión 2048**: igual que el splitter. Si MIST usa otra dimensión, se parametriza y se documenta en `DATA_SOURCES.md`.
- **Sin dependencias de Octavio ni de Leonardo**: solo se importan tipos (`CandidateRecord`, `CandidatePrediction`, `SpectrumRecord`).

## 3. Pruebas
- Casos conocidos de Tanimoto (1.0 idénticos, 0.0 disjuntos, 1/3 en el ejemplo de la spec).
- Ranking: orden, deduplicación, rangos base 1, truncado a `k`, desempate determinista, SMILES inválidos.
- MIST falso: el envoltorio llama al predictor inyectado y valida la dimensión.
