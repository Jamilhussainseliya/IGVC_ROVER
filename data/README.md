# Local assets and provenance

Phase 01 adds ignored captures/ containing PNG images/provenance JSON, and local test AVI/JSONL recordings. Mock and physical camera provenance remain distinct. Artifact hashes/results are tracked in docs/verification/phase01_artifacts.json. .venv-win and data/runs development caches are local/ignored. No model assets are downloaded. The Phase 00 note below is historical.

recordings/, calibration/, maps/, models/ and runs/ reserve local assets. Generated contents are ignored; no recordings/models are downloaded or created in Phase 00. Approved fixtures/manifests can be explicitly versioned later. Record source, capture time/domain, backend, device/calibration/model revision, checksum and applicable usage terms. Maps are optional runtime/recorded assets, not an assumed predefined course map. Model files must be local for missions; no runtime fetching.
