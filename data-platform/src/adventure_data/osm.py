"""Bounded Overpass JSON snapshots. No automatic calls to community servers."""
import json
from datetime import datetime, timezone
from hashlib import sha256
from math import radians, sin, cos, asin, sqrt
from .models import validate_coordinates, stable_json

ROADS = set("primary secondary tertiary residential unclassified service track".split())
SURFACES = {"asphalt":"paved", "concrete":"paved", "paved":"paved",
            "gravel":"unpaved", "dirt":"unpaved", "unpaved":"unpaved", "ground":"unpaved"}

def distance(a, b):
    x, y = map(radians, a)
    u, v = map(radians, b)
    h = sin((v-y)/2)**2 + cos(y)*cos(v)*sin((u-x)/2)**2
    return 12742 * asin(sqrt(min(1, h)))

def transform(snapshot, timestamp, synthetic=False):
    instant = datetime.fromisoformat(timestamp)
    if not instant.tzinfo or instant > datetime.now(timezone.utc):
        raise ValueError("require a historical timestamp with zone")
    rows = snapshot["elements"]
    if not isinstance(rows, list) or not 0 < len(rows) <= 100000 or "remark" in snapshot:
        raise ValueError("empty, partial or oversized snapshot")
    source = "synthetic" if synthetic else "© OpenStreetMap contributors"
    batch = sha256((source + timestamp + stable_json(rows)).encode()).hexdigest()
    evidence = dict(source=source, license="internal-demo" if synthetic else "ODbL-1.0",
                    retrieved_at=instant.astimezone(timezone.utc).isoformat(), batch=batch,
                    schema_version=1, confidence="unverified")
    bronze, nodes, pois, edges = {}, {}, [], []
    for row in rows:
        kind, key = row["type"], row["id"]
        if type(key) != int or key <= 0 or kind not in ("node", "way"):
            raise ValueError("only positive node and way ids supported")
        ref = f"{kind}/{key}"
        if ref in bronze:
            raise ValueError("duplicate entity")
        bronze[ref] = dict(evidence, ref=ref, payload=stable_json(row), status="received")
        if kind != "node":
            continue
        lat, lon = row["lat"], row["lon"]
        validate_coordinates(lat, lon)
        if not (5 <= lat <= 9 and -77.5 <= lon <= -73.5):
            raise ValueError("outside pilot bounding box")
        nodes[key] = [float(lon), float(lat)]
        tags = row.get("tags", {})
        category = "fuel" if tags.get("amenity") == "fuel" else tags.get("tourism")
        if category in ("fuel","hotel","camp_site","viewpoint","attraction","hostel"):
            pois.append(dict(ref=ref, node=key, coordinates=nodes[key], category=category,
                             name=tags.get("name") or ref, availability="unknown"))
    for row in rows:
        tags = row.get("tags", {})
        if row["type"] != "way" or tags.get("highway") not in ROADS:
            continue
        ids = row["nodes"]
        if len(ids)<2 or any(type(i)!=int or i not in nodes for i in ids):
            raise ValueError("incomplete way")
        access = [tags[k] for k in ("access","vehicle","motor_vehicle","motorcycle") if k in tags]
        allowed = bool(access) and all(v in ("yes","designated") for v in access)
        restricted = any("conditional" in k or k.startswith("oneway:") for k in tags)
        direction = tags.get("oneway","yes" if tags.get("junction")=="roundabout" else "no")
        for i,(a,b) in enumerate(zip(ids,ids[1:])):
            km = distance(nodes[a],nodes[b])
            if not 0 < km <= 5:
                raise ValueError("degenerate or discontinuous edge")
            if not allowed or restricted or direction not in ("yes","no","-1"):
                continue
            for start,end in [(a,b),(b,a)]:
                if (direction=="yes" and start==b) or (direction=="-1" and start==a):
                    continue
                edges.append(dict(ref=f"way/{row['id']}/{i}/{start}", start=start, end=end,
                                  geometry=[nodes[start],nodes[end]], km=km, access="tagged",
                                  surface=SURFACES.get(tags.get("surface"),"unknown")))
    return dict(evidence=evidence, bronze=list(bronze.values()), pois=pois, edges=edges)
