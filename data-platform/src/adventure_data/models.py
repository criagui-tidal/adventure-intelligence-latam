"""Small deterministic ingestion utilities; Spark transforms are in notebooks."""
from datetime import datetime, timezone
from typing import Any
import hashlib
import json

VALID_SURFACES = {"asphalt", "paved", "gravel", "dirt", "unpaved", "unknown"}

def validate_coordinates(lat: float, lon: float) -> None:
    if any(type(v) not in (int, float) for v in (lat, lon)):
        raise ValueError("numeric coordinates required")
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("coordinates out of range")

def normalize_poi(source_id: str, name: str, lat: float, lon: float, category: str,
                  source: str, license_name: str, retrieved_at: str) -> dict[str, Any]:
    if not all([source_id.strip(), name.strip(), category.strip(), source.strip(), license_name.strip()]):
        raise ValueError("source_id, name, category, source and license are required")
    validate_coordinates(lat, lon)
    instant = datetime.fromisoformat(retrieved_at.replace("Z", "+00:00"))
    if instant.tzinfo is None:
        raise ValueError("retrieved_at must include timezone")
    key = hashlib.sha256(f"{source}:{source_id}".encode()).hexdigest()[:24]
    return {
        "poi_id": key, "source_id": source_id, "name": name.strip(),
        "latitude": lat, "longitude": lon, "category": category.strip().lower(),
        "source": source, "license": license_name,
        "retrieved_at": instant.astimezone(timezone.utc).isoformat()
    }

def stable_json(record: dict[str, Any]) -> str:
    return json.dumps(record, sort_keys=True, ensure_ascii=False)
