# Movie Recommendation System Documentation

## Problem and Idea

The application helps a user browse movies, search by title or genre, save movies, rate movies, and receive genre-based recommendations.

The project uses one local SQLite database and a pandas DataFrame for loaded movie data. It provides both a Tkinter desktop interface and a terminal menu.

## Objectives

- Provide a practical Python movie application.
- Use functions, DataFrames, sets, and lists as appropriate data structures.
- Keep Tkinter in the interface layer and SQLite in the database layer.
- Separate GUI, terminal, logic, and database responsibilities.
- Keep the code readable for beginner team members.

## Requirements

- Python 3
- pandas
- Tkinter
- SQLite

No HTML, web framework, or additional GUI library is used.

## How to Run

Run the GUI:

```text
"D:\VS code\.venv\Scripts\python.exe" gui.py
```

Run the terminal menu:

```text
"D:\VS code\.venv\Scripts\python.exe" Main.py
```

The database is initialized automatically. If `movies` is empty, `movies.csv` is imported once.

## Features

- Dark navy movie website layout with red and gold accents.
- Top navigation for Home, For You, Saved, and Rated.
- Responsive card grid with 12 visible cards per load.
- Load more button for incremental loading.
- Search mode selector for Title or Genre.
- Title text search with the Enter key or Search button.
- Genre selection through a no-text-entry dropdown.
- Search ignores case, spaces, and hyphens.
- Rating stars 1–5 appear directly on every card.
- Save and Remove actions appear directly on every card.
- Saved page loads from the SQLite `saved` table.
- Rated page loads from the SQLite `ratings` table.
- For You page uses existing genre recommendations.
- Status bar displays results and database messages.

## Screenshots

### Home — browsing and searching movies
![Home page](../screenshots/home.png)

### For You — genre-based recommendations
![For You page](../screenshots/for_you.png)

### Saved — saved movie collection
![Saved page](../screenshots/saved.png)

### Rated — movies with user ratings
![Rated page](../screenshots/rated.png)

## Architecture

```mermaid
flowchart TD
    GUI[gui.py - Tkinter] --> Services[services.py]
    CLI[Main.py - terminal] --> Services
    GUI --> Database[database.py]
    CLI --> Database
    Services --> Database
    Database --> SQLite[(movies.db)]
    CSV[movies.csv] -->|First import| Database
```

- `gui.py`: Tkinter interface, navigation, card grid, search controls, and status bar.
- `Main.py`: terminal interface and program flow.
- `services.py`: title/genre search and recommendation calculations.
- `database.py`: SQLite initialization and database operations.

## Database Diagram

```mermaid
erDiagram
    MOVIES ||--o| RATINGS : "movieId"
    MOVIES ||--o| SAVED : "movieId"

    MOVIES {
        int movieId PK
        text title
        text genres
    }

    RATINGS {
        int movieId PK
        text title
        text genres
        int rating
    }

    SAVED {
        int movieId PK
        text title
        text genres
    }
```

`saved` is created with `CREATE TABLE IF NOT EXISTS`. It does not delete or change existing tables.

## Program Flow

```mermaid
flowchart TD
    Start[Start GUI] --> Load[Initialize SQLite and load movies]
    Load --> Page{Choose page}
    Page -->|Home| Search[Title or genre search]
    Page -->|For You| Recommend[Get genre recommendations]
    Page -->|Saved| Saved[Load saved table]
    Page -->|Rated| Rated[Load ratings table]
    Search --> Cards[Render up to 12 cards]
    Recommend --> Cards
    Saved --> Cards
    Rated --> Cards
    Cards --> Actions{User action}
    Actions -->|Stars| Rating[Save rating 1 to 5]
    Actions -->|Save| Save[Insert saved movie]
    Actions -->|Remove Saved| Remove[Delete saved movie]
    Actions -->|Load more| More[Display 12 more cards]
```

## Data Structures and Why

- **pandas DataFrame:** stores movie rows and supports filtering, empty checks, sorting, and CSV/SQLite loading.
- **Python set:** stores unique genre names and `movieId` values for saved and rating membership checks.
- **Python dict:** maps a rated `movieId` to its user rating for star display.
- **Python list:** stores the all-genre dropdown values.
- **Tkinter Frame and Canvas:** the card grid, vertical scrolling, and responsive layout.
- **SQLite tables:** persist movies, ratings, and saved movies.

## Search and Filters

- Title mode accepts text and normalizes spaces and hyphens.
- Genre mode provides a readonly dropdown containing genres extracted from the database.
- Genre mode never requires the user to type a genre.
- Search is case-insensitive.

