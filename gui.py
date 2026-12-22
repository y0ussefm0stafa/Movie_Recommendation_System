import re
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import ctypes

from database import (
    load_movies,
    load_ratings,
    load_saved_movies,
    remove_saved_movie,
    save_movie,
    save_rating,
)
from services import filter_by_genre, get_recommendations, search_movies


PAGE_SIZE = 12


try:
    movies = load_movies()
except (FileNotFoundError, sqlite3.Error) as error:
    messagebox.showerror("Error", f"Could not load the movies:\n{error}")
    raise SystemExit


current_page = "Home"
current_results = movies.copy()
visible_count = PAGE_SIZE
card_widgets = {}
previous_grid_rows = 0


try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except (AttributeError, OSError):
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except (AttributeError, OSError):
        pass


root = tk.Tk()
root.title("Movie Recommendation System")
root.geometry("1100x760")
root.minsize(760, 540)


def set_status(message):
    status_label.configure(text=message)


def get_movie_year(title):
    match = re.search(r"\((\d{4})\)\s*$", str(title))
    return match.group(1) if match else "Year unknown"


def get_card_title(title):
    return re.sub(r"\s*\(\d{4}\)\s*$", "", str(title)).strip()


def get_saved_ids():
    try:
        saved = load_saved_movies()
        return set(saved["movieId"].astype(int).tolist())
    except sqlite3.Error as error:
        set_status(f"Could not load saved movies: {error}")
        return set()


def get_ratings_map():
    try:
        ratings = load_ratings()
        if ratings.empty:
            return {}
        return dict(zip(ratings["movieId"].astype(int), ratings["rating"].astype(int)))
    except sqlite3.Error as error:
        set_status(f"Could not load ratings: {error}")
        return {}


def set_card_save(movie_id, title, genres):
    saved_ids = get_saved_ids()

    if movie_id in saved_ids:
        try:
            remove_saved_movie(movie_id)
            set_status(f"Removed {title} from Saved.")
        except sqlite3.Error as error:
            set_status(f"Could not remove saved movie: {error}")
            return
    else:
        try:
            save_movie(movie_id, title, genres)
            set_status(f"Saved {title}.")
        except sqlite3.Error as error:
            set_status(f"Could not save movie: {error}")
            return

    refresh_current_page()


def set_card_rating(movie_id, title, genres, rating):
    try:
        save_rating(movie_id, title, genres, rating)
        set_status(f"Rated {title}: {rating} out of 5.")
        refresh_current_page()
    except (sqlite3.Error, ValueError) as error:
        set_status(f"Could not save the rating: {error}")


def clear_cards():
    for widget in card_grid.winfo_children():
        widget.destroy()
    card_widgets.clear()


