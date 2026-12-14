# Engineering instructions

- Treat Adventure Intelligence LATAM as an educational reference implementation, not a navigation safety system.
- Prefer .NET for API/domain and Microsoft Agent Framework orchestration, Python/PySpark for Databricks transformations.
- Do not claim external API data is verified without a source, timestamp, license and quality check.
- A language model must never generate an authoritative GPS track from imagination.
- Do not deploy cost-bearing Azure resources or store tokens in Git.
- All APIs must return structured, validated contracts; guard against malformed coordinates and unbounded requests.
- Keep CI free of Azure credentials; cloud deploy requires a separate reviewed workflow.
- Add tests with each feature. Preserve deterministic offline functionality.
