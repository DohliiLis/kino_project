import sqlite3
from contextlib import closing
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "bot.db")

# реализовано:
# - создание аккаунта
# - получение айди аккаунта
# - получение имени аккаунта

#sql запросы по которым в терминале создавались таблицы

# CREATE TABLE accounts (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     vk_id INTEGER UNIQUE NOT NULL,
#     created_at TIMESTAMP DEFAULT (datetime('now', '+3 hours'))
# , username TEXT)

class Account:
  def __init__(self, vk_id):

    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      cursor = conn.execute("""
      SELECT id, username
      FROM accounts
      WHERE vk_id = ?
      """, 
      (vk_id,))
      self.acc_info = cursor.fetchone()

  def get_acc_id(self):
    return self.acc_info[0] if self.acc_info else None

  def get_acc_name(self):
    return self.acc_info[1] if self.acc_info else None

  @staticmethod
  def find_by_name(username):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      # SQLite NOCASE не учитывает регистр кириллицы.
      rows = conn.execute("SELECT id, username FROM accounts WHERE username IS NOT NULL")
      return [idx for idx, name in rows if name.strip().casefold() == username.strip().casefold()]

  def create_acc(self, vk_id, username):
    with closing(sqlite3.connect(DB_NAME)) as conn, conn:
      conn.execute("BEGIN IMMEDIATE")
      if self.find_by_name(username):
        return False
      cursor = conn.execute("""
      INSERT INTO accounts (vk_id, username)
      VALUES (?, ?)
      RETURNING id, username
      """, (vk_id, username))
      self.acc_info = cursor.fetchone()
      # Аккаунт и личный список сохраняются вместе.
      user_id = self.get_acc_id()
      list_id = conn.execute("""
      INSERT INTO lists (owner_id, name, type) VALUES (?, 'Личный Список', 'personal')
      """, (user_id,)).lastrowid
      conn.execute("INSERT INTO list_members VALUES (?, ?, 'creator')", (list_id, user_id))
    return True
