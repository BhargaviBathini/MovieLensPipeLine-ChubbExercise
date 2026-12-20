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

## Queries and observed results

These checks were run against the `movielens` MySQL database.

### Movie load

```sql
SELECT COUNT(*) FROM movies;
```

```text
+----------+
| COUNT(*) |
+----------+
|     9742 |
+----------+
```

```sql
SELECT * FROM movies LIMIT 5;
```

The five rows returned in this run were:

| movieId | title | genres |
|---:|---|---|
| 1 | Toy Story (1995) | Adventure\|Animation\|Children\|Comedy\|Fantasy |
| 2 | Jumanji (1995) | Adventure\|Children\|Fantasy |
| 3 | Grumpier Old Men (1995) | Comedy\|Romance |
| 4 | Waiting to Exhale (1995) | Comedy\|Drama\|Romance |
| 5 | Father of the Bride Part II (1995) | Comedy |

### Ratings aggregation

```sql
SELECT COUNT(*) FROM ratings_aggregated;
```

Result: **9,724** aggregate rows.

```sql
SELECT SUM(total_ratings) FROM ratings_aggregated;
```

Result: **100,836** ratings, matching the input row count.

```sql
SELECT COUNT(*)
FROM ratings_aggregated
WHERE distinct_users < 100;
```

Result: **9,586** movies. This confirms that movies below the popularity
threshold were kept during aggregation.

### Additional MySQL checks

```sql
SELECT COUNT(*) AS movie_rows,
       COUNT(DISTINCT movieId) AS distinct_movies
FROM movies;
```

Result: **9,742 rows** and **9,742 distinct movie IDs**.

```sql
SELECT COUNT(*) AS movies_without_ratings
FROM movies AS m
LEFT JOIN ratings_aggregated AS r ON m.movieId = r.movieId
WHERE r.movieId IS NULL;
```

Result: **18 movies** without ratings. This matches the difference between
9,742 movie rows and 9,724 joined rows.

```sql
SELECT COUNT(*) AS popular_movies
FROM movies AS m
JOIN ratings_aggregated AS r ON m.movieId = r.movieId
WHERE r.distinct_users >= 100
  AND r.average_rating >= 4.0;
```

Result: **48 movies**, matching the MongoDB document count.

```sql
SELECT m.movieId, m.title, r.average_rating,
       r.total_ratings, r.distinct_users
FROM movies AS m
JOIN ratings_aggregated AS r ON m.movieId = r.movieId
WHERE r.distinct_users >= 100
  AND r.average_rating >= 4.0
ORDER BY r.average_rating DESC, m.movieId
LIMIT 10;
```

| movieId | title | average_rating | total_ratings | distinct_users |
|---:|---|---:|---:|---:|
| 318 | Shawshank Redemption, The (1994) | 4.429022082018927 | 317 | 317 |
| 858 | Godfather, The (1972) | 4.2890625 | 192 | 192 |
| 2959 | Fight Club (1999) | 4.272935779816514 | 218 | 218 |
| 1221 | Godfather: Part II, The (1974) | 4.25968992248062 | 129 | 129 |
| 48516 | Departed, The (2006) | 4.252336448598131 | 107 | 107 |
| 1213 | Goodfellas (1990) | 4.25 | 126 | 126 |
| 912 | Casablanca (1942) | 4.24 | 100 | 100 |
| 58559 | Dark Knight, The (2008) | 4.238255033557047 | 149 | 149 |
| 50 | Usual Suspects, The (1995) | 4.237745098039215 | 204 | 204 |
| 1197 | Princess Bride, The (1987) | 4.232394366197183 | 142 | 142 |

```sql
SELECT movieId, title
FROM movies
WHERE title LIKE '%,%'
LIMIT 5;
```

This returned movie IDs **11, 29, 40, 50 and 54**, showing examples of titles
containing commas. The terminal displayed a replacement character in the
accented title for ID 29; that display alone does not establish whether the
stored data is incorrect.

### Popularity filter and export

The filter is applied in pandas after joining the MySQL tables:

```python
popular = joined[
    (joined["distinct_users"] >= 100)
    & (joined["average_rating"] >= 4.0)
]
```

Observed output from `python 03_publish_popular.py`:

```text
Movie rows: 9742
Distinct movie IDs: 9742
Rating summary rows: 9724
Distinct rated movie IDs: 9724
Joined rows: 9724
Popular movie rows: 48
Popular distinct movie IDs: 48
MongoDB documents: 48
MongoDB distinct movie IDs: 48
Task 3 completed.
```

