import pymongo
import pymysql
from transformers import AutoTokenizer
from datetime import datetime

mysql_conn = pymysql.connect(
    host="localhost",
    user="root",
    password="root",
    database="staging",
    cursorclass=pymysql.cursors.DictCursor
)

mongo_client = pymongo.MongoClient("mongodb://localhost:27017/")
mongo_db = mongo_client["curated"]
collection = mongo_db["wikitext"]

collection.drop()

tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")

cursor = mysql_conn.cursor()
cursor.execute("SELECT id, text FROM texts")

for row in cursor.fetchall():
    tokens = tokenizer(
        row["text"],
        truncation=True,
        padding="max_length",
        max_length=128
    )["input_ids"]

    doc = {
        "id": row["id"],
        "text": row["text"],
        "tokens": tokens,
        "metadata": {
            "source": "mysql",
            "processed_at": datetime.utcnow().isoformat()
        }
    }

    collection.insert_one(doc)

print("✅ Data inserted into MongoDB")

cursor.close()
mysql_conn.close()
