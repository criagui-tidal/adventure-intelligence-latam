"""Offline preview only. Every returned coordinate belongs to a source edge."""
import heapq
import re
import unicodedata
from collections import defaultdict
from hashlib import sha256
from .models import stable_json

def fold(value):
    return unicodedata.normalize("NFKD",value).encode("ascii","ignore").decode().lower()

def shortest(graph, start, end, dirt, limit):
    queue = [(0,0,start)]
    parent = {}
    best = {start:0}
    while queue:
        cost,km,node = heapq.heappop(queue)
        if cost != best[node]:
            continue
        if node == end:
            path = []
            while node != start:
                edge = parent[node]
                path.append(edge)
                node = edge["start"]
            return path[::-1]
        for e in graph[node]:
            target = e["end"]
            penalty = {"paved":dirt,"unpaved":1-dirt,"unknown":1}[e["surface"]]
            score = cost + e["km"]*(1+penalty)
            length = km + e["km"]
            if score < best.get(target,float("inf")) and length <= limit:
                best[target] = score
                parent[target] = e
                heapq.heappush(queue,(score,length,target))
    raise ValueError("No eligible path within limits")

def plan(data, request):
    if not isinstance(request,dict):
        raise ValueError("JSON object required")
    prompt = request.get("message")
    bike = request.get("motorcycle")
    for value,maximum in [(prompt,1000),(bike,100)]:
        if not isinstance(value,str) or not value.strip() or len(value)>maximum:
            raise ValueError("message and motorcycle required")
    def number(key, low, high, default):
        v = request.get(key,default)
        if type(v)!=int or not low<=v<=high:
            raise ValueError("invalid "+key)
        return v
    text = fold(prompt)
    def extract(pattern, fallback):
        m = re.search(pattern,text)
        return int(m[1]) if m else fallback
    days = number("days",1,7,extract(r"(\d+)\s*[- ]?(?:days?|dias?)\b",1))
    dirt = number("unpaved",0,100,extract(r"(\d+)\s*%",50))
    fuel = number("fuelKm",1,600,extract(r"(?:fuel|gasolina)\D{0,24}(\d+)\s*km",150))
    daily = number("dailyKm",1,600,200)
    pois = {p["node"]:p for p in data["pois"]}
    stops = request.get("stops")
    if stops is None:
        hits = []
        for p in pois.values():
            name = fold(p["name"])
            if name:
                hits.extend((m.start(),p["node"]) for m in re.finditer(r"\b"+re.escape(name)+r"\b",text))
        stops = [i for _,i in sorted(hits)]
    if (not isinstance(stops,list) or len(stops)!=days+1 or
        any(type(n)!=int or n not in pois for n in stops) or
        any(x==y for x,y in zip(stops,stops[1:]))):
        raise ValueError("Specify a start and one distinct next destination per day")
    graph = defaultdict(list)
    for edge in data["edges"]:
        graph[edge["start"]].append(edge)
    features, itinerary = [], []
    total = 0
    for day,(start,end) in enumerate(zip(stops,stops[1:]),1):
        path = shortest(graph,start,end,dirt/100,min(daily,fuel-total))
        km = sum(e["km"] for e in path)
        total += km
        if total>fuel or km>daily:
            raise ValueError("Distance limit exceeded")
        surfaces = {s:round(sum(e["km"] for e in path if e["surface"]==s),4)
                    for s in ("paved","unpaved","unknown")}
        itinerary.append(dict(day=day,start=pois[start]["name"],end=pois[end]["name"],
                              km=round(km,3),surfaceKm=surfaces,
                              pois=[pois[e["end"]] for e in path if e["end"] in pois]))
        features.append(dict(type="Feature",properties=dict(day=day,navigationSafe=False,
            refs=[e["ref"] for e in path],**data["evidence"]),
            geometry=dict(type="LineString",coordinates=[path[0]["geometry"][0]]+
                          [e["geometry"][1] for e in path])))
    result = dict(status="unverified",gpxAllowed=False,evidence=data["evidence"],
        motorcycle=bike,requestedUnpaved=dirt,fuelKm=fuel,dailyKm=daily,
        itinerary=itinerary,km=round(total,3),geojson=dict(type="FeatureCollection",features=features),
        warnings=["Assumes a full tank. No confirmed refueling.",
                  "Access, road conditions, weather, elevation and riding time unverified.",
                  "Surface preference is approximate. Motorcycle suitability has not been assessed."])
    result["id"] = sha256(stable_json(result).encode()).hexdigest()
    return result
