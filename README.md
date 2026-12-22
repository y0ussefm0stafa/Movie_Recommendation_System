# Movie Recommendation System

A Python desktop application that helps users discover movies by title or genre, rate them, and get recommendations based on the genres they like.

## Features

- Search by title or genre (ignores letter case, spaces and hyphens)
- Press Enter or click Search
- Rate a movie from 1 to 5
- Recommendations based on movies rated 4 or 5
- Graphical interface and terminal menu
- All data stored in SQLite

## Screenshots

### Search and Rate
![Search and Rate](screenshots/search.png)

### Recommendations
![Recommendations](screenshots/recommendations.png)

## Requirements and Running

- Python 3
- pandas (Tkinter and SQLite come with Python)

```bash
pip install pandas
python gui.py     # graphical interface
python Main.py    # terminal menu
```

The first run creates `movies.db` and imports `movies.csv` into it.

## Project Files

| File | Responsibility |
|---|---|
| `gui.py` | Graphical interface |
| `Main.py` | Terminal interface |
| `services.py` | Search and recommendation logic |
| `database.py` | All SQLite operations |
| `movies.csv` | Initial movie dataset (MovieLens) |

## Software Design

```mermaid
flowchart TD
    GUI[gui.py] --> S[services.py]
    CLI[Main.py] --> S
    GUI --> D[database.py]
    CLI --> D
    S --> D
    D --> DB[(movies.db)]
    CSV[movies.csv] -->|first run| D
```

## Database Design

```mermaid
erDiagram
    movies ||--o| ratings : "rated as"
    movies {
        int movieId PK
        string title
        string genres
    }
    ratings {
        int movieId PK
        string title
        string genres
        int rating
    }
```

## Program Flow

```mermaid
flowchart TD
    A[Start] --> B[Load movies]
    B --> C[Search by title or genre]
    C --> D[Select a movie]
    D --> E[Rate from 1 to 5]
    E --> F[Save rating in SQLite]
    F --> G[Show recommendations]
```

## How Recommendations Work

1. Take the movies rated 4 or 5.
2. Collect all their genres.
3. Exclude movies that are already rated.
4. Give each movie a score equal to the number of genres it shares.
5. Show the movies with the highest scores first.

## Team Members

- Abdelrahman Osama
- Edward Elia
- Mazen Ahmed
- Youssef Mostafa