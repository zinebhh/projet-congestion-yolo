# Architecture

`run.py` is the supported presentation entry point and builds Flask through `create_app()`. Routes validate uploads, assign UUID filenames, and delegate vision work to services. `DetectionService` lazily caches the Ultralytics model, filters by model class names, and shares inference across both workflows. `video_service` owns OpenCV capture/writer cleanup, optional Deep SORT association, annotations and CSV rows. `congestion_service` calculates observed frame counts and applies configurable, camera-dependent thresholds. SQLite stores completed analysis summaries under `instance/`.

Inputs and outputs are served only by filename from configured output storage. Upload size, model, confidence, image size, device, storage paths and thresholds are environment configurable. Existing legacy Flask modules and UI assets remain in the repository for reference; the new reliable demo path is `python run.py`.
