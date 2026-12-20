# Input: MySQL movies and ratings_aggregated tables.
# Output: MongoDB popular_movies collection.
# Check: MongoDB must contain exactly the filtered movie IDs.

import os
from uuid import uuid4

import pandas as pd
from pymongo import MongoClient
from sqlalchemy import URL, create_engine, text


def required(name):
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"Missing environment variable: {name}")
    return value


mysql_database = required("MYSQL_DATABASE")
mongo_database = required("MONGODB_DATABASE")
collection_name = required("MONGODB_COLLECTION")

if mysql_database != "movielens" or mongo_database != "movielens":
    raise SystemExit("Both database names must be movielens.")

if collection_name != "popular_movies":
    raise SystemExit("MONGODB_COLLECTION must be popular_movies.")

mysql_url = URL.create(
    "mysql+pymysql",
    username=required("MYSQL_USERNAME"),
    password=required("MYSQL_PASSWORD"),
    host=required("MYSQL_HOST"),
    port=int(required("MYSQL_PORT")),
    database=mysql_database,
)

mongo_settings = {
    "host": required("MONGODB_HOST"),
    "port": int(required("MONGODB_PORT")),
    "username": required("MONGODB_USERNAME"),
    "password": required("MONGODB_PASSWORD"),
    "authSource": required("MONGODB_AUTH_SOURCE"),
}

engine = create_engine(mysql_url)

with engine.connect() as connection:
    movies = pd.read_sql_query(text("SELECT * FROM movies"), connection)
    ratings = pd.read_sql_query(
        text("SELECT * FROM ratings_aggregated"),
        connection,
    )

engine.dispose()

print("Movie rows:", len(movies))
print("Distinct movie IDs:", movies["movieId"].nunique())
print("Rating summary rows:", len(ratings))
print("Distinct rated movie IDs:", ratings["movieId"].nunique())

joined = movies.merge(
    ratings,
    on="movieId",
    how="inner",
    validate="one_to_one",
)

popular = joined[
    (joined["distinct_users"] >= 100)
    & (joined["average_rating"] >= 4.0)
].copy()

print("Joined rows:", len(joined))
print("Popular movie rows:", len(popular))
print("Popular distinct movie IDs:", popular["movieId"].nunique())

documents = popular.to_dict(orient="records")
expected_ids = set(popular["movieId"].tolist())

client = MongoClient(
    **mongo_settings,
    serverSelectionTimeoutMS=5000,
)

try:
    client.admin.command("ping")
    database = client[mongo_database]

    staging_name = f"{collection_name}_staging_{uuid4().hex}"
    staging = database.create_collection(staging_name)

    try:
        if documents:
            staging.insert_many(documents)

        stored_count = staging.count_documents({})
        stored_ids = {
            document["movieId"]
            for document in staging.find({}, {"movieId": 1, "_id": 0})
        }

        if stored_count != len(popular) or stored_ids != expected_ids:
            raise RuntimeError("MongoDB documents do not match the filtered movies.")

        staging.rename(collection_name, dropTarget=True)
    finally:
        database.drop_collection(staging_name)

    print("MongoDB documents:", stored_count)
    print("MongoDB distinct movie IDs:", len(stored_ids))
finally:
    client.close()

print("Task 3 completed.")