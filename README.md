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


