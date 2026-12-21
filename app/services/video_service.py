"""Sequential OpenCV video analysis and CSV export."""
import csv
import os
import time
from collections import Counter

import cv2

from app.services.congestion_service import estimate_congestion


def analyze_video(input_path, output_path, csv_path, detector, use_tracking=True):
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        cap.release()
        raise ValueError("OpenCV could not open this video.")
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 0)
    count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width, height = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if width <= 0 or height <= 0:
        cap.release()
        raise ValueError("Video has invalid frame dimensions.")
    fps = fps if fps > 0 else 25.0
    writer = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    if not writer.isOpened():
        cap.release()
        raise RuntimeError("OpenCV MP4V output codec is unavailable.")
    tracker = None
    tracking = False
    if use_tracking:
        try:
            from deep_sort_realtime.deepsort_tracker import DeepSort
            tracker = DeepSort(max_age=30)
            tracking = True
        except ImportError:
            pass
    frame_counts, unique_ids = [], set()
    started, processed = time.perf_counter(), 0
    try:
        with open(csv_path, "w", newline="", encoding="utf-8") as stream:
            rows = csv.writer(stream)
            rows.writerow(["frame", "timestamp_seconds", "track_id", "class", "confidence", "x1", "y1", "x2", "y2"])
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                detections = detector.detect(frame)
                frame_counts.append(len(detections))
                moderate = int(os.getenv("CONGESTION_MODERATE", "8"))
                heavy = int(os.getenv("CONGESTION_HEAVY", "16"))
                state = "Heavy" if len(detections) >= heavy else "Moderate" if len(detections) >= moderate else "Fluid"
                cv2.putText(frame, f"Experimental congestion: {state} ({len(detections)} vehicles)",
                            (16, 32), cv2.FONT_HERSHEY_SIMPLEX, .65, (0, 220, 255), 2, cv2.LINE_AA)
                track_map = {}
                if tracker:
                    candidates = [([*map(float, d["bbox"][:2]),
                                   d["bbox"][2]-d["bbox"][0], d["bbox"][3]-d["bbox"][1]],
                                   d["confidence"], d["class"]) for d in detections]
                    tracks = tracker.update_tracks(candidates, frame=frame)
                    for track in tracks:
                        if track.is_confirmed() and not track.is_deleted():
                            track_map[track.track_id] = track
                    for d in detections:
                        best = None
                        cx = (d["bbox"][0] + d["bbox"][2]) / 2
                        cy = (d["bbox"][1] + d["bbox"][3]) / 2
                        for tid, tr in track_map.items():
                            l, t, r, b = tr.to_ltrb()
                            if l <= cx <= r and t <= cy <= b:
                                best = tid
                                break
                        d["track_id"] = best
                        if best is not None:
                            unique_ids.add(str(best))
                for d in detections:
                    x1, y1, x2, y2 = d["bbox"]
                    label = d["class"] + (f' ID:{d["track_id"]}' if d.get("track_id") else "")
                    cv2.putText(frame, label, (int(x1), max(20, int(y1)-8)), cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 255, 0), 2)
                    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                    rows.writerow([processed, round(processed/fps, 3), d.get("track_id") or "", d["class"],
                                   round(d["confidence"], 4), *[round(v, 1) for v in d["bbox"]]])
                writer.write(frame)
                processed += 1
    finally:
        cap.release()
        writer.release()
    elapsed = time.perf_counter() - started
    summary = estimate_congestion(frame_counts, int(os.getenv("CONGESTION_MODERATE", "8")),
                                  int(os.getenv("CONGESTION_HEAVY", "16")))
    summary.update({"frames_processed": processed, "source_frames": count, "source_fps": round(fps, 2),
                    "resolution": f"{width}x{height}", "processing_seconds": round(elapsed, 3),
                    "processing_fps": round(processed/elapsed, 2) if elapsed else 0,
                    "total_unique_vehicles": len(unique_ids) if tracking else None,
                    "tracking_enabled": tracking, "csv_path": csv_path, "video_path": output_path,
                    "vehicle_counts": dict(Counter())})
    return summary
