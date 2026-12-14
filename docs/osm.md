# Pilot ingestion

Use a licensed, bounded Overpass JSON export (node and way records with all referenced nodes). Do not send automated traffic to community servers. Prefer regional PBF conversion upstream for larger refreshes. Preserve © OpenStreetMap contributors and https://www.openstreetmap.org/copyright on downstream products. Review redistribution under ODbL before release.

Run notebooks/publish_osm from its synced directory with catalog_name, schema_name, volume_file (/Volumes/catalog/schema/volume/file.json) and timezone-aware retrieved_at. Use a separate existing development namespace with restricted Bronze access. Limit input to 8 MB. Only submit reviewed public data. Invalid snapshots abort before writes. Retry with identical bytes and timestamp. Serialize writers. Read one batch listed in gold_snapshots, never union historical edge sets. Empty layers may have no table. Retain raw input for failed runs under operator controls. Pilot bounds are a rectangle, not an administrative boundary.

Road candidates require affirmative access tags. Turn restrictions, barriers and temporary closures are not resolved. Fuel is a mapped observation only. Never navigate on these edges. Cloud execution pending.

The optional adventure_snapshot job takes volume_file and retrieved_at as job parameters. No schedule. Validate notebook import paths and serverless compatibility on the target workspace. gold_destination_cards is a retrieval projection with no raw tags or coordinates. Join to a completed manifest by batch before serving results. Keep unknown availability explicit.
