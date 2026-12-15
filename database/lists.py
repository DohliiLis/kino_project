import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "bot.db")

#реализовано:
# - получение айди списка по имени
# - получение списка айди записанных фильмов
# - вывод имен совместных списков
# - проверка типа списка
# - добавление в список фильма
# - создание списка
# - удаление списка
# - удаление фильма из списка

#нужно реализовать:
# - добавление в совместный список участника
# - покидание списка участником
# - проверка прав пользователя

#запросы, по которым были созданы таблицы(делала в терминале)

# CREATE TABLE lists (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     owner_id INTEGER NOT NULL,
#     name TEXT NOT NULL
# , type TEXT
# CHECK (type IN ("personal", "shared")))

# CREATE TABLE list_movies (
#     list_id INTEGER NOT NULL,
#     user_movie_id INTEGER NOT NULL UNIQUE
# )

# CREATE TABLE list_members (
#     list_id INTEGER NOT NULL,
#     user_id INTEGER NOT NULL,
#     role TEXT NOT NULL CHECK (role IN ('creator', 'member'))
# )

class Lists:

  def get_shares_lists_names(self, user_id):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      SELECT lists.name, lists.id
      FROM lists
      INNER JOIN list_members
      ON list_members.list_id = lists.id
      WHERE list_members.user_id = ? AND lists.name != "Личный Список"
      """,
      (user_id,))
      lists_names = cursor.fetchall()

    return {row[0]: row[1] for row in lists_names} if lists_names else None

  def get_list_id(self, name, user_id):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      SELECT lists.id
      FROM lists
      JOIN list_members
      ON list_members.list_id = lists.id
      WHERE lists.name = ? AND list_members.user_id = ?
      """,
      (name, user_id))
      list_id = cursor.fetchone()
    return list_id[0] if list_id is not None else None

  def get_movies_in_list_id(self, list_id):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      SELECT user_movie_id
      FROM list_movies
      WHERE list_id = ?
      """,
      (list_id,))
    movies_id = cursor.fetchall()

    return [row[0] for row in movies_id] if movies_id else None

  def is_list_personal(self, list_id):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      SELECT type
      FROM lists
      WHERE id = ?
      """,
      (list_id,))
      result = cursor.fetchone()

    return True if result is not None and result[0] == "personal" else False

  def add_movie_to_list(self, movie_id, list_id):
    try:
      with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.execute("""
        INSERT INTO list_movies (list_id, user_movie_id)
        VALUES (?, ?)
        """,
        (list_id, movie_id))
        result = cursor.fetchone()

      return True if result is not None else False

    except sqlite3.IntegrityError:
      return False

  def delete_movie_from_list(self, movie_id, list_id):
    try:
      with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.execute("""
        DELETE FROM list_movies
        WHERE list_id = ? AND user_movie_id = ?
        """,
        (list_id, movie_id))
        result = cursor.fetchone()

      return True if result is not None else False

    except sqlite3.IntegrityError:
      return False
  
  def create_list(self, user_id, name, type = "shared"):
    if type == "shared" and name == "Личный Список":
      return False
    
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      INSERT INTO lists (owner_id, name, type)
      VALUES (?, ?, ?)
      RETURNING id
      """,
      (user_id, name, type))
      list_id = cursor.fetchall()

      if not list_id:
        return False
      
      cursor = conn.execute("""
      INSERT INTO list_members (list_id, user_id, role)
      VALUES (?, ?, "creator")
      RETURNING *
      """,
      (list_id[0][0], user_id))
      result = cursor.fetchall()
    return True if result else False

  def delete_list(self, list_id):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      DELETE FROM list_members
      WHERE list_id = ?
      RETURNING *
      """,
      (list_id,))
      result_members = cursor.fetchall()

      if not result_members:
        return False

      movies_id = self.get_movies_in_list_id(list_id)
      if movies_id is not None:
        cursor = conn.execute("""
        DELETE FROM list_movies
        WHERE list_id = ?
        RETURNING *
        """,
        (list_id,))
        result_movies = cursor.fetchall()

      if not result_movies:
        return False

      cursor = conn.execute("""
      DELETE FROM lists
      WHERE id = ?
      RETURNING *
      """,
      (list_id,))
      result_delete = cursor.fetchall()

      return True if result_delete else False

  def get_user_role(self, list_id, user_id):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      SELECT role
      FROM list_members
      WHERE list_id = ? AND user_id = ?
      """,
      (list_id, user_id))

      role = cursor.fetchone()

    return role[0] if role is not None else None
      