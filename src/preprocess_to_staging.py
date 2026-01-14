import argparse
import boto3
import mysql.connector

def main(bucket_raw):
    s3 = boto3.client(
        "s3",
        endpoint_url="http://localhost:4566",
        aws_access_key_id="test",
        aws_secret_access_key="test"
    )

    s3.download_file(bucket_raw, "wikitext_all.txt", "wikitext.txt")

    with open("wikitext.txt", "r", encoding="utf-8") as f:
        lines = list(set([l.strip() for l in f if l.strip()]))

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="staging"
    )
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS texts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            text TEXT
        )
    """)

    cursor.executemany(
        "INSERT INTO texts (text) VALUES (%s)",
        [(l,) for l in lines]
    )

    conn.commit()

    cursor.execute("SELECT COUNT(*) FROM texts WHERE text IS NOT NULL")
    print("✅ Rows inserted:", cursor.fetchone()[0])

    cursor.close()
    conn.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bucket_raw", required=True)
    args = parser.parse_args()
    main(args.bucket_raw)
