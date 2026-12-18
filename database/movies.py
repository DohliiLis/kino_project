import sqlite3
from contextlib import closing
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
# - удаление комментария/таймкода/последней серии/рейтинга/ссылки
# - сохранение просмотра и связи со списком в одной транзакции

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
#     year INTEGER NOT NULL CHECK (year > 0),
#     normalized_title TEXT UNIQUE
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

  def normalize_title(self, title):
    return title.strip().casefold()

  def get_normalise_title(self, user_movie_id):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      cursor = conn.execute("""
      SELECT normalized_title
      FROM movies
      JOIN user_movies
      ON user_movies.movie_id = movies.id
      WHERE user_movies.id = ?
      """,
      (user_movie_id,))

      normalized = cursor.fetchone()

    return normalized[0] if normalized is not None else None

  def get_movies_names_with_indexes(self, list_idx):
    if not list_idx:
      return None

    request = ",".join("?" for _ in list_idx)

    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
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

  def create_movie(self, name, type, year, user_id, list_id, genres):
    if year > datetime.now().year or year <= 0:
      return None

    name = name.strip()
    normalized_title = self.normalize_title(name)

    try:
      with closing(sqlite3.connect(DB_NAME)) as conn, conn:
        cursor = conn.execute("""
        INSERT INTO movies (title, normalized_title, type, year)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(normalized_title) DO NOTHING
        """,
        (name, normalized_title, type, year))

        is_new = cursor.rowcount == 1
        cursor = conn.execute("""
        SELECT id, type, year FROM movies
        WHERE normalized_title = ?
        """, (normalized_title,))

        movie_id, stored_type, stored_year = cursor.fetchone()
        if not is_new:
          duplicate = conn.execute("""
          SELECT 1 FROM list_movies JOIN user_movies ON user_movies.id = list_movies.user_movie_id
          WHERE list_movies.list_id = ? AND user_movies.movie_id = ?
          """, (list_id, movie_id)).fetchone()
          if duplicate:
            return False
          if (stored_type, stored_year) != (type, year):
            return "conflict"
        else:
          conn.executemany("INSERT INTO movie_genres (movie_id, genre_id) VALUES (?, ?)",
                           [(movie_id, genre) for genre in genres])
        cursor = conn.execute("""
        INSERT INTO user_movies (user_id, movie_id, status)
        VALUES (?, ?, 'to watch')
        RETURNING id
        """, (user_id, movie_id))

        user_movie_id = cursor.fetchone()

        conn.execute("INSERT INTO list_movies (list_id, user_movie_id) VALUES (?, ?)",
                     (list_id, user_movie_id[0]))
        return True

    except sqlite3.IntegrityError:
      return None

  def get_movie_genres(self, user_movie_id):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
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
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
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
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      cursor = conn.execute("""
      SELECT personal_comment, rating
      FROM user_movies
      WHERE id = ?
      """,
      (user_movie_id,))

      personal_info = cursor.fetchone()

    return {"personal_comment": personal_info[0], "rating": personal_info[1]} if personal_info is not None else None

  def change_movie_status(self, movie_id, new_status):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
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
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      cursor = conn.execute("""
      SELECT status
      FROM user_movies
      WHERE id = ?
      """,
      (movie_id,))

      current_status = cursor.fetchone()

    return current_status[0] if current_status is not None else None

  def set_personal_info(self, movie_id, set_to, info):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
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
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      cursor = conn.execute(f"""
      SELECT {take_from}
      FROM user_movies
      WHERE id = ?
      """,
      (movie_id,))

      result = cursor.fetchone()

    return True if result[0] is None else False

  def delete_personal_info(self, movie_id, delete_from):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      cursor = conn.execute(f"""
      UPDATE user_movies
      SET {delete_from} = NULL
      WHERE id = ?
      RETURNING *
      """,
      (movie_id, ))
      
      result = cursor.fetchall()

    return True if result else False
