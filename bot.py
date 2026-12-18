import logging
import sqlite3
import time
from vk_api.exceptions import VkApiError
import requests
from vk_api.bot_longpoll import VkBotEventType
import json
from datetime import datetime   

from bot.keyboards import keyboard_main_menu
from bot.vk_client import connect, send_message
from bot.states import users_data, get_user_data

from handlers.registration import registration, reg_list
from handlers.main_menu import main_menu
from handlers.personal_list import personal_list
from handlers.movie_creation import create_movie
from handlers.private_movie_actions import action_with_private_movie
from handlers.change_movie_status import set_new_status
from handlers.work_with_personal_datas import change_link, change_last_episode, change_last_timestamp, change_comment, change_rating, temp
from handlers.delete_movie import delete_movie
from handlers.shared_list import shared_list

from handlers.shared_lists_menu import my_shared_lists_menu
from handlers.shared_list_creation import create_shared_list

from database.account import Account
from database.lists import Lists

def get_current_time():
  try:
    response = requests.get(
        "https://worldtime.timezone.io/api/timezone/Europe/Moscow",
        timeout=5
    )
    response.raise_for_status()

    time_data = response.json()
    current_time = time_data["datetime"]

    return datetime.fromisoformat(current_time).strftime("%H:%M:%S")

  except (requests.RequestException, ValueError, KeyError):
    return "не удалось получить время"


def reset_dialog(from_id):
  temp.pop(from_id, None)
  reg_list.pop(from_id, None)
  users_data.pop(from_id, None)
  return get_user_data(from_id)


def handle_message(message):
  peer_id = message["peer_id"]
  from_id = message["from_id"]
  text = message.get("text", "").strip()
  data = get_user_data(from_id)

  raw = message.get("payload")
  payload = json.loads(raw) if raw else {}
  payload = payload or {}

  menu = payload.get("command") in ("personal_list", "view_shared_lists", "help")

  if menu or (not payload and text == "/menu"):
    data = reset_dialog(from_id)
    payload = {"command": payload["command"]} if menu else {}

  elif payload:
    button = next(
        (item for item in data.get("buttons", []) if item == payload),
        None
    )
    if button is None:
      send_message(peer_id, "Кнопка устарела. Используйте последнюю клавиатуру или напишите /menu.")
      return
    payload = button

  user = Account(from_id)
  user_id = user.get_acc_id()

  if user_id is None:
    registration(text, peer_id, from_id, payload, user)
    return

  username = user.get_acc_name()
  dialog_state = data["state"]
  list_id = data["current_list"]

  if list_id is not None:
    lists = Lists()
    movie_id = data["current_movie"]

    if not lists.get_user_role(list_id, user_id) or (
        movie_id is not None and movie_id not in (lists.get_movies_in_list_id(list_id) or [])
    ):
      reset_dialog(from_id)
      send_message(peer_id, "Список или просмотр уже недоступен.", keyboard_main_menu.get_keyboard())
      return

  if not payload and dialog_state in ("private_movie", "change_movie_status", "delete_movie"):
    send_message(peer_id, "Выберите действие на последней клавиатуре или напишите /menu.")
    return

  if dialog_state == "main_menu":
    if not payload:
      current_time = get_current_time()
      send_message(peer_id, f"Добро пожаловать, {username}!\nСейчас {current_time}. Самое время для сериала под чаёк :)", keyboard=keyboard_main_menu.get_keyboard())
    main_menu(payload, user_id, peer_id, from_id)

  elif dialog_state in ("my_shared_lists_menu", "answer_invitation"):
    my_shared_lists_menu(payload, peer_id, from_id, user_id)

  elif dialog_state == "personal_list" or (
      dialog_state == "shared_list" and payload.get("command") in ("new_movie", "view_movie_info", "random")
  ):
    personal_list(payload, peer_id, from_id, user_id)

  elif dialog_state == "create_movie":
    create_movie(text, payload, from_id, peer_id, user_id)

  elif dialog_state == "private_movie":
    action_with_private_movie(peer_id, from_id, user_id, payload)

  elif dialog_state == "change_movie_status":
    set_new_status(from_id, peer_id, payload)

  elif dialog_state == "work_with_link":
    change_link(payload, text, peer_id, from_id)

  elif dialog_state == "work_with_episode":
    change_last_episode(payload, text, peer_id, from_id)

  elif dialog_state == "work_with_timestamp":
    change_last_timestamp(peer_id, payload, text, from_id)

  elif dialog_state == "work_with_comment":
    change_comment(payload, text, from_id, peer_id)

  elif dialog_state == "work_with_rating":
    change_rating(payload, text, from_id, peer_id)

  elif dialog_state == "delete_movie":
    delete_movie(payload, peer_id, from_id, user_id)

  elif dialog_state == "create_shared_list":
    create_shared_list(text, payload, peer_id, from_id, user_id)

  elif dialog_state in ("shared_list", "invite", "delete_list", "leave_list"):
    shared_list(text, payload, peer_id, from_id, user_id)


def run():
  Lists().init_invitations()
  longpoll = connect()

  while True:
    try:
      events = longpoll.check()

      for event in events:
        if event.type != VkBotEventType.MESSAGE_NEW:
          continue

        message = event.obj.get("message", event.obj)
        handle_message(message)

    except (requests.RequestException, VkApiError, sqlite3.Error) as error:
      logging.error("Ошибка бота: %s", type(error).__name__)
      time.sleep(3)


if __name__ == "__main__":
  run()