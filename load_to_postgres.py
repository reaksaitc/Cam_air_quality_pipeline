import os
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_timestamp, to_date, hour, month, when

# Step 1: Start Spark with the Postgres JDBC driver attached
JAR_PATH = os.path.join(os.getcwd(), "drivers", "postgresql-42.7.13.jar")

spark = SparkSession.builder \
    .appName("air_quality_load") \
    .config("spark.driver.extraClassPath", JAR_PATH) \
    .config("spark.executor.extraClassPath", JAR_PATH) \
    .getOrCreate()

# Step 2: Load and clean data (same transformations as process.py)
df = spark.read.option("multiline", "true").json("data/raw_air_quality.json")
df = df.withColumn("timestamp", to_timestamp(col("timestamp")))
df = df.withColumn("date", to_date(col("timestamp")))
df = df.withColumn("hour", hour(col("timestamp")))
df = df.withColumn("month", month(col("timestamp")))
df = df.withColumn(
    "aqi_category",
    when(col("pm2_5") <= 12.0, "Good")
    .when(col("pm2_5") <= 35.4, "Moderate")
    .when(col("pm2_5") <= 55.4, "Unhealthy for sensitive groups")
    .when(col("pm2_5") <= 150.4, "Unhealthy")
    .when(col("pm2_5") <= 250.4, "Very unhealthy")
    .otherwise("Hazardous")
)

# Step 3: Write to PostgreSQL
jdbc_url = "jdbc:postgresql://localhost:5432/air_quality_db"

connection_properties = {
    "user": "postgres",
    "password": "lusa123",   # <-- replace with your actual password
    "driver": "org.postgresql.Driver"
}

df.write \
    .jdbc(url=jdbc_url, table="raw_air_quality", mode="append", properties=connection_properties)

print("Data written to PostgreSQL successfully.")

spark.stop()