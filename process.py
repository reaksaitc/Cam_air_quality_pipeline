import os
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_timestamp, dayofmonth, month, hour, to_date, when

# Step 1: Start Spark session
spark = SparkSession.builder.appName("air_quality_processing").getOrCreate()

# Step 2: Load the raw JSON from ingestion stage
df = spark.read.option("multiline", "true").json("data/raw_air_quality.json")

# Step 3: Convert timestamp string into an actual timestamp type
df = df.withColumn("timestamp", to_timestamp(col("timestamp")))

# Step 4: Extract date, hour, month
df = df.withColumn("date", to_date(col("timestamp")))
df = df.withColumn("hour", hour(col("timestamp")))
df = df.withColumn("month", month(col("timestamp")))

# Step 5: Compute AQI category based on PM2.5 (primary pollutant for this classification)
# Using simplified US EPA PM2.5 breakpoints (µg/m³)
df = df.withColumn(
    "aqi_category",
    when(col("pm2_5") <= 12.0, "Good")
    .when(col("pm2_5") <= 35.4, "Moderate")
    .when(col("pm2_5") <= 55.4, "Unhealthy for sensitive groups")
    .when(col("pm2_5") <= 150.4, "Unhealthy")
    .when(col("pm2_5") <= 250.4, "Very unhealthy")
    .otherwise("Hazardous")
)

# Step 6: Preview the result
df.select("city", "timestamp", "pm2_5", "aqi_category", "date", "hour", "month").show(10)

print(f"Total rows processed: {df.count()}")

spark.stop()