from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
from ingestion.sncf_api_client import fetch_sncf_data
from ingestion.kafka_producer import send_to_kafka
from storage.database import insert_data

# ---------------------------------------------------------------------
# ⚙️ Paramètres généraux du DAG
# ---------------------------------------------------------------------
default_args = {
    'owner': 'data_engineer',
    'depends_on_past': False,
    'email_on_failure': True,
    'email': ['admin@sncf-project.local'],
    'retries': 1,
    'retry_delay': timedelta(minutes=2)
}

dag = DAG(
    dag_id='sncf_realtime_pipeline',
    default_args=default_args,
    description='Pipeline complet SNCF Temps Réel (API → Kafka → Spark → PostgreSQL)',
    schedule_interval='*/10 * * * *',  # exécution toutes les 10 minutes
    start_date=datetime(2025, 10, 15),
    catchup=False
)

# ---------------------------------------------------------------------
# 🧩 1️⃣ Extraction : Récupération API SNCF
# ---------------------------------------------------------------------


def extract_sncf_data(**kwargs):
    data = fetch_sncf_data()
    if not data:
        raise ValueError("Aucune donnée récupérée de l’API SNCF")
    # Stocker temporairement les données dans un fichier local
    with open("/tmp/sncf_latest.json", "w", encoding="utf-8") as f:
        import json
        json.dump(data, f)
    print("✅ Données brutes enregistrées dans /tmp/sncf_latest.json")


extract_task = PythonOperator(
    task_id='extract_sncf_data',
    python_callable=extract_sncf_data,
    dag=dag
)

# ---------------------------------------------------------------------
# 🚀 2️⃣ Ingestion : Envoi dans Kafka
# ---------------------------------------------------------------------
send_to_kafka_task = PythonOperator(
    task_id='send_to_kafka',
    python_callable=send_to_kafka,
    dag=dag
)

# ---------------------------------------------------------------------
# 🔄 3️⃣ Transformation : Simulation de traitement Spark
# ---------------------------------------------------------------------


def mock_spark_job(**kwargs):
    print("🚀 Spark Streaming Job simulé — traitement des flux en temps réel...")
    # Ici, tu pourrais déclencher un script Spark via subprocess :
    # subprocess.run(["spark-submit", "processing/spark_streaming.py"])
    return True


spark_task = PythonOperator(
    task_id='spark_streaming_processing',
    python_callable=mock_spark_job,
    dag=dag
)

# ---------------------------------------------------------------------
# 🗄️ 4️⃣ Chargement : Insertion dans PostgreSQL
# ---------------------------------------------------------------------


def load_to_postgres(**kwargs):
    import json
    with open("/tmp/sncf_latest.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    records = []
    for gare in data.get("stop_areas", []):
        records.append({
            "id": gare["id"],
            "name": gare["name"],
            "coord": gare["coord"]
        })
    insert_data(records)
    print(f"✅ {len(records)} gares insérées dans PostgreSQL")


load_task = PythonOperator(
    task_id='load_to_postgres',
    python_callable=load_to_postgres,
    dag=dag
)

# ---------------------------------------------------------------------
# 🔗 Orchestration
# ---------------------------------------------------------------------
extract_task >> send_to_kafka_task >> spark_task >> load_task
