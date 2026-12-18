import sqlite3
from contextlib import closing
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

  def init_invitations(self):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      conn.execute("""
      CREATE TABLE IF NOT EXISTS invitations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        list_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        UNIQUE (list_id, user_id)
      )
      """)

  def get_shares_lists_names(self, user_id):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      return conn.execute("""
      SELECT DISTINCT lists.name, lists.id
      FROM lists JOIN list_members ON list_members.list_id = lists.id
      WHERE list_members.user_id = ? AND lists.type = 'shared'
      ORDER BY lists.id
      """, (user_id,)).fetchall()

  def get_invitations(self, user_id):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      return conn.execute("""
      SELECT invitations.id, lists.name, accounts.username
      FROM invitations JOIN lists ON lists.id = invitations.list_id
      JOIN accounts ON accounts.id = lists.owner_id
      WHERE invitations.user_id = ? AND lists.type = 'shared'
      ORDER BY invitations.id
      """, (user_id,)).fetchall()

  def invite(self, list_id, owner_id, user_id):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      cursor = conn.execute("""
      INSERT OR IGNORE INTO invitations (list_id, user_id)
      SELECT id, ? FROM lists
      WHERE id = ? AND owner_id = ? AND type = 'shared'
      AND NOT EXISTS (SELECT 1 FROM list_members WHERE list_id = lists.id AND user_id = ?)
      """, (user_id, list_id, owner_id, user_id))
      return cursor.rowcount == 1

  def answer_invitation(self, invitation_id, user_id, accept):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      row = conn.execute("""
      DELETE FROM invitations WHERE id = ? AND user_id = ?
      RETURNING list_id
      """, (invitation_id, user_id)).fetchone()
      if not row:
        return False
      if accept:
        cursor = conn.execute("""
        INSERT INTO list_members (list_id, user_id, role)
        SELECT id, ?, 'member' FROM lists WHERE id = ? AND type = 'shared'
        AND NOT EXISTS (SELECT 1 FROM list_members WHERE list_id = lists.id AND user_id = ?)
        """, (user_id, row[0], user_id))
        return cursor.rowcount == 1
      return True

  def leave_list(self, list_id, user_id):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      cursor = conn.execute("""
      DELETE FROM list_members WHERE list_id = ? AND user_id = ? AND role = 'member'
      """, (list_id, user_id))
      return cursor.rowcount > 0

  def get_list_id(self, name, user_id):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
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
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      cursor = conn.execute("""
      SELECT user_movie_id
      FROM list_movies JOIN user_movies ON user_movies.id = list_movies.user_movie_id
      JOIN movies ON movies.id = user_movies.movie_id
      WHERE list_id = ? ORDER BY user_movie_id
      """,
      (list_id,))
      movies_id = cursor.fetchall()

    return [row[0] for row in movies_id] if movies_id else None

  def is_list_personal(self, list_id):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      cursor = conn.execute("""
      SELECT type
      FROM lists
      WHERE id = ?
      """,
      (list_id,))
      result = cursor.fetchone()

    return True if result is not None and result[0] == "personal" else False

  def delete_movie_from_list(self, movie_id, list_id):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      cursor = conn.execute("""
      DELETE FROM list_movies WHERE list_id = ? AND user_movie_id = ?
      """, (list_id, movie_id))
      if not cursor.rowcount:
        return False
      conn.execute("DELETE FROM user_movies WHERE id = ?", (movie_id,))
      return True

  def create_list(self, user_id, name, type = "shared"):
    if not name or name.casefold() == "личный список" and type == "shared":
      return False
    
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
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
      VALUES (?, ?, 'creator')
      RETURNING *
      """,
      (list_id[0][0], user_id))
      result = cursor.fetchall()
    return True if result else False

  def delete_list(self, list_id, user_id):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      cursor = conn.execute("""
      DELETE FROM lists WHERE id = ? AND owner_id = ? AND type = 'shared'
      """, (list_id, user_id))
      if not cursor.rowcount:
        return False
      conn.execute("DELETE FROM invitations WHERE list_id = ?", (list_id,))
      conn.execute("DELETE FROM list_members WHERE list_id = ?", (list_id,))
      conn.execute("""
      DELETE FROM user_movies WHERE id IN
      (SELECT user_movie_id FROM list_movies WHERE list_id = ?)
      """, (list_id,))
      conn.execute("DELETE FROM list_movies WHERE list_id = ?", (list_id,))
      return True

  def get_user_role(self, list_id, user_id):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      cursor = conn.execute("""
      SELECT role
      FROM list_members JOIN lists ON lists.id = list_members.list_id
      WHERE list_id = ? AND user_id = ?
      """,
      (list_id, user_id))

      role = cursor.fetchone()

    return role[0] if role is not None else None
