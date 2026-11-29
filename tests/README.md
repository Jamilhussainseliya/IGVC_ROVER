# Test reservations

Phase 01 implements 49 mock/local-video cases under unit/vision and integration/vision. They test configuration, frames, source failures/reconnects, timing, video round trips, recorder state, preview controls, cleanup and import isolation, with no physical device opening. Run `.venv-win/Scripts/python.exe -B -m pytest -q`. The Phase 00 reservations below remain historical; acceptance/fixtures robot tests are still reserved.

unit/, integration/, acceptance/ and fixtures/ contain no robot tests yet. [TEST_PLAN.md](../TEST_PLAN.md) and the [test catalog](../docs/verification/test_catalog.yaml) define future work. Phase 00 runs the structural validator in tools/ only. A planned test is NOT RUN until evidence exists; physical results require explicit authorization and actual measurements.
