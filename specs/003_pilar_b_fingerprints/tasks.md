# Tareas Atómicas SDD: 003_pilar_b_fingerprints
## Sprint 2, Dev 3 (Joan Riveros)

> **Regla de Cierre**: Prohibido marcar `[x]` sin que su prueba esté en verde.

- [x] `[DEV3-2.2]` [RF: REQ-B-UBI-01, REQ-B-UBI-02, REQ-B-EVT-01, REQ-B-EVT-02, REQ-B-EVT-03, REQ-B-ERR-01, REQ-B-ERR-02, REQ-B-ERR-03] Implementar `soft_tanimoto`, `ecfp4_fingerprint` y `rank_candidates` en `src/models/fingerprints/tanimoto_ranker.py`.
  *Dependencias*: `CandidateRecord` (SPEC-002). *DoD*: `tests/test_tanimoto_ranker.py` en verde.

- [ ] `[DEV3-2.1]` (PARCIAL: wrapper y pruebas hechos; falta backend MIST real) [RF: REQ-B-ERR-02] Interfaz `FingerprintPredictor` y envoltorio `MistPredictor` en `src/models/fingerprints/mist_predictor.py`, con predictor falso en pruebas. Sin pesos reales.
  *Dependencias*: `SpectrumRecord`. *DoD*: `tests/test_mist_predictor.py` en verde. **Pesos MIST pendientes de confirmación.**

- [ ] `[DEV3-2.3]` BLOQUEADA: decisión de licencia (SIRIUS 6) y de uso offline (CSI:FingerID). No implementar hasta autorización.

- [ ] `[DEV3-2.4]` BLOQUEADA: requiere índice real de candidatos (Octavio) y fusión de Pilar A + B (Leonardo).
