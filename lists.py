import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "bot.db")

#реализовано:
# - создание списка
# - получение айди списка по имени
# - получение списка айди записанных фильмов
# - вывод имен совместных списков

# необходимо реализовать:
# - удаление списка
# - проверка статуса списка

class Lists:

  def get_shares_lists_names(self, user_id):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      SELECT name
      FROM lists
      WHERE owner_id = ? AND type = "shared"
      """,
      (user_id,))
      lists_names = cursor.fetchall()

    return [row[0] for row in lists_names] if lists_names else None

  def get_list_id(self, name):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      SELECT id
      FROM lists
      WHERE name = ?
      """,
      (name,))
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

  def create_list(self, user_id, name, type):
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

  # def delete_list(self, list_id):
  #   with sqlite3.connect(DB_NAME) as conn:
  #     cursor = conn.execute("""
  #     DELETE FROM list_members
  #     WHERE list_id = ?
  #     RETURNING *
  #     """,
  #     (list_id,))
  #     result_members = cursor.fetchall()

  #     if not result_members:
  #       return False

  #     movies_id = self.get_movies_in_list_id(list_id)
  #     if movies_id is not None:
  #       with sqlite