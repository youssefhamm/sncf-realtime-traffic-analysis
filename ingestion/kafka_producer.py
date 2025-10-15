from kafka import KafkaProducer
import json
from ingestion.sncf_api_client import fetch_sncf_data

KAFKA_BROKER = "localhost:9092"
TOPIC = "sncf_traffic"


def send_to_kafka():
    producer = KafkaProducer(
        bootstrap_servers=[KAFKA_BROKER],
        value_serializer=lambda v: json.dumps(v).encode("utf-8")
    )

    data = fetch_sncf_data()
    if data:
        producer.send(TOPIC, value=data)
        print(f"✅ Données envoyées dans le topic Kafka '{TOPIC}'")
    producer.flush()


if __name__ == "__main__":
    send_to_kafka()