Observed output from `python 04_export_json.py --output popular_movies.json`:

```text
MongoDB documents: 48
Distinct movie IDs: 48
Exported documents: 48
JSON file: popular_movies.json
Task 4 completed.
```

`python -m json.tool popular_movies.json` also confirmed that the export was
valid JSON.

### MongoDB checks

These queries were run against the `movielens` database in `mongosh`:

```javascript
db.popular_movies.countDocuments({})
// 48

db.popular_movies.distinct("movieId").length
// 48

db.popular_movies.countDocuments({
  $or: [
    { distinct_users: { $lt: 100 } },
    { average_rating: { $lt: 4.0 } }
  ]
})
// 0
```

The collection has 48 documents, 48 distinct movie IDs, and no document below
either threshold.

```javascript
db.popular_movies.findOne({}, { _id: 0 })
```

One observed document was:

```javascript
{
  movieId: 50,
  title: "Usual Suspects, The (1995)",
  genres: "Crime|Mystery|Thriller",
  average_rating: 4.237745098039215,
  total_ratings: 204,
  distinct_users: 204
}
```

```javascript
db.popular_movies.find(
  {},
  { _id: 0, movieId: 1, title: 1, average_rating: 1, distinct_users: 1 }
).sort({ average_rating: -1, movieId: 1 }).limit(10)
```

The returned movie IDs, titles, averages and distinct-user counts matched the
top 10 shown in the MySQL table above.

### Inclusive boundary check

The test applied the same filter to four fictional movies:

| Movie | Distinct users | Average rating | Result |
|---|---:|---:|---|
| A | 100 | 4.0 | Included |
| B | 99 | 4.5 | Excluded |
| C | 125 | 3.999 | Excluded |
| D | 101 | 4.1 | Included |

The observed output contained **A and D**, confirming that both thresholds
are inclusive.

## Setup

Run the following commands in Bash from the project directory.

1. Activate a Python environment and install the dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install pandas sqlalchemy pymysql pymongo
   ```

2. Start MySQL and MongoDB. The MySQL account must be able to create the
   `movielens` database and replace its exercise tables. The MongoDB account
   needs permission to create, rename and replace collections in `movielens`.
   Set the connection settings in this terminal:

   ```bash
   export MYSQL_HOST=127.0.0.1
   export MYSQL_PORT=3306
   export MYSQL_DATABASE=movielens
   read -r -p "MySQL username: " MYSQL_USERNAME
   read -r -s -p "MySQL password: " MYSQL_PASSWORD; echo
   export MYSQL_USERNAME MYSQL_PASSWORD

   export MONGODB_HOST=127.0.0.1
   export MONGODB_PORT=27017
   export MONGODB_DATABASE=movielens
   export MONGODB_COLLECTION=popular_movies
   export MONGODB_AUTH_SOURCE=admin
   read -r -p "MongoDB username: " MONGODB_USERNAME
   read -r -s -p "MongoDB password: " MONGODB_PASSWORD; echo
   export MONGODB_USERNAME MONGODB_PASSWORD
   ```

   Use your actual hosts, ports and MongoDB authentication database; `admin`
   is an example for a MongoDB root account. These variables apply to the
   current terminal and are inherited by the pipeline's subprocesses. Do not
   save passwords in the repository or paste them into commands.

3. Place `movies.csv` and `ratings.csv` in the `dataset/` directory, or use
   your own paths in the commands below. The results above use the
   [MovieLens latest-small dataset](https://grouplens.org/datasets/movielens/latest/),
   obtained from a [public mirror](https://github.com/vinicius-msouza/ml-latest-small).

## Run

Run each stage independently:

```bash
python 01_load_movies.py --movies dataset/movies.csv
python 02_aggregate_ratings.py --ratings dataset/ratings.csv
python 03_publish_popular.py
python 04_export_json.py --output popular_movies.json
```

Or run all four stages in order:

```bash
python run_pipeline.py \
  --movies dataset/movies.csv \
  --ratings dataset/ratings.csv \
  --output popular_movies.json
```

Use `python run_pipeline.py --help` for the required options. The runner stops
and reports the stage if a command fails.

**Caution:** running the pipeline replaces the MySQL `movies` and
`ratings_aggregated` tables, the MongoDB `popular_movies` collection, and the
specified output file. Back up any existing data in those locations first.


