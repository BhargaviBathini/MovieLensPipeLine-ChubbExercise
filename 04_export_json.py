# Input: MongoDB popular_movies collection.
# Output: JSON file supplied by --output.
# Check: exported documents must match the MongoDB documents.

import argparse
import json
import os

from pymongo import MongoClient


def required(name):
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"Missing environment variable: {name}")
    return value


parser = argparse.ArgumentParser(description="Export popular movies to JSON.")
parser.add_argument("--output", required=True, help="Destination path for the JSON file.")
args = parser.parse_args()

database_name = required("MONGODB_DATABASE")
collection_name = required("MONGODB_COLLECTION")

client = MongoClient(
    host=required("MONGODB_HOST"),
    port=int(required("MONGODB_PORT")),
    username=required("MONGODB_USERNAME"),
    password=required("MONGODB_PASSWORD"),
    authSource=required("MONGODB_AUTH_SOURCE"),
    serverSelectionTimeoutMS=5000,
)

try:
    client.admin.command("ping")
    collection = client[database_name][collection_name]

    documents = list(
        collection.find({}, {"_id": 0}).sort("movieId", 1)
    )
finally:
    client.close()

print("MongoDB documents:", len(documents))
print("Distinct movie IDs:", len({doc["movieId"] for doc in documents}))

with open(args.output, "w", encoding="utf-8") as file:
    json.dump(documents, file, ensure_ascii=False, indent=2, allow_nan=False)

with open(args.output, encoding="utf-8") as file:
    exported = json.load(file)

if exported != documents:
    raise SystemExit("The exported JSON does not match MongoDB.")

print("Exported documents:", len(exported))
print("JSON file:", args.output)
print("Task 4 completed.")