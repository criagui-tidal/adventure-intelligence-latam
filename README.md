# Adventure Intelligence LATAM

An agentic geospatial lakehouse for motorcycle adventure planning across Latin America.

## Architecture

- **Data plane:** Azure Databricks, Delta Lake, Unity Catalog, Python/PySpark
- **AI plane:** Microsoft Foundry and Microsoft Agent Framework (.NET), with MLflow evaluations
- **Application plane:** ASP.NET Core Web API
- **Experience plane (planned):** Next.js, MapLibre, GeoJSON and GPX export

> Sprint 0 is a scaffold, not a deployed Azure solution. No cloud resources or paid model endpoints are provisioned by this repository.

## Repository layout

- `backend/` — ASP.NET Core API
- `data-platform/` — Databricks bundle, ingestion and transformations
- `ai-platform/` — versioned prompts and evaluation scenarios
- `docs/` — architecture decisions

## Initial development

1. Install .NET SDK 8, Python 3.11+, Git and Databricks CLI.
2. Work locally without real Azure credentials or calls first.
3. Add a workspace-specific profile to `databricks auth login` before deploying.
4. Run `databricks bundle validate` from `data-platform/`.
5. Deploy only after reviewing Azure costs and permissions.

## Guiding principles

- LLMs **do not invent** road geometry, passability or verified fuel availability.
- Persist source provenance, timestamps, licenses, and confidence for route evidence.
- Use deterministic routing/validation tools and distinguish verified from estimated data.
- Store no secrets in the repository.
