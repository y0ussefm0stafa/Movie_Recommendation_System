# Logic layer: search and recommendations
from database import load_ratings


# Remove spaces and hyphens: "Toy Story" -> "ToyStory"
def remove_separators(column):
    return column.str.replace(" ", "").str.replace("-", "")


# Search inside a column, ignoring case, spaces and hyphens
def search_column(movies, column, text):
    text = str(text).strip().replace(" ", "").replace("-", "")
    if not text:
        return movies.iloc[0:0]
    values = remove_separators(movies[column])
    return movies[values.str.contains(text, case=False, regex=False, na=False)]


# Search movies by title
def search_movies(movies, name):
    return search_column(movies, "title", name)


# Filter movies by genre
def filter_by_genre(movies, genre):
    return search_column(movies, "genres", genre)


# Return (recommendations, message). Used by both the menu and the GUI
def get_recommendations(movies):
    ratings = load_ratings()

    if ratings.empty:
        return None, "Rate some movies first."

    liked = ratings[ratings["rating"] >= 4]

    if liked.empty:
        return None, "Rate a movie 4 or 5 first."

    # Collect genres from liked movies
    liked_movies = movies[movies["movieId"].isin(liked["movieId"])]
    liked_genres = set()

    for genres in liked_movies["genres"].dropna():
        liked_genres.update(genres.split("|"))

    # Exclude movies already rated
    other_movies = movies[~movies["movieId"].isin(ratings["movieId"])].copy()

    # Score movies by shared genres
    other_movies["score"] = other_movies["genres"].fillna("").apply(
        lambda genres: len(liked_genres.intersection(genres.split("|")))
    )

    recommendations = other_movies[other_movies["score"] > 0]

    if recommendations.empty:
        return None, "No recommendations found."

    return recommendations.sort_values("score", ascending=False), ""