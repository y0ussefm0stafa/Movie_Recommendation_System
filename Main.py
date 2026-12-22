#--------------------------------------------------------------------------------------------------------------------------------
                                            ########################################
                                            #     MOVIE RECOMMENDATION SYSTEM      #
                                            ########################################
#--------------------------------------------------------------------------------------------------------------------------------
import os
import pandas as pd
import sqlite3

DB_FILE = "movies.db"

# Store the user's ratings in this file
RATINGS_FILE = "my_ratings.csv"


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

        movie_count = connection.execute(
            "SELECT COUNT(*) FROM movies"
        ).fetchone()[0]

        if movie_count == 0:
            movie_data = pd.read_csv("movies.csv")
            movie_data.to_sql(
                "movies",
                connection,
                if_exists="append",
                index=False
            )

        rating_count = connection.execute(
            "SELECT COUNT(*) FROM ratings"
        ).fetchone()[0]

        if rating_count == 0 and os.path.exists(RATINGS_FILE):
            old_ratings = pd.read_csv(RATINGS_FILE)

            for _, row in old_ratings.iterrows():
                connection.execute("""
                    INSERT OR REPLACE INTO ratings
                    (movieId, title, genres, rating)
                    VALUES (?, ?, ?, ?)
                """, (
                    int(row["movieId"]),
                    row["title"],
                    row["genres"],
                    int(row["rating"])
                ))


# Load the movie data from movies.csv file
def load_movies():
    initialize_database()

    with sqlite3.connect(DB_FILE) as connection:
        return pd.read_sql_query("SELECT * FROM movies", connection)


def load_ratings():
    initialize_database()

    with sqlite3.connect(DB_FILE) as connection:
        return pd.read_sql_query("SELECT * FROM ratings", connection)


# Search movies by title
def search_movies(movies, name):
    return movies[
        movies["title"].str.contains(name, case=False, regex=False, na=False)
    ]


# Filter movies by genre
def filter_by_genre(movies, genre):
    return movies[
        movies["genres"].str.contains(genre, case=False, regex=False, na=False)
    ]


# Display up to 10 movies
def show_movies(result):
    if result.empty:
        print("No movies found")
    else:
        print(result[["title", "genres"]].head(10).to_string(index=False))


# Save movie rating
def save_rating(movie_id, title, genres, rating):
    initialize_database()

    with sqlite3.connect(DB_FILE) as connection:
        connection.execute("""
            INSERT OR REPLACE INTO ratings
            (movieId, title, genres, rating)
            VALUES (?, ?, ?, ?)
        """, (int(movie_id), title, genres, int(rating)))


# Ask the user to rate a movie
def rate_movie(movies):
    name = input("Movie name: ").strip()
    result = search_movies(movies, name)

    if result.empty:
        print("No movies found!")
        return

    movie = result.iloc[0]
    print(f"Selected movie: {movie['title']}")
    rating = input("Rate the movie from 1 to 5: ").strip()

    if rating in ["1", "2", "3", "4", "5"]:
        save_rating(
            movie["movieId"],
            movie["title"],
            movie["genres"],
            int(rating)
        )
        print("Rating saved successfully!")
    else:
        print("Invalid input! Please enter a number from 1 to 5.")


# Recommend movies based on liked genres
def recommend_movies(movies):
    ratings = load_ratings()

    if ratings.empty:
        print("Rate some movies first.")
        return

    liked = ratings[ratings["rating"] >= 4]

    if liked.empty:
        print("Rate a movie 4 or 5 first.")
        return

    # # Find highly rated movies
    liked_movies = movies[movies["movieId"].isin(liked["movieId"])]

    if liked_movies.empty:
        print("Could not find the rated movies in movies.csv.")
        return

    # Collect genres from liked movies
    liked_genres = set()

    for genres in liked_movies["genres"].dropna():
        liked_genres.update(genres.split("|"))

    # Exclude movies already rated
    rated_movie_ids = ratings["movieId"].unique()
    other_movies = movies[
        ~movies["movieId"].isin(rated_movie_ids)
    ].copy()

    # Score movies by shared genres
    other_movies["score"] = other_movies["genres"].fillna("").apply(
        lambda genres: len(liked_genres.intersection(genres.split("|")))
    )

    # Keep and sort matching recommendations
    recommendations = other_movies[other_movies["score"] > 0]
    recommendations = recommendations.sort_values(
        "score", ascending=False
    )

    if recommendations.empty:
        print("No recommendations found.")
    else:
        print("\nRecommended movies:")
        show_movies(recommendations)


# -----------------------------------------  The program menu  -----------------------------------------
def main():
    try:
        movies = load_movies()
    except FileNotFoundError:
        print("Could not find movies.csv. Put it in the same folder as Main.py.")
        return

    while True:
        message = "  Movie Recommendation System  "
        print("*" * 60)
        print(message.center(60, "*"))
        print("*" * 60)
        print("    1) Search by name")
        print("    2) Search by genre")
        print("    3) Rate a movie")
        print("    4) Recommend movies")
        print("    5) Exit")
        print("*" * 60)

        choice = input("Choose an option: ").strip()

        if choice == "1":
            name = input("Movie name: ").strip()
            show_movies(search_movies(movies, name))
        elif choice == "2":
            genre = input("Genre: ").strip()
            show_movies(filter_by_genre(movies, genre))
        elif choice == "3":
            rate_movie(movies)
        elif choice == "4":
            recommend_movies(movies)
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Wrong input! Choose a number from 1 to 5.")


if __name__ == "__main__":
    main()