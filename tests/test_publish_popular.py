import os
import runpy
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

SCRIPT = Path(__file__).resolve().parents[1] / "03_publish_popular.py"
SETTINGS = {
    "MYSQL_DATABASE": "movielens",
    "MYSQL_HOST": "mysql.example",
    "MYSQL_PORT": "3306",
    "MYSQL_USERNAME": "test_user",
    "MYSQL_PASSWORD": "test_password",
    "MONGODB_DATABASE": "movielens",
    "MONGODB_COLLECTION": "popular_movies",
    "MONGODB_HOST": "mongo.example",
    "MONGODB_PORT": "27017",
    "MONGODB_USERNAME": "test_user",
    "MONGODB_PASSWORD": "test_password",
    "MONGODB_AUTH_SOURCE": "admin",
}


class PublishPopularTests(unittest.TestCase):
    def test_missing_setting_exits_before_creating_database_clients(self):
        for name in SETTINGS:
            with self.subTest(setting=name):
                settings = {key: value for key, value in SETTINGS.items() if key != name}
                with (
                    patch.dict(os.environ, settings, clear=True),
                    patch("sqlalchemy.create_engine") as create_engine,
                    patch("pymongo.MongoClient") as mongo_client,
                ):
                    create_engine.side_effect = AssertionError("Database setup started")
                    with self.assertRaises(SystemExit) as error:
                        runpy.run_path(str(SCRIPT))
                    self.assertEqual(str(error.exception), f"Missing environment variable: {name}")
                    create_engine.assert_not_called()
                    mongo_client.assert_not_called()

    def test_valid_settings_are_used_to_publish_popular_movies(self):
        movies = pd.DataFrame([{"movieId": 1, "title": "Example", "genres": "Drama"}])
        ratings = pd.DataFrame(
            [{"movieId": 1, "average_rating": 4.0, "total_ratings": 100, "distinct_users": 100}]
        )
        with (
            patch.dict(os.environ, SETTINGS, clear=True),
            patch("sqlalchemy.create_engine") as create_engine,
            patch("pandas.read_sql_query", side_effect=[movies, ratings]),
            patch("pymongo.MongoClient") as mongo_client,
        ):
            database = mongo_client.return_value.__getitem__.return_value
            staging = database.create_collection.return_value
            staging.count_documents.return_value = 1
            staging.find.return_value = [{"movieId": 1}]

            runpy.run_path(str(SCRIPT))

            mysql_url = create_engine.call_args.args[0]
            self.assertEqual(mysql_url.host, SETTINGS["MYSQL_HOST"])
            self.assertEqual(mysql_url.database, SETTINGS["MYSQL_DATABASE"])
            self.assertEqual(mongo_client.call_args.kwargs["host"], SETTINGS["MONGODB_HOST"])
            self.assertEqual(mongo_client.call_args.kwargs["port"], 27017)
            self.assertEqual(mongo_client.call_args.kwargs["authSource"], "admin")
            staging.insert_many.assert_called_once()
            staging.rename.assert_called_once_with("popular_movies", dropTarget=True)
            mongo_client.return_value.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