## Recommendations

1. Load ratings.
2. Keep ratings of 4 or 5.
3. Collect unique genres from those liked movies.
4. Exclude all already-rated movies.
5. Count shared genres for each remaining movie.
6. Remove zero-score movies.
7. Sort by score descending.

## Card Behavior

Each card shows:

- Movie title.
- Year extracted from the title when present.
- Pipe-separated genres converted into a readable string.
- Five clickable star buttons.
- Save or Remove Saved button.

Only 12 cards are rendered initially. Load more increases the count by 12.

## Function Explanation

### database.py

- `initialize_database()`: creates `movies`, `ratings`, and `saved` if missing and imports CSV data when needed.
- `load_movies()`: loads all movies into a DataFrame.
- `load_ratings()`: loads all ratings into a DataFrame.
- `save_rating(movie_id, title, genres, rating)`: validates 1–5 and replaces a rating.
- `load_saved_movies()`: loads the saved table.
- `save_movie(movie_id, title, genres)`: inserts a saved movie once.
- `remove_saved_movie(movie_id)`: removes a saved movie.

### services.py

- `remove_separators(column)`: removes spaces and hyphens.
- `search_column(movies, column, text)`: performs normalized case-insensitive search.
- `search_movies(movies, name)`: searches titles.
- `filter_by_genre(movies, genre)`: searches genre text.
- `get_recommendations(movies)`: returns recommendations or a status message.

### gui.py

- `set_status(message)`: updates the bottom status bar.
- `get_movie_year(title)`: extracts a year from a title.
- `get_saved_ids()`: loads IDs marked Saved.
- `get_ratings_map()`: maps movie IDs to star ratings.
- `set_card_save(...)`: adds or removes a saved movie and refreshes the page.
- `set_card_rating(...)`: validates and saves a star rating.
- `create_card(parent, movie)`: creates one professional movie card.
- `clear_cards()`: removes old card widgets.
- `render_cards()`: lays cards in a responsive grid.
- `load_more()`: increases visible card count by 12.
- `fit_cards(event)`: calculates columns from window width.
- `search_movies_ui()`: runs Title or Genre search.
- `show_page(page_name)`: switches Home, For You, Saved, or Rated.
- `configure_theme()`: applies the clam theme and colors.

### Main.py

- `show_movies(result)`: prints up to ten terminal rows.
- `ask_text(message)`: requires non-empty terminal text.
- `rate_movie(movies)`: searches and saves a terminal rating.
- `recommend_movies(movies)`: prints recommendations or a message.
- `main()`: runs the terminal menu.

## Error Handling

- Database startup errors show an error popup because the app cannot continue.
- Save, remove, and rating database errors appear in the status bar.
- Invalid ratings outside 1–5 raise `ValueError`.
- Empty title searches show a status message.
- Genre mode cannot accept text outside the dropdown.
- Empty pages show appropriate messages.
- Existing `movies.db` is never deleted.

## Testing Steps

1. Run GUI with the approved interpreter.
2. Test Home at 760x540, 900x650, 1100x760, and 1280x900.
3. Confirm card columns increase as the window grows.
4. Confirm Home initially renders 12 cards.
5. Press Enter with a title and verify matching cards.
6. Switch to Genre and select a dropdown genre.
7. Verify clicking stars saves 1–5.
8. Open Rated and verify all rated cards.
9. Save a movie and open Saved.
10. Remove it and confirm it disappears.
11. Open For You after a 4 or 5 rating.
12. Confirm Load more adds cards.
13. Run the terminal menu and test existing search/rate/recommend features.

## GUI Design

The interface uses ttk `clam` with dark navy backgrounds, red navigation and buttons, gold highlights, white text, and muted secondary text. The card grid scrolls vertically and recalculates its columns on resize.

## Limitations

- Recommendations are based on shared genres, not machine learning or collaborative filtering.
- The GUI has one local rating and saved collection, without separate user accounts.
- The year is extracted from the title text.
- Load more is a fixed 12-card increment.
- The terminal menu does not yet expose Saved operations.

## Future Work

- Add automatic tests for database and search functions.
- Add weighted recommendations.
- Improve title ranking.
- Add pagination for the terminal.
- Add a configurable card page size.

## Team Responsibilities

| Member | Responsibility | File |
|---|---|---|
| Youssef Mostafa | Terminal interface, program flow and connecting the layers | Main.py |
| Abdelrahman Osama | Graphical user interface | gui.py |
| Edward Elia | Database tables, saving and loading | database.py |
| Mazen Ahmed | Search and recommendation logic | services.py |
