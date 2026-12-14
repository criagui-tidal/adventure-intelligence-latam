# Adventure Intelligence LATAM

**Development preview only.** Synthetic roads, no approved GPX, no public hosting.

1. Start the [offline service and optional ASP.NET gateway](docs/planner.md).
2. Visit http://127.0.0.1:5056/ for the standard-library preview. For MapLibre, in frontend run npm install then npm run dev with Node 22. Set OFFLINE_DIRECT=1 to skip the gateway. Open http://127.0.0.1:3000. The map draws only the track without external tile requests.
3. For licensed sources see [snapshot ingestion](docs/osm.md). Cloud execution has not been validated.

The chat endpoint runs local rules. Foundry, live weather, navigation validation and Azure deployment remain pending. The following describes the original seed components.


## Implemented MVP (local)
- .NET 8 minimal API: health, routes preview, deterministic GeoJSON and blocked demo GPX.
- Seed routes for Antioquia explicitly labeled **demonstration-only** (not verified road tracks).
- Python data quality and transformation utilities with unit tests.
- Databricks notebook for Bronze → Silver → Gold Delta tables, plus a bundle with an opt-in job.
- Prompts, evaluation fixtures, CI checks and architecture decisions.

## Not yet connected
Microsoft Foundry agents, live OSM downloads, production route engine, external Azure storage and deployed Databricks jobs. These require provisioning, credentials, source evaluation and cost approval. **Do not use sample coordinates as navigation instructions.**

## Run the API
```bash
dotnet run --project backend/src/Adventure.Api
# GET http://localhost:5000/health (use port printed by dotnet)
# GET /api/routes/demo
# GET /api/routes/demo/geojson
# GET /api/routes/demo/gpx (409 by design)
```

## Run data tests
```bash
cd data-platform
python -m pip install -e '.[dev]'
pytest -q
```

## Databricks (manual, billable)
```bash
databricks auth login --host https://<workspace-host>
cd data-platform
databricks bundle validate -t dev
# After review only:
databricks bundle deploy -t dev
databricks bundle run -t dev adventure_seed_job
```
Set `catalog_name` and `schema_name` variables to existing Unity Catalog targets. The job uses tiny, synthetic records. No live OpenStreetMap data is loaded.

## Safety and provenance
Evidence must have a source, license, retrieval time and confidence. LLMs may summarize and plan but cannot fabricate roads, access, fuel or weather. Routing and export require deterministic validation.