def create_card(parent, movie):
    movie_id = int(movie["movieId"])
    full_title = str(movie["title"])
    title = get_card_title(full_title)
    genres = str(movie["genres"]) if not pd_is_empty(movie["genres"]) else "Unknown"

    card = tk.Frame(
        parent,
        height=260,
        bg="#151C2F",
        highlightthickness=1,
        highlightbackground="#303B63",
    )
    card.grid_propagate(False)

    title_label = tk.Label(
        card,
        text=title,
        bg="#151C2F",
        fg="#FFFFFF",
        font=("Segoe UI", 11, "bold"),
        wraplength=190,
        justify="left",
        anchor="w",
    )
    title_label.pack(fill="x", padx=12, pady=(12, 4))

    tk.Label(
        card,
        text=get_movie_year(full_title),
        bg="#151C2F",
        fg="#D4AF37",
        font=("Segoe UI", 9),
        anchor="w",
    ).pack(fill="x", padx=12)

    genre_text = genres.replace("|", "  |  ")
    tk.Label(
        card,
        text=genre_text,
        bg="#151C2F",
        fg="#B9C0CF",
        font=("Segoe UI", 8),
        wraplength=190,
        justify="left",
        anchor="w",
    ).pack(fill="x", padx=12, pady=(8, 7))

    ratings = get_ratings_map()
    saved_ids = get_saved_ids()

    rating_row = tk.Frame(card, bg="#151C2F")
    rating_row.pack(fill="x", padx=12)
    tk.Label(
        rating_row,
        text="Rate:",
        bg="#151C2F",
        fg="#FFFFFF",
        font=("Segoe UI", 9),
    ).pack(side="left", padx=(0, 6))

    selected_rating = ratings.get(movie_id, 0)
    for star_number in range(1, 6):
        star_text = "★" if star_number <= selected_rating else "☆"
        star_button = tk.Button(
            rating_row,
            text=star_text,
            command=lambda number=star_number, mid=movie_id, mt=title, mg=genres:
                set_card_rating(mid, mt, mg, number),
            bg="#151C2F",
            fg="#D4AF37",
            activebackground="#303B63",
            activeforeground="#FFFFFF",
            relief="flat",
            bd=0,
            padx=2,
            font=("Segoe UI", 12),
            cursor="hand2",
        )
        star_button.pack(side="left")

    is_saved = movie_id in saved_ids
    save_button = ttk.Button(
        card,
        text="Remove Saved" if is_saved else "Save",
        style="Cinema.TButton",
        command=lambda mid=movie_id, mt=title, mg=genres:
            set_card_save(mid, mt, mg),
    )
    save_button.pack(side="bottom", fill="x", padx=12, pady=(8, 12))

    card_widgets[movie_id] = card
    return card


def pd_is_empty(value):
    return value is None or (isinstance(value, float) and str(value) == "nan")


