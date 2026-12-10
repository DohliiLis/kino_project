import sqlite3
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

    with sqlite3.connect(DB_NAME) as conn:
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

  def create_acc(self, vk_id, username):
    with sqlite3.connect(DB_NAME) as conn:
      cursor = conn.execute("""
      INSERT INTO accounts (vk_id, username)
      VALUES (?, ?)
      RETURNING id, username
      """,
      (vk_id, username))
      self.acc_info = cursor.fetchone()

    return True if self.acc_info is not None else False