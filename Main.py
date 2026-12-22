#--------------------------------------------------------------------------------------------------------------------------------
                                            ########################################
                                            #     MOVIE RECOMMENDATION SYSTEM      #
                                            ########################################
#--------------------------------------------------------------------------------------------------------------------------------
# Terminal interface
import sqlite3

from database import load_movies, save_rating
from services import search_movies, filter_by_genre, get_recommendations


# Display up to 10 movies
def show_movies(result):
    if result.empty:
        print("No movies found")
    else:
        print(result[["title", "genres"]].head(10).to_string(index=False))


# Keep asking until the user types something
def ask_text(message):
    while True:
        text = input(message).strip()

        if text:
            return text

        print("Input cannot be empty.")


# Ask the user to rate a movie
def rate_movie(movies):
    name = ask_text("Movie name: ")
    result = search_movies(movies, name)

    if result.empty:
        print("No movies found!")
        return

    movie = result.iloc[0]
    print(f"Selected movie: {movie['title']}")
    rating = input("Rate the movie from 1 to 5: ").strip()

    if rating in ["1", "2", "3", "4", "5"]:
        try:
            save_rating(
                movie["movieId"],
                movie["title"],
                movie["genres"],
                int(rating)
            )
            print("Rating saved successfully!")
        except (sqlite3.Error, ValueError) as error:
            print(f"Could not save the rating: {error}")
    else:
        print("Invalid input! Please enter a number from 1 to 5.")


# Print the recommendations in the terminal
def recommend_movies(movies):
    recommendations, message = get_recommendations(movies)

    if recommendations is None:
        print(message)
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
    except sqlite3.Error as error:
        print(f"Database error: {error}")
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
            name = ask_text("Movie name: ")
            show_movies(search_movies(movies, name))
        elif choice == "2":
            genre = ask_text("Genre: ")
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