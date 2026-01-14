import argparse
import os
import boto3
from datasets import load_dataset

def main(bucket):
    s3 = boto3.client(
        "s3",
        endpoint_url="http://localhost:4566",
        aws_access_key_id="test",
        aws_secret_access_key="test",
        region_name="us-east-1"
    )

    dataset = load_dataset("Salesforce/wikitext", "wikitext-2-raw-v1")

    os.makedirs("data/raw", exist_ok=True)
    combined_path = "data/raw/wikitext_all.txt"

    with open(combined_path, "w", encoding="utf-8") as f:
        for split in ["train", "test", "validation"]:
            for row in dataset[split]:
                if row["text"].strip():
                    f.write(row["text"] + "\n")

    s3.upload_file(combined_path, bucket, "wikitext_all.txt")
    print("✅ Uploaded to raw bucket")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bucket_raw", required=True)
    args = parser.parse_args()
    main(args.bucket_raw)
