import json
from urllib.request import urlopen
from urllib.error import HTTPError

def get(path):
    with urlopen("http://127.0.0.1:5055" + path, timeout=5) as response:
        return json.load(response)

assert get("/health")["status"] == "healthy"
assert get("/api/routes/demo/geojson")["features"][0]["properties"]["navigationSafe"] is False
try:
    get("/api/routes/demo/gpx")
except HTTPError as error:
    assert error.code == 409
else:
    raise AssertionError("demo export permitted")
