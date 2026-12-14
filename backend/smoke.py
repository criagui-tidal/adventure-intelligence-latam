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

from urllib.request import Request

payload = {"message":"4 days Medellín Mirador Campamento Posada Valle","motorcycle":"Himalayan 450"}
request = Request("http://127.0.0.1:5055/api/routes/plan",json.dumps(payload).encode(),
                  {"Content-Type":"application/json"})
with urlopen(request, timeout=10) as response:
    route = json.load(response)
assert len(route["itinerary"]) == 4
assert route["evidence"]["source"] == "synthetic"
assert get("/api/routes/"+route["id"]+"/geojson") == route["geojson"]
try:
    get("/api/routes/"+route["id"]+"/gpx")
except HTTPError as error:
    assert error.code == 409
else:
    raise AssertionError("unverified route export permitted")

import os
from pathlib import Path
if "RUNNER_TEMP" in os.environ:
    (Path(os.environ["RUNNER_TEMP"])/"preview-id").write_text(route["id"])
