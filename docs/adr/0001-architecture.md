# ADR-0001: Data plane separated from agent orchestration

Status: Accepted for educational MVP.

## Decision
Azure Databricks owns analytical ingestion and Medallion Delta data products. ASP.NET Core exposes APIs and deterministic exports. Microsoft Agent Framework and Foundry will orchestrate/evaluate agents when configured. External routing is delegated to a dedicated route engine in future iterations.

## Why
SQL/PySpark are suited for batch data engineering, while .NET is the team's preferred enterprise application stack. Versioned prompts and evaluations are reviewable assets.

## Consequences
Two runtime ecosystems and distinct evaluation surfaces (MLflow retrieval, Foundry agent output). Early MVP runs without external credentials and does not imply production Foundry integration.

## Risks
Source licensing (including OpenStreetMap ODbL), private networking costs, lack of reliable trocha data, unsafe GPS suggestions, AI hallucinations and multi-provider operational complexity.
