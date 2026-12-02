# Especificación SDD: 003_pilar_b_fingerprints
## Predicción de Fingerprints y Ranking Tanimoto (Pilar B, Dev 3)

> **ID de Especificación**: `SPEC-003`
> **Estado**: En construcción
> **Área**: Pilar B, Dev 3 (Joan Riveros)
> **Depende de**: `SPEC-002` (`candidate_db.py`, `formula_estimator.py`)

---

## 1. Propósito y Alcance

### 1.1 Dentro de alcance
- Ranking de candidatos por similitud Tanimoto blanda entre un fingerprint predicho y los fingerprints ECFP4 de los candidatos (DEV3-2.2).
- Interfaz del predictor MIST con implementación falsa para pruebas (DEV3-2.1, parcial).

### 1.2 Fuera de alcance
- Pesos reales de MIST y su descarga: requieren confirmación explícita y registro en `docs/DATA_SOURCES.md`.
- Puente COSMIC / SIRIUS / CSI:FingerID (DEV3-2.3): bloqueado por decisión de licencia y de uso offline.
- Evaluación MRR@25 en `Val-Clase2` (DEV3-2.4): bloqueada por el índice real de candidatos (Octavio) y por la fusión con Pilar A (Leonardo).

---

## 2. Requisitos en sintaxis EARS

### 2.1 Ubicuos
- **[REQ-B-UBI-01]**: El sistema debe calcular la similitud Tanimoto blanda como `dot(p, r) / (|p|² + |r|² − dot(p, r))`, devolviendo `0.0` cuando el denominador es cero.
- **[REQ-B-UBI-02]**: El sistema debe calcular el fingerprint de cada candidato como ECFP4 (radio 2, 2048 bits), igual que `src/data/splitter.py`.

### 2.2 Event-driven
- **[REQ-B-EVT-01]**: CUANDO se reciba un fingerprint predicho y una lista de candidatos, el sistema debe devolver hasta `k` candidatos (por defecto 25) ordenados por similitud descendente, con rango base 1.
- **[REQ-B-EVT-02]**: CUANDO dos candidatos tengan el mismo InChIKey14, el sistema debe conservar solo uno.
- **[REQ-B-EVT-03]**: CUANDO empate la similitud, el sistema debe ordenar por SMILES para que el resultado sea determinista.

### 2.3 Unwanted behavior
- **[REQ-B-ERR-01]**: SI un candidato tiene un SMILES que RDKit no puede parsear, ENTONCES el sistema debe omitirlo y registrar un aviso.
- **[REQ-B-ERR-02]**: SI el fingerprint predicho no tiene la misma dimensión que el fingerprint de referencia, ENTONCES el sistema debe lanzar `ValueError`.
- **[REQ-B-ERR-03]**: SI `k` es menor que 1, ENTONCES el sistema debe lanzar `ValueError`.

### 2.4 Estado
- **[REQ-B-STA-01]**: MIENTRAS el sistema opere en modo offline, no debe hacer llamadas de red.

---

## 3. Criterios de aceptación (DoD)
- `pytest tests/test_tanimoto_ranker.py tests/test_mist_predictor.py -v` finaliza con éxito.
- Ruff y Black pasan sobre `src/models/fingerprints/` y los tests nuevos.
- Ninguna tarea se marca `[x]` sin su prueba en verde.
