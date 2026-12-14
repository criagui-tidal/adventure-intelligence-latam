# Pilot status

- Verified Python, .NET gateway integration and Next.js build on f428cdb.
- Preview uses a single bounded snapshot in memory. Import only approved OSM JSON. Delta publication is separate. The API does not query Unity Catalog yet.
- Run python ai-platform/evaluations/check.py for offline policy regressions. Optional --local-mlflow requires MLflow and stores metrics in local SQLite. No live agent evaluation has run.
- Follow [development controls](operations.md) for the optional evidence brief. No cloud spending approved.
- Pending: validate bundle and data grants, run adventure_snapshot against a licensed sample, compare replay counts, wire read-only Gold retrieval, evaluate multilingual requests and provider responses, and review access restrictions before any GPX release.
- Pending: live weather, elevation, authenticated hosting, infrastructure validation, telemetry and browser acceptance.
