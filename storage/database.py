import psycopg2
import os

DB_CONN = os.getenv(
    "POSTGRES_CONN", "dbname=sncf user=postgres password=admin host=localhost")


def insert_data(records):
    conn = psycopg2.connect(DB_CONN)
    cur = conn.cursor()
    for rec in records:
        cur.execute("""
            INSERT INTO dim_gare (gare_id, gare_nom, latitude, longitude)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (gare_id) DO NOTHING;
        """, (rec["id"], rec["name"], rec["coord"]["lat"], rec["coord"]["lon"]))
    conn.commit()
    cur.close()
    conn.close()
