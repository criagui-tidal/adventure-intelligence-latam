# Databricks notebook source
# MAGIC %md
# MAGIC # Adventure seed Lakehouse (synthetic)
# MAGIC **Only tiny demo records; no real road routing or verified station data.**
# COMMAND ----------
from pyspark.sql import functions as F

dbutils.widgets.text("catalog_name", "adventure_dev")
dbutils.widgets.text("schema_name", "sandbox")
catalog = dbutils.widgets.get("catalog_name")
schema = dbutils.widgets.get("schema_name")

# Resolve only safe SQL identifiers; do not interpolate arbitrary strings.
import re
for identifier in (catalog, schema):
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", identifier):
        raise ValueError("Unsafe catalog/schema identifier")

# Catalog and schema must already exist; no implicit privilege escalation.
spark.sql(f"USE CATALOG `{catalog}`")
spark.sql(f"USE SCHEMA `{schema}`")

source = spark.createDataFrame(
    [("demo:1", "Demo fuel station", 6.2442, -75.5812, "fuel", "synthetic", "internal-demo"),
     ("demo:2", "Demo campsite", 6.2560, -75.5710, "camping", "synthetic", "internal-demo")],
    ["source_id", "name", "latitude", "longitude", "category", "source", "license"]
).withColumn("ingested_at", F.current_timestamp())

source.write.format("delta").mode("overwrite").saveAsTable("bronze_pois_demo")

silver = (spark.table("bronze_pois_demo")
    .where(F.col("latitude").between(-90, 90) & F.col("longitude").between(-180, 180))
    .dropDuplicates(["source_id"])
    .withColumn("poi_id", F.sha2(F.concat_ws(":", "source", "source_id"), 256)))
silver.write.format("delta").mode("overwrite").saveAsTable("silver_pois_demo")

gold = (spark.table("silver_pois_demo")
    .groupBy("category").agg(F.count("*").alias("poi_count")))
gold.write.format("delta").mode("overwrite").saveAsTable("gold_poi_summary_demo")
display(gold)
