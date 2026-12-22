import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

from database import load_movies, save_rating
from services import search_movies, filter_by_genre, get_recommendations


try:
    movies = load_movies()
except (FileNotFoundError, sqlite3.Error) as error:
    messagebox.showerror("Error", f"Could not load the movies:\n{error}")
    raise SystemExit


def show_results(tree, results):
    # Clear the current table
    for item in tree.get_children():
        tree.delete(item)

    # Add the new results
    for _, movie in results.head(100).iterrows():
        tree.insert(
            "",
            "end",
            iid=str(movie["movieId"]),
            values=(movie["title"], movie["genres"])
        )


def search_movies_ui():
    query = search_entry.get().strip()
    mode = search_type.get()

    if not query:
        messagebox.showinfo("Search", "Enter a movie name or genre.")
        return

    if mode == "Title":
        results = search_movies(movies, query)
    else:
        results = filter_by_genre(movies, query)

    show_results(search_tree, results)

    if results.empty:
        messagebox.showinfo("Search", "No movies found.")


def rate_selected_movie():
    selected = search_tree.selection()

    if not selected:
        messagebox.showinfo("Rating", "Search for a movie and select it first.")
        return

    rating = rating_box.get()

    if not rating:
        messagebox.showinfo("Rating", "Choose a rating from 1 to 5.")
        return

    movie_id = int(selected[0])
    movie = movies[movies["movieId"] == movie_id].iloc[0]

    try:
        save_rating(movie_id, movie["title"], movie["genres"], int(rating))
    except sqlite3.Error as error:
        messagebox.showerror("Error", f"Could not save the rating:\n{error}")
        return

    messagebox.showinfo("Rating", f"Saved your rating for {movie['title']}.")


def recommend_movies_ui():
    results, message = get_recommendations(movies)

    if results is None:
        messagebox.showinfo("Recommendations", message)
        return

    show_results(recommendation_tree, results)


# Main window
root = tk.Tk()
root.title("Movie Recommendation System")
root.geometry("800x600")

title = tk.Label(
    root,
    text="Movie Recommendation System",
    font=("Arial", 20, "bold")
)
title.pack(pady=15)

tabs = ttk.Notebook(root)
tabs.pack(fill="both", expand=True, padx=15, pady=10)

search_tab = ttk.Frame(tabs, padding=10)
recommendation_tab = ttk.Frame(tabs, padding=10)

tabs.add(search_tab, text="Search and Rate")
tabs.add(recommendation_tab, text="Recommendations")

# Search controls
search_controls = ttk.Frame(search_tab)
search_controls.pack(fill="x", pady=8)

search_type = ttk.Combobox(
    search_controls,
    values=["Title", "Genre"],
    state="readonly",
    width=12
)
search_type.set("Title")
search_type.pack(side="left", padx=5)

search_entry = ttk.Entry(search_controls)
search_entry.pack(side="left", fill="x", expand=True, padx=5)
# Pressing Enter runs the search
search_entry.bind("<Return>", lambda event: search_movies_ui())

search_button = ttk.Button(
    search_controls,
    text="Search",
    command=search_movies_ui
)
search_button.pack(side="left", padx=5)

# Search results table
search_tree = ttk.Treeview(
    search_tab,
    columns=("title", "genres"),
    show="headings",
    height=14
)
search_tree.heading("title", text="Movie Title")
search_tree.heading("genres", text="Genres")
search_tree.column("title", width=400)
search_tree.column("genres", width=300)
search_tree.pack(fill="both", expand=True, pady=8)

# Rating controls
rating_controls = ttk.Frame(search_tab)
rating_controls.pack(pady=8)

ttk.Label(rating_controls, text="Rating:").pack(side="left", padx=5)

rating_box = ttk.Combobox(
    rating_controls,
    values=["1", "2", "3", "4", "5"],
    state="readonly",
    width=5
)
rating_box.pack(side="left", padx=5)

ttk.Button(
    rating_controls,
    text="Rate Selected Movie",
    command=rate_selected_movie
).pack(side="left", padx=5)

# Recommendation results
ttk.Button(
    recommendation_tab,
    text="Show Recommendations",
    command=recommend_movies_ui
).pack(pady=8)

recommendation_tree = ttk.Treeview(
    recommendation_tab,
    columns=("title", "genres"),
    show="headings",
    height=18
)
recommendation_tree.heading("title", text="Movie Title")
recommendation_tree.heading("genres", text="Genres")
recommendation_tree.column("title", width=400)
recommendation_tree.column("genres", width=300)
recommendation_tree.pack(fill="both", expand=True, pady=8)

root.mainloop()