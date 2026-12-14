# Local pilot

From data-platform run PYTHONPATH=src python -m adventure_data.server (PowerShell: $env:PYTHONPATH='src' then python -m adventure_data.server). From the repository root run dotnet run --project backend/src/Adventure.Api --urls http://127.0.0.1:5055. Use only on loopback. Port 5056 supports direct offline testing without .NET.

GET /api/destinations or /api/destinations/1. POST /api/routes/plan or /api/agents/chat (offline rule mode) with Content-Type application/json:

    {"message":"4 días Medellín Mirador Campamento Posada Valle 50% gasolina 200 km","motorcycle":"Himalayan 450","dailyKm":100}

Explicit days, stops (ordered integer node IDs), unpaved and fuelKm override parsed values. Use one start and one endpoint per day. GET /api/routes/{id} or append /geojson. Last 64 plans in memory. /gpx returns 409. Names are matched literally after accent folding. No AI or external calls. Only use synthetic or public inputs. No tenant isolation.

For real input supply --snapshot file.json --retrieved-at ISO_TIMESTAMP per docs/osm.md. Use only supported, complete exports. Weighted Dijkstra favors requested surfaces but does not optimize percentages or search all feasible multi-day combinations. No confirmed fuel stops, so range covers the entire trip. Unknown access is excluded. GraphHopper or Valhalla with motorcycle restrictions and independent legal, weather and fuel checks should precede any navigation release. OSRM would need custom profiles. The current small graph supports deterministic offline tests without hosting tiles or routing servers.

For the zero-dependency browser preview open http://127.0.0.1:5056/ directly from the source checkout. The canvas shows relative coordinates without a basemap. Never expose this development server publicly.
