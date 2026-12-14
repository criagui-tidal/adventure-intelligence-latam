import pytest
from adventure_data.models import normalize_poi, validate_coordinates

def test_normalized_poi_is_stable():
    args = ("node/123", "  Fuel Station ", 6.2442, -75.5812, "Fuel", "OSM", "ODbL-1.0", "2026-12-14T00:00:00Z")
    result = normalize_poi(*args)
    assert result["name"] == "Fuel Station"
    assert result["category"] == "fuel"
    assert normalize_poi(*args)["poi_id"] == result["poi_id"]

def test_rejects_invalid_coordinates():
    with pytest.raises(ValueError):
        validate_coordinates(91, 10)

def test_rejects_unlicensed_source():
    with pytest.raises(ValueError):
        normalize_poi("1", "Place", 6.0, -75.0, "fuel", "OSM", "", "2026-12-14T00:00:00Z")

def test_rejects_naive_timestamp():
    with pytest.raises(ValueError):
        normalize_poi("1", "Place", 6.0, -75.0, "fuel", "OSM", "ODbL", "2026-12-14T00:00:00")