def render_cards():
    global cards_per_row, previous_grid_rows

    clear_cards()
    shown_movies = current_results.head(visible_count)
    if len(shown_movies):
        max_columns = max(1, min(6, card_canvas.winfo_width() // 236))
        cards_per_row = max(
            columns for columns in range(1, max_columns + 1)
            if len(shown_movies) % columns == 0
        )

    for column in range(6):
        card_grid.grid_columnconfigure(column, weight=0, uniform="")
    row_count = (len(shown_movies) + cards_per_row - 1) // cards_per_row
    for row in range(max(previous_grid_rows, row_count)):
        card_grid.grid_rowconfigure(row, weight=0, uniform="")

    for column in range(cards_per_row):
        card_grid.grid_columnconfigure(column, weight=1, uniform="movie_cards")

    for row in range(row_count):
        card_grid.grid_rowconfigure(row, weight=1, uniform="movie_rows")
    previous_grid_rows = row_count

    for index, (_, movie) in enumerate(shown_movies.iterrows()):
        card = create_card(card_grid, movie)
        row = index // cards_per_row
        column = index % cards_per_row
        card.grid(row=row, column=column, padx=8, pady=8, sticky="nsew")

    has_more = visible_count < len(current_results)
    load_button.grid_forget()
    if has_more:
        load_button.grid(row=1, column=0, pady=(4, 10))
    else:
        set_status(f"{len(current_results)} movies shown.")

    card_canvas.update_idletasks()
    card_canvas.configure(scrollregion=card_canvas.bbox("all"))


def load_more():
    global visible_count
    visible_count += PAGE_SIZE
    render_cards()


def fit_cards(event=None):
    global cards_per_row
    width = card_canvas.winfo_width()
    cards_per_row = max(1, min(6, width // 236))
    if card_grid.winfo_ismapped():
        render_cards()


def refresh_current_page():
    show_page(current_page)


def show_home_results(results):
    global current_results, visible_count
    current_results = results
    visible_count = PAGE_SIZE
    render_cards()


def search_movies_ui():
    query = search_entry.get().strip()
    mode = search_type.get()

    if mode == "Title":
        if not query:
            set_status("Enter a movie title.")
            return
        results = search_movies(movies, query)
    else:
        selected_genre = genre_box.get().strip()
        if not selected_genre:
            set_status("Choose a genre.")
            return
        results = filter_by_genre(movies, selected_genre)

    show_home_results(results)
    set_status(f"{len(results)} movies found.")


def show_page(page_name):
    global current_page, current_results, visible_count
    current_page = page_name

    for name, button in nav_buttons.items():
        if name == page_name:
            button.configure(style="NavActive.TButton")
        else:
            button.configure(style="Nav.TButton")

    if page_name == "Home":
        search_frame.grid()
        show_home_results(movies)
        set_status("Browse the movie collection.")
    elif page_name == "For You":
        search_frame.grid_remove()
        recommendations, message = get_recommendations(movies)
        if recommendations is None:
            current_results = movies.iloc[0:0]
            visible_count = PAGE_SIZE
            render_cards()
            set_status(message)
        else:
            show_home_results(recommendations)
            set_status("Recommendations based on your 4 and 5 star ratings.")
    elif page_name == "Saved":
        search_frame.grid_remove()
        try:
            saved = load_saved_movies()
            current_results = movies[movies["movieId"].isin(saved["movieId"])]
            visible_count = PAGE_SIZE
            render_cards()
            set_status(f"{len(current_results)} saved movies.")
        except sqlite3.Error as error:
            set_status(f"Could not load saved movies: {error}")
    elif page_name == "Rated":
        search_frame.grid_remove()
        try:
            ratings = load_ratings()
            current_results = movies[movies["movieId"].isin(ratings["movieId"])]
            visible_count = PAGE_SIZE
            render_cards()
            set_status(f"{len(current_results)} rated movies.")
        except sqlite3.Error as error:
            set_status(f"Could not load rated movies: {error}")


def configure_theme():
    style = ttk.Style(root)
    style.theme_use("clam")

    navy = "#0B1020"
    panel = "#151C2F"
    red = "#C62828"
    gold = "#D4AF37"
    white = "#FFFFFF"
    muted = "#B9C0CF"

    root.configure(bg=navy)
    style.configure("TFrame", background=navy)
    style.configure("Top.TFrame", background="#070A12")
    style.configure("Content.TFrame", background=navy)

    style.configure("Logo.TLabel",
                    background="#070A12",
                    foreground=gold,
                    font=("Segoe UI", 16, "bold"))
    style.configure("SearchLabel.TLabel",
                    background=panel,
                    foreground=white,
                    font=("Segoe UI", 9, "bold"))
    style.configure("Status.TLabel",
                    background="#070A12",
                    foreground=white,
                    font=("Segoe UI", 9),
                    padding=(12, 7))

    style.configure("Nav.TButton",
                    background="#070A12",
                    foreground=muted,
                    borderwidth=0,
                    padding=(12, 10),
                    font=("Segoe UI", 9, "bold"))
    style.map("Nav.TButton",
              background=[("active", "#20294A")],
              foreground=[("active", gold)])
    style.configure("NavActive.TButton",
                    background=red,
                    foreground=white,
                    borderwidth=0,
                    padding=(12, 10),
                    font=("Segoe UI", 9, "bold"))

    style.configure("Cinema.TButton",
                    background=red,
                    foreground=white,
                    borderwidth=0,
                    padding=(12, 7),
                    font=("Segoe UI", 9, "bold"))
    style.map("Cinema.TButton",
              background=[("active", "#E53935"), ("pressed", "#8E1B1B")])

    style.configure("TEntry",
                    foreground=white,
                    fieldbackground="#20294A",
                    bordercolor=gold,
                    insertcolor=white,
                    padding=7)
    style.configure("TCombobox",
                    foreground=white,
                    fieldbackground="#20294A",
                    bordercolor=gold,
                    arrowcolor=gold,
                    padding=6)
    style.map("TCombobox", fieldbackground=[("readonly", "#20294A")])


configure_theme()

top_bar = ttk.Frame(root, style="Top.TFrame", height=58)
top_bar.grid(row=0, column=0, sticky="ew")
top_bar.grid_propagate(False)
top_bar.grid_columnconfigure(1, weight=1)

ttk.Label(top_bar, text="CINEMA+", style="Logo.TLabel").grid(
    row=0, column=0, padx=(16, 26), pady=12
)

nav_buttons = {}
nav_frame = ttk.Frame(top_bar, style="Top.TFrame")
nav_frame.grid(row=0, column=1, sticky="w")
for name in ("Home", "For You", "Saved", "Rated"):
    button = ttk.Button(
        nav_frame,
        text=name,
        style="Nav.TButton",
        command=lambda page=name: show_page(page),
    )
    button.pack(side="left", padx=2)
    nav_buttons[name] = button

content = ttk.Frame(root, style="Content.TFrame")
content.grid(row=1, column=0, sticky="nsew", padx=12, pady=(10, 8))
root.grid_rowconfigure(1, weight=1)
root.grid_columnconfigure(0, weight=1)
content.grid_rowconfigure(1, weight=1)
content.grid_columnconfigure(0, weight=1)

search_frame = ttk.Frame(content, style="TFrame")
search_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))

ttk.Label(search_frame, text="Search by", style="SearchLabel.TLabel").pack(
    side="left", padx=(8, 6)
)

search_type = ttk.Combobox(
    search_frame,
    values=["Title", "Genre"],
    state="readonly",
    width=10,
)
search_type.set("Title")
search_type.pack(side="left", padx=(0, 8))

search_entry = ttk.Entry(search_frame)
search_entry.pack(side="left", fill="x", expand=True)
search_entry.bind("<Return>", lambda event: search_movies_ui())

genre_box = ttk.Combobox(search_frame, state="readonly")
genres = sorted({
    genre
    for value in movies["genres"].dropna()
    for genre in str(value).split("|")
    if genre
})
genre_box["values"] = genres

search_button = ttk.Button(
    search_frame,
    text="Search",
    style="Cinema.TButton",
    command=search_movies_ui,
)
search_button.pack(side="left", padx=(8, 8))


def change_search_mode(event=None):
    if search_type.get() == "Title":
        genre_box.pack_forget()
        search_entry.pack(side="left", fill="x", expand=True)
    else:
        search_entry.pack_forget()
        genre_box.pack(side="left", fill="x", expand=True)
        if genres:
            genre_box.set(genres[0])


search_type.bind("<<ComboboxSelected>>", change_search_mode)

cards_container = ttk.Frame(content, style="Content.TFrame")
cards_container.grid(row=1, column=0, sticky="nsew")
cards_container.grid_rowconfigure(0, weight=1)
cards_container.grid_columnconfigure(0, weight=1)

card_canvas = tk.Canvas(
    cards_container,
    bg="#0B1020",
    highlightthickness=0,
    borderwidth=0,
)
card_canvas.grid(row=0, column=0, sticky="nsew")

scrollbar = ttk.Scrollbar(cards_container, orient="vertical", command=card_canvas.yview)
scrollbar.grid(row=0, column=1, sticky="ns")
card_canvas.configure(yscrollcommand=scrollbar.set)

card_grid = tk.Frame(card_canvas, bg="#0B1020")
card_window = card_canvas.create_window((0, 0), window=card_grid, anchor="nw")


def resize_card_canvas(event):
    card_canvas.itemconfigure(card_window, width=event.width)
    fit_cards()


card_canvas.bind("<Configure>", resize_card_canvas)

load_button = ttk.Button(
    cards_container,
    text="Load more",
    style="Cinema.TButton",
    command=load_more,
)

status_label = ttk.Label(
    root,
    text="Ready",
    style="Status.TLabel",
    anchor="w",
)
status_label.grid(row=2, column=0, sticky="ew")

cards_per_row = 4
show_page("Home")
root.mainloop()
