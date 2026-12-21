"""Explainable camera-specific congestion heuristic."""


def estimate_congestion(counts, moderate_threshold=8, heavy_threshold=16):
    """Return summary statistics; thresholds are scene-specific vehicle counts."""
    values = list(counts)
    average = sum(values) / len(values) if values else 0.0
    maximum = max(values, default=0)
    state = "Heavy" if maximum >= heavy_threshold else "Moderate" if maximum >= moderate_threshold else "Fluid"
    return {"average_detections_per_frame": round(average, 2), "maximum_vehicle_count": maximum,
            "congestion": state, "thresholds": {"moderate": moderate_threshold, "heavy": heavy_threshold}}
