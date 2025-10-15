from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, explode
from pyspark.sql.types import StructType, StructField, StringType

spark = SparkSession.builder \
    .appName("SNCF_Streaming") \
    .getOrCreate()

# Lecture depuis Kafka
df = spark.readStream.format("kafka") \
    .option("kafka.bootstrap.servers", "localhost:9092") \
    .option("subscribe", "sncf_traffic") \
    .load()

# Schéma simplifié
schema = StructType([
    StructField("id", StringType()),
    StructField("name", StringType())
])

json_df = df.selectExpr("CAST(value AS STRING)").select(
    from_json(col("value"), schema).alias("data"))
flattened = json_df.select("data.*")

query = flattened.writeStream \
    .outputMode("append") \
    .format("console") \
    .start()

query.awaitTermination()
