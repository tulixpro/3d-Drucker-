import json
import hashlib
from pathlib import Path

def validate_profile(profile):
    errors = []
    if not isinstance(profile.get("name"), str) or not profile["name"].strip():
        errors.append("Profilname fehlt.")
    ranges = {
        "layer_height_mm": (0.05, 0.8),
        "nozzle_temp_c": (0, 350),
        "bed_temp_c": (0, 150),
        "print_speed_mm_s": (1, 500),
        "infill_percent": (0, 100),
        "fan_percent": (0, 100),
        "hotend_fan_percent": (0, 100),
        "electronics_fan_percent": (0, 100),
        "filament_diameter_mm": (1.0, 3.0),
    }
    for key, (low, high) in ranges.items():
        value = profile.get(key)
        if not isinstance(value, (int, float)) or not low <= value <= high:
            errors.append(f"{key}: Wert muss zwischen {low} und {high} liegen.")
    return errors

def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def save_profile(path, profile):
    errors = validate_profile(profile)
    if errors:
        raise ValueError("; ".join(errors))
    Path(path).write_text(json.dumps(profile, indent=2), encoding="utf-8")
