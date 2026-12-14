# Databricks notebook source
# Publish one bounded, reviewed snapshot per run. No external HTTP.
import sys
import json
import re
from pathlib import Path
from delta.tables import DeltaTable

sys.path.insert(0, str(Path.cwd().parent / "src"))
from adventure_data.osm import transform

for key in ("catalog_name","schema_name","volume_file","retrieved_at"):
    dbutils.widgets.text(key,"")
catalog, schema, path, timestamp = [dbutils.widgets.get(k) for k in
    ("catalog_name","schema_name","volume_file","retrieved_at")]
for identifier in (catalog,schema):
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",identifier):
        raise ValueError("invalid namespace")
if not re.fullmatch(rf"/Volumes/{catalog}/{schema}/[\w-]+/[\w-]+\.json",path):
    raise ValueError("expected a JSON file in the approved namespace")
with open(path,"rb") as stream:
    raw = stream.read(8_000_001)
if len(raw)>8_000_000:
    raise ValueError("split the snapshot before ingestion")
result = transform(json.loads(raw),timestamp)
meta = result["evidence"]
prefix = f"{catalog}.{schema}."

def publish(table, rows):
    if not rows:
        return
    name = prefix + table
    df = spark.createDataFrame([{**meta, **row} for row in rows])
    df.limit(0).write.format("delta").mode("ignore").saveAsTable(name)
    (DeltaTable.forName(spark,name).alias("t").merge(df.alias("s"),
        "s.batch=t.batch AND s.ref=t.ref").whenNotMatchedInsertAll().execute())

publish("bronze_osm",result["bronze"])
publish("silver_pois",result["pois"])
publish("silver_edges",result["edges"])
publish("gold_destination_cards",[
    dict(ref=p["ref"], name=p["name"], category=p["category"], availability="unknown")
    for p in result["pois"]])
# Commit marker last. Consumers must select one completed batch.
publish("gold_snapshots",[dict(ref="manifest", poi_count=len(result["pois"]),
    edge_count=len(result["edges"]), unknown_count=sum(e["surface"]=="unknown" for e in result["edges"]))])
