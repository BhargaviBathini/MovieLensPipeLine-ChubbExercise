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

