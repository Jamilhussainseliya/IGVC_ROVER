# acquisition

Phase 01 now implements CameraSource, VideoSource, MockSource and bounded discovery. Device construction is explicit/lazy; imports open nothing. Native camera calls run in a worker process with deadlines. See [usage](../README.md) and [contracts](../../docs/interfaces/perception_contracts.md). The Phase 00 note below is historical.

Reserved responsibility: Live Logitech USB, recorded video, disconnect, timestamp and EOF adapters (B01).

Phase 00 documentation only. Follow the [portable contract](../../docs/interfaces/perception_contracts.md); no ROS imports, implicit hardware access or model retrieval.
