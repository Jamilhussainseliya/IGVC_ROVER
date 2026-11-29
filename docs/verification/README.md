# Verification artifacts

Current [Phase 01 report](phase01_report.md), [JUnit](phase01_pytest.xml), [environment](phase01_environment.json), [artifact checks](phase01_artifacts.json) and [updated tree](phase01_tree.txt) distinguish available-camera success from blocked Logitech/ROS verification and failed MSMF checks. Phase 00 artifacts below remain historical snapshots; their old Git-identity blocker was resolved by baseline c036e91.

[requirements_to_tests.csv](requirements_to_tests.csv) maps every defined requirement to components, phases and planned tests. [test_catalog.yaml](test_catalog.yaml) contains definitions only, with no implied execution. planned_evidence identifies the required evidence class, not an achieved result. Empty evidence_reference means no runtime result is supplied. Actual Phase 00 DOCUMENT results are in phase00_validation.json and phase00_report.md. Runtime/hardware tests remain NOT RUN. [Environment inspection](environment_2026-11-26.md).

Future reports record test/requirement IDs, status, source/config revision, backend and artifacts. Never label replay, mock or simulation evidence as physical. Conditional Git-identity blockers are reported separately from documentation completion.
