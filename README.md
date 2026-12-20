# MovieLens Pipeline

This exercise uses pandas, MySQL and MongoDB to find popular movies. A movie
qualifies when it has ratings from **at least 100 distinct users** and its
unrounded average rating is **at least 4.0**.

## Pipeline

| Script | Purpose |
|---|---|
| `01_load_movies.py` | Load movie details from CSV into MySQL `movielens.movies`. |
| `02_aggregate_ratings.py` | Save each rated movie's average, rating count and distinct-user count in MySQL. |
| `03_publish_popular.py` | Join the MySQL tables, filter popular movies and publish them to MongoDB. |
| `04_export_json.py` | Export MongoDB's `popular_movies` collection as a JSON array. |
| `run_pipeline.py` | Run the four stages in order, stopping when a stage fails. |

## Results

Results from the MovieLens small dataset used in this exercise:

| Measurement | Result |
|---|---:|
| Movies loaded | 9,742 |
| Input ratings | 100,836 |
| Distinct rated movies / aggregate rows | 9,724 |
| Movies with fewer than 100 distinct users | 9,586 |
| Joined movie rows | 9,724 |
| Popular movies / MongoDB documents | 48 |
| Exported JSON documents | 48 |

The sum of `total_ratings` was 100,836, matching the input ratings count. The
MongoDB document count and movie ID set were checked against the filtered
DataFrame. The exported JSON was read back and checked against the documents.

The boundary test returned movies A and D: A had exactly 100 users and an
average of exactly 4.0; B had only 99 users; C had an average of 3.999. The
aggregation uses `nunique()` for users, so two ratings by user 7 and one by
user 9 produce **three ratings, two distinct users**, with an average of 4.0.

## Setup

Install Python dependencies in your environment:

```bash
python -m pip install pandas sqlalchemy pymysql pymongo
```

Start MySQL and MongoDB and set these environment variables in the terminal
that runs the scripts:

```text
MYSQL_HOST              MYSQL_PORT              MYSQL_USERNAME
MYSQL_PASSWORD          MYSQL_DATABASE
MONGODB_HOST            MONGODB_PORT            MONGODB_USERNAME
MONGODB_PASSWORD        MONGODB_DATABASE        MONGODB_AUTH_SOURCE
MONGODB_COLLECTION
```

Set both database names to `movielens` and the collection to `popular_movies`.
Use the MongoDB authentication database for your account (for example, `admin`
for a root account). When running Python on the host with locally published
database ports, the host is typically `127.0.0.1`; use your actual ports.
The MySQL account needs permission to create the practice database and tables.

Keep passwords out of source files, command-line arguments and commits. For
example, Bash can prompt without displaying a password:

```bash
read -r -s -p "MySQL password: " MYSQL_PASSWORD; echo
export MYSQL_PASSWORD
read -r -s -p "MongoDB password: " MONGODB_PASSWORD; echo
export MONGODB_PASSWORD
```

The inputs used here are `dataset/movies.csv` and `dataset/ratings.csv` from the
[MovieLens small dataset](https://grouplens.org/datasets/movielens/latest/).
They were obtained from this [public mirror](https://github.com/vinicius-msouza/ml-latest-small).

## Run

From this directory, after setting the environment variables:

```bash
python 01_load_movies.py --movies dataset/movies.csv
python 02_aggregate_ratings.py --ratings dataset/ratings.csv
python 03_publish_popular.py
python 04_export_json.py --output popular_movies.json
```

Or run all stages:

```bash
python run_pipeline.py \
  --movies dataset/movies.csv \
  --ratings dataset/ratings.csv \
  --output popular_movies.json
```

Use `python run_pipeline.py --help` to see the required options. The runner
passes the current environment to each stage and stops on a stage failure.

**Caution:** rerunning replaces the MySQL `movies` and `ratings_aggregated`
tables, the MongoDB `popular_movies` collection, and the chosen output file.
Back up any existing data in those locations before running.
