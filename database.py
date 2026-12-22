# Database layer: everything that talks to SQLite
import os
import sqlite3

import pandas as pd

# Build full paths so the program works from any folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "movies.db")
CSV_FILE = os.path.join(BASE_DIR, "movies.csv")


# Create the tables and load the movies on the first run
def initialize_database():
    with sqlite3.connect(DB_FILE) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS movies (
                movieId INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                genres TEXT
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS ratings (
                movieId INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                genres TEXT,
                rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS saved (
                movieId INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                genres TEXT
            )
        """)

        movie_count = connection.execute(
            "SELECT COUNT(*) FROM movies"
        ).fetchone()[0]

        if movie_count == 0:
            movie_data = pd.read_csv(CSV_FILE)
            movie_data.to_sql(
                "movies",
                connection,
                if_exists="append",
                index=False
            )


# Load the movies from the database
def load_movies():
    initialize_database()

    with sqlite3.connect(DB_FILE) as connection:
        return pd.read_sql_query("SELECT * FROM movies", connection)


# Load the user's ratings from the database
def load_ratings():
    initialize_database()

    with sqlite3.connect(DB_FILE) as connection:
        return pd.read_sql_query("SELECT * FROM ratings", connection)


# Save movie rating
def save_rating(movie_id, title, genres, rating):
    initialize_database()
    rating = int(rating)

    if rating not in range(1, 6):
        raise ValueError("Rating must be from 1 to 5")

    with sqlite3.connect(DB_FILE) as connection:
        connection.execute("""
            INSERT OR REPLACE INTO ratings
            (movieId, title, genres, rating)
            VALUES (?, ?, ?, ?)
        """, (int(movie_id), title, genres, int(rating)))


# Load every saved movie
def load_saved_movies():
    initialize_database()

    with sqlite3.connect(DB_FILE) as connection:
        return pd.read_sql_query("SELECT * FROM saved", connection)


# Save a movie without changing the existing movie or rating tables
def save_movie(movie_id, title, genres):
    initialize_database()

    with sqlite3.connect(DB_FILE) as connection:
        connection.execute("""
            INSERT OR IGNORE INTO saved (movieId, title, genres)
            VALUES (?, ?, ?)
        """, (int(movie_id), title, genres))


# Remove a movie from the saved page
def remove_saved_movie(movie_id):
    initialize_database()

    with sqlite3.connect(DB_FILE) as connection:
        connection.execute(
            "DELETE FROM saved WHERE movieId = ?",
            (int(movie_id),)
        )