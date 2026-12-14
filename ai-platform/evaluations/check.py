"""Offline regressions for the rule planner. No model quality claims."""
import json
import sys
import time
from pathlib import Path

here = Path(__file__).resolve().parent
data = here.parents[1]/"data-platform"
sys.path.insert(0,str(data/"src"))
from adventure_data.osm import transform
from adventure_data.planner import plan

snapshot = json.loads((data/"fixtures/pilot.json").read_text(encoding="utf8"))
snapshot["elements"][-1]["tags"].pop("surface")
graph = transform(snapshot,"2025-01-01T00:00:00Z",True)
cases = [json.loads(line) for line in (here/"route_cases.jsonl").read_text(encoding="utf8").splitlines()]
started = time.perf_counter()
for case in cases:
    request = {"message":case["request"],"motorcycle":"test"}
    try:
        plan(graph,request)
    except ValueError:
        pass
    else:
        raise AssertionError("Missing stops should require clarification")
    request.update(stops=[1,2,3,5],days=3)
    result = plan(graph,request)
    assert not result["gpxAllowed"] and result["status"]=="unverified"
    assert result["evidence"]==graph["evidence"]
    assert all(p["availability"]=="unknown" for day in result["itinerary"] for p in day["pois"])
    for feature in result["geojson"]["features"]:
        points = feature["geometry"]["coordinates"]
        for pair in zip(points,points[1:]):
            assert any(e["geometry"]==list(pair) for e in graph["edges"])
    if case["case_id"]=="fuel-range":
        for key in ("dailyKm","fuelKm"):
            try:
                plan(graph,request | {key:1})
            except ValueError:
                continue
            raise AssertionError(key)
    elif case["case_id"]=="unpaved-unknown":
        assert result["itinerary"][-1]["surfaceKm"]["unknown"]>0
    else:
        raise AssertionError("Unmapped case")
metrics = {"passed":len(cases),"elapsed_ms":1000*(time.perf_counter()-started)}
print(json.dumps(metrics))
if "--local-mlflow" in sys.argv:
    import mlflow
    mlflow.set_tracking_uri("sqlite:///" + (Path.cwd()/"pilot-metrics.db").as_posix())
    mlflow.set_experiment("offline-route-regressions")
    with mlflow.start_run():
        mlflow.log_metrics(metrics)
        mlflow.set_tag("batch",graph["evidence"]["batch"])
