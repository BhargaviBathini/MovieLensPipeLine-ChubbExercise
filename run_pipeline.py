# Input: movie and rating CSV paths.
# Output: JSON file created by stages 01 through 04.
# Check: stop immediately if a stage fails.

import argparse
import subprocess
import sys
from pathlib import Path


parser = argparse.ArgumentParser(description="Run the MovieLens pipeline.")
parser.add_argument("--movies", required=True, help="Path to the movies CSV file.")
parser.add_argument("--ratings", required=True, help="Path to the ratings CSV file.")
parser.add_argument("--output", required=True, help="Destination path for the JSON file.")
args = parser.parse_args()

project = Path(__file__).resolve().parent

steps = [
    ("Load movies", "01_load_movies.py", ["--movies", str(Path(args.movies).resolve())]),
    ("Aggregate ratings", "02_aggregate_ratings.py", ["--ratings", str(Path(args.ratings).resolve())]),
    ("Publish popular movies", "03_publish_popular.py", []),
    ("Export JSON", "04_export_json.py", ["--output", str(Path(args.output).resolve())]),
]

for name, filename, arguments in steps:
    print(f"\nStarting: {name}", flush=True)

    try:
        subprocess.run(
            [sys.executable, str(project / filename), *arguments],
            check=True,
        )
    except subprocess.CalledProcessError as error:
        print(
            f"Failed: {name} (exit code {error.returncode})",
            file=sys.stderr,
        )
        raise SystemExit(1) from error

    print(f"Finished: {name}", flush=True)

print("\nPipeline completed successfully.")