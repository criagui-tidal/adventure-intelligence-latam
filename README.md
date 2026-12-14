# Adventure Intelligence LATAM

A reference implementation of an agent-ready geospatial lakehouse for motorcycle routes in Latin America.

## Implemented MVP (local)
- .NET 8 minimal API: health, routes preview, deterministic GeoJSON and GPX exports.
- Seed routes for Antioquia explicitly labeled **demonstration-only** (not verified road tracks).
- Python data quality and transformation utilities with unit tests.
- Databricks notebook for Bronze → Silver → Gold Delta tables, plus a bundle with an opt-in job.
- Prompts, evaluation fixtures, CI checks and architecture decisions.

## Not yet connected
Microsoft Foundry agents, OSM/Overpass ingestion, production route engine, external Azure storage, deployed Databricks jobs and frontend. These require provisioning, credentials, source evaluation and cost approval. **Do not use sample coordinates as navigation instructions.**

## Run the API
```bash
dotnet run --project backend/src/Adventure.Api
# GET http://localhost:5000/health (use port printed by dotnet)
# GET /api/routes/demo
# GET /api/routes/demo/geojson
# GET /api/routes/demo/gpx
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
