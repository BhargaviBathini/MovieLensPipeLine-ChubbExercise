# Input: ratings CSV. Output: MySQL ratings_aggregated table.
# Check: keep every rated movie, including those with fewer than 100 users.

import argparse
import os

import pandas as pd
from sqlalchemy import Double, URL, create_engine, text


def required(name):
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"Missing environment variable: {name}")
    return value


parser = argparse.ArgumentParser(description="Aggregate MovieLens ratings.")
parser.add_argument("--ratings", required=True, help="Path to the ratings CSV file.")
args = parser.parse_args()

database = required("MYSQL_DATABASE")
if database != "movielens":
    raise SystemExit("MYSQL_DATABASE must be movielens for this exercise.")

url = URL.create(
    "mysql+pymysql",
    username=required("MYSQL_USERNAME"),
    password=required("MYSQL_PASSWORD"),
    host=required("MYSQL_HOST"),
    port=int(required("MYSQL_PORT")),
    database=database,
)

ratings = pd.read_csv(args.ratings)

required_columns = ["movieId", "userId", "rating"]
missing = [column for column in required_columns if column not in ratings.columns]
if missing:
    raise SystemExit(f"Missing columns: {missing}")

if ratings[required_columns].isna().any().any():
    raise SystemExit("Movie IDs, user IDs and ratings must not be missing.")

ratings["rating"] = pd.to_numeric(ratings["rating"], errors="raise")

summary = ratings.groupby("movieId", as_index=False).agg(
    average_rating=("rating", "mean"),
    total_ratings=("rating", "size"),
    distinct_users=("userId", "nunique"),
)

print("Input ratings:", len(ratings))
print("Distinct rated movie IDs:", ratings["movieId"].nunique())
print("Summary rows:", len(summary))
print("Sum of rating counts:", summary["total_ratings"].sum())

if len(summary) != ratings["movieId"].nunique():
    raise SystemExit("Summary row count does not match distinct movie IDs.")

if summary["total_ratings"].sum() != len(ratings):
    raise SystemExit("Rating counts do not match the input row count.")

engine = create_engine(url)

summary.to_sql(
    "ratings_aggregated",
    engine,
    if_exists="replace",
    index=False,
    dtype={"average_rating": Double()},
)

with engine.connect() as conn:
    saved_rows = conn.scalar(text("SELECT COUNT(*) FROM ratings_aggregated"))

engine.dispose()

print("MySQL summary rows:", saved_rows)

if saved_rows != len(summary):
    raise SystemExit("MySQL row count does not match the summary.")

print("Task 2 completed.")