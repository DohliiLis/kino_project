import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "bot.db")

class Lists:

  def get_lists_names(self, user_id):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      SELECT name
      FROM lists
      WHERE owner_id = ?
      """,
      (user_id,))
      lists_names = cursor.fetchall()

    return lists_names

  def get_list_id(self, name):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      SELECT id
      FROM lists
      WHERE name = ?
      """,
      (name,))
      list_id = cursor.fetchone()
    return list_id[0] if list_id else None

  def create_list(self, user_id, name):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      INSERT INTO lists (owner_id, name)
      VALUES (?, ?)
      RETURNING id
      """,
      (user_id, name))
      list_id = cursor.fetchone()

      if list_id is None:
        return False
      
      cursor = conn.execute("""
      INSERT INTO list_members (list_id, user_id, role)
      VALUES (?, ?, "creator")
      RETURNING *
      """,
      (list_id[0], user_id))
      result = cursor.fetchone()
    return True if result is not None else False