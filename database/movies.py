import sqlite3
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "bot.db")

# реализвано:
# - вывод словаря из названия фильмов и их индексов по переданным индексам
# - добавление жанров к фильму
# - добавление фильма
# - получние списка жанров фильма по индексу
# - выведение информации о фильме
# - изменение статуса фильма
# - получение статуса фильма
# - добавление комментария/таймкода/последней серии/рейтинга/ссылки
# - проверка наличия комментария/таймкода/последней серии/рейтинга/ссылки

# необходимо реализовать:

# - удаление списка фильмов по индексам
# - удаление одного фильма 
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

  def get_movie_genres(self, user_movie_id):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      SELECT name
      FROM genres
      INNER JOIN movie_genres
      ON genres.id = movie_genres.genre_id
      INNER JOIN user_movies
      ON user_movies.movie_id = movie_genres.movie_id
      WHERE user_movies.id = ?
      """,
      (user_movie_id,))
      genres = cursor.fetchall()

    return ", ".join(row[0] for row in genres) if genres else None

  def get_movie_info(self, user_movie_id):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      SELECT movies.title, movies.type, movies.year, user_movies.status, user_movies.watch_link, user_movies.last_episode, user_movies.last_timestamp
      FROM movies
      INNER JOIN user_movies
      ON movies.id = user_movies.movie_id
      WHERE user_movies.id = ?
      """,
      (user_movie_id,))

      movie_info = cursor.fetchone()

    return {"title": movie_info[0], "type": movie_info[1], "year": movie_info[2], "status": movie_info[3], "watch_link": movie_info[4], 
            "last_episode": movie_info[5], "last_timestamp": movie_info[6]} if movie_info is not None else None

  def get_personal_movie_info(self, user_movie_id):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      SELECT personal_comment, rating
      FROM user_movies
      WHERE id = ?
      """,
      (user_movie_id,))

      personal_info = cursor.fetchone()

    return {"personal_comment": personal_info[0], "rating": personal_info[1]} if personal_info is not None else None

  def change_movie_status(self, movie_id, new_status):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      UPDATE user_movies
      SET status = ?
      WHERE id = ?
      RETURNING *
      """,
      (new_status, movie_id))

      result = cursor.fetchall()
    return True if result else False

  def take_movie_status(self, movie_id):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      SELECT status
      FROM user_movies
      WHERE id = ?
      """,
      (movie_id,))

      current_status = cursor.fetchone()

    return current_status[0] if current_status is not None else None

  def set_personal_info(self, movie_id, set_to, info):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute(f"""
      UPDATE user_movies
      SET {set_to} = ?
      WHERE id = ?
      RETURNING *
      """,
      (info, movie_id))

      result = cursor.fetchall()

    return True if result else False

  def is_info_is_NULL(self, movie_id, take_from):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute(f"""
      SELECT {take_from}
      FROM user_movies
      WHERE id = ?
      """,
      (movie_id,))

      result = cursor.fetchone()

    return True if result[0] is None else False

  def delete_personal_info(self, movie_id, delete_from):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute(f"""
      UPDATE user_movies
      SET {delete_from} = NULL
      WHERE id = ?
      RETURNING *
      """,
      (movie_id, ))
      
      result = cursor.fetchall()

    return True if result else False
