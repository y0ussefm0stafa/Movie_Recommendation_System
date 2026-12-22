# Movie Recommendation System

A Python desktop movie browser that searches a MovieLens-based dataset, saves movies, stores ratings, and recommends movies using shared genres.

## Features

- Professional dark cinema interface using only Tkinter and ttk.
- Top navigation for Home, For You, Saved, and Rated pages.
- Responsive movie-card grid with title, year, genres, star ratings, and Save/Remove button.
- Load more button instead of rendering all movies at once.
- Title search or a genre dropdown.
- Enter key runs title searches.
- Save and remove movies using a new SQLite `saved` table.
- View all rated movies and the user's rating.
- Recommendations use movies rated 4 or 5 and the existing genre recommendation logic.
- Status bar for messages.

## Screenshots

### Home — browse and search movies
![Home page](screenshots/home.png)

### For You — genre-based recommendations
![For You page](screenshots/for_you.png)

### Saved — your saved movies
![Saved page](screenshots/saved.png)

### Rated — movies you have rated
![Rated page](screenshots/rated.png)

Full documentation: [docs/DOCUMENTATION.md](docs/DOCUMENTATION.md)

## Requirements

- Python 3
- pandas
- Tkinter
- SQLite

No web framework or additional GUI library is used.

## Run

Use the project virtual environment interpreter:

```text
"D:\VS code\.venv\Scripts\python.exe" gui.py
"D:\VS code\.venv\Scripts\python.exe" Main.py
```

On first database initialization, the application creates `movies.db` tables and imports `movies.csv` when the movies table is empty.

## Project Files

| File | Responsibility |
|---|---|
| `gui.py` | Graphical interface and movie cards |
| `Main.py` | Terminal interface |
| `services.py` | Search and recommendation logic |
| `database.py` | SQLite and pandas database operations |
| `movies.csv` | Initial movie dataset |

## Architecture

```mermaid
flowchart TD
    GUI[gui.py] --> Services[services.py]
    CLI[Main.py] --> Services
    GUI --> Database[database.py]
    CLI --> Database
    Services --> Database
    Database --> SQLite[(movies.db)]
    CSV[movies.csv] -->|First import| Database
```

## Database Tables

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

The new `saved` table does not alter or delete the existing `movies` and `ratings` tables.

## Team Responsibilities

| Member | Responsibility | File |
|---|---|---|
| Youssef Mostafa | Terminal interface, program flow and connecting the layers | Main.py |
| Abdelrahman Osama | Graphical user interface | gui.py |
| Edward Elia | Database tables, saving and loading | database.py |
| Mazen Ahmed | Search and recommendation logic | services.py |
