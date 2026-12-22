# Movie Recommendation System

A Python desktop application that helps users discover movies by title or genre, save personal ratings, and receive recommendations based on genres they like.

## Features

- Search movies by title.
- Filter movies by genre.
- Rate a selected movie from 1 to 5.
- Recommend unrated movies that share genres with movies rated 4 or 5.
- Store movie and rating data in a local SQLite database.

## Technologies

- Python
- Tkinter for the graphical user interface
- pandas for reading and working with movie data
- SQLite for storing movies and ratings

Tkinter and SQLite are included with Python. pandas must be installed separately.

## Project Files

```text
Movie_Recommendation_System/
├── gui.py       # Graphical user interface
├── Main.py      # Movie search, database, and recommendation functions
├── movies.csv   # Initial movie dataset
├── movies.db    # SQLite database, created by the application
└── README.md    # Project documentation
```

## Requirements

- Python 3
- pandas

Install pandas with:

```bash
pip install pandas
```

## Running the Application

Keep `gui.py`, `Main.py`, and `movies.csv` in the same folder. Open a terminal in that folder and run:

```bash
python gui.py
```

The first run creates `movies.db` and imports the movie data from `movies.csv`. If an older `my_ratings.csv` file is present, the application can import its ratings during database initialization.

## Using the Application

1. Open the **Search and Rate** tab.
2. Choose **Title** or **Genre**, enter a search term, and click **Search**.
3. Select a movie from the results.
4. Choose a rating from 1 to 5 and click **Rate Selected Movie**.
5. Open the **Recommendations** tab and click **Show Recommendations**.

Recommendations are based on the genres of movies rated 4 or 5. Movies that the user has already rated are excluded.

## Database Design

The SQLite database contains two tables:

### `movies`

| Column | Description |
|---|---|
| `movieId` | Unique movie identifier |
| `title` | Movie title |
| `genres` | Movie genres separated by `|` |

### `ratings`

| Column | Description |
|---|---|
| `movieId` | Movie identifier; one saved rating per movie |
| `title` | Movie title |
| `genres` | Movie genres |
| `rating` | User rating from 1 to 5 |

## Team Members

- Abdelrahman Osama
- Edward Elia
- Mazen Ahmed
- Youssef Mostafa

## Notes

Keep `movies.csv` in the project folder. If `movies.db` is deleted, the application uses this file to recreate the movie database.
Recommendations are based on shared genres with movies rated 4 or 5. This is a simple demonstration of data processing and recommendation logic.