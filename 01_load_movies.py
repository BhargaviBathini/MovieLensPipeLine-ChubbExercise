# Input: movies CSV. Output: MySQL movies table.
# Check: CSV and MySQL row counts must match.

import argparse
import os

import pandas as pd
from sqlalchemy import URL, create_engine, text


def required(name):
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"Missing environment variable: {name}")
    return value


parser = argparse.ArgumentParser(description="Load MovieLens movies into MySQL.")
parser.add_argument("--movies", required=True, help="Path to the movies CSV file.")
args = parser.parse_args()

database = required("MYSQL_DATABASE")
if database != "movielens":
    raise SystemExit("MYSQL_DATABASE must be movielens for this exercise.")

connection = {
    "drivername": "mysql+pymysql",
    "username": required("MYSQL_USERNAME"),
    "password": required("MYSQL_PASSWORD"),
    "host": required("MYSQL_HOST"),
    "port": int(required("MYSQL_PORT")),
}

movies = pd.read_csv(args.movies, keep_default_na=False)

if "movieId" not in movies.columns:
    raise SystemExit("The movies CSV does not contain movieId.")

if movies["movieId"].duplicated().any():
    raise SystemExit("The movies CSV contains duplicate movie IDs.")

print("CSV columns:", list(movies.columns))
print("CSV rows:", len(movies))
print("CSV distinct movie IDs:", movies["movieId"].nunique())

server_engine = create_engine(URL.create(**connection))
with server_engine.begin() as conn:
    conn.execute(text("CREATE DATABASE IF NOT EXISTS `movielens`"))
server_engine.dispose()

database_engine = create_engine(URL.create(**connection, database=database))
movies.to_sql("movies", database_engine, if_exists="replace", index=False)

with database_engine.connect() as conn:
    saved_rows = conn.scalar(text("SELECT COUNT(*) FROM movies"))

database_engine.dispose()

print("MySQL rows:", saved_rows)

if saved_rows != len(movies):
    raise SystemExit("CSV and MySQL row counts do not match.")

print("Task 1 completed.")