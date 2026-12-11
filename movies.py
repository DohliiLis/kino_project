import sqlite3
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "bot.db")

# реализвано:
# - вывод словаря из названия фильмов и их индексов по переданным индексам
# - добавление жанров к фильму

# необходимо реализовать:

# - получние списка жанров фильма по индексу
# - выведение информации о фильме
# - изменение статуса фильма
# - добавление фильма
# - удаление списка фильмов по индексам
# - удаление одного фильма 
# - добавление комментария/таймкода/последней серии/рейтинга/ссылки
# - проверка наличия комментария/таймкода/последней серии/рейтинга/ссылки
# - удаление комментария/таймкода/последней серии/рейтинга/ссылки

# SQL запросы по которым создавались таблицы:

# CREATE TABLE user_movies (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     user_id INTEGER NOT NULL,
#     movie_id INTEGER NOT NULL,
#     status TEXT NOT NULL
#         CHECK (
#             status IN (
#                 'to watch',
#                 'watching',
#                 'completed',
#                 'favorite'
#             )
#         ),
#     watch_link TEXT,
#     personal_comment TEXT,
#     rating REAL
#         CHECK (
#             rating IS NULL
#             OR (
#                 rating >= 0
#                 AND rating <= 10
#                 AND rating * 2 = CAST(rating * 2 AS INTEGER)
#             )
#         ),
#     last_episode TEXT,
#     last_timestamp TEXT,
#     created_at TEXT NOT NULL
#         DEFAULT (
#             strftime('%Y-%m-%d %H:%M:%S', 'now', '+3 hours')
#         ),
#     FOREIGN KEY (movie_id)
#         REFERENCES movies(id)
#         ON DELETE CASCADE
# )

# CREATE TABLE movies (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     title TEXT UNIQUE NOT NULL,
#     type TEXT NOT NULL CHECK (type IN ('serial', 'film')),
#     year INTEGER NOT NULL CHECK (year > 0)
# );

# CREATE TABLE genres (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     name TEXT NOT NULL UNIQUE
# )

# CREATE TABLE movie_genres (
#     movie_id INTEGER NOT NULL,
#     genre_id INTEGER NOT NULL,
#     PRIMARY KEY (movie_id, genre_id),
#     FOREIGN KEY (movie_id)
#         REFERENCES movies(id)
#         ON DELETE CASCADE,
#     FOREIGN KEY (genre_id)
#         REFERENCES genres(id)
#         ON DELETE CASCADE
# )

class Movies:

  def get_movies_names_with_indexes(self, list_idx):
    if not list_idx:
      return None

    request = ",".join("?" for _ in list_idx)

    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute(f"""
      SELECT user_movies.id, movies.title
      FROM movies
      INNER JOIN user_movies
      ON movies.id = user_movies.movie_id
      WHERE user_movies.id IN ({request})
      """,
      list_idx)
      movies_names_with_indexes = cursor.fetchall()

    return {row[1]: row[0] for row in movies_names_with_indexes} if movies_names_with_indexes else None  

  def create_movie(self, name, type, year, user_id):
    if year > datetime.now().year or year <= 0:
      return None
    try:
      with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
        INSERT INTO movies (title, type, year)
        VALUES (?, ?, ?)
        ON CONFLICT(title) DO NOTHING
        """, 
        (name, type, year))
              
        cursor = conn.execute("""
        SELECT id FROM movies
        WHERE title = ?
        """, (name,))

        movie_id = cursor.fetchone()[0]

        cursor = conn.execute("""
        INSERT INTO user_movies (user_id, movie_id, status)
        VALUES (?, ?, 'to watch')
        RETURNING id
        """, (user_id, movie_id))

        user_movie_id = cursor.fetchone()

      return (movie_id, user_movie_id[0]) if user_movie_id else None

    except sqlite3.IntegrityError:
      return None

  def add_genres_to_movie(self, movie_id, genres):
    with sqlite3.connect(DB_NAME) as conn:
      for i in range(len(genres)):
        cursor = conn.execute("""
        INSERT INTO movie_genres (movie_id, genre_id)
        VALUES (?, ?)
        RETURNING *
        """,
        (movie_id, genres[i]))

        result = cursor.fetchone() 
      return True if result is not None else False
