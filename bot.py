import json
import requests
from vk_api.bot_longpoll import VkBotEventType

from bot.keyboards import keyboard_main_menu
from bot.vk_client import longpoll, send_message
from bot.states import users_data, get_user_data

from handlers.registration import registration
from handlers.main_menu import main_menu
from handlers.personal_list import personal_list
from handlers.movie_creation import create_movie
from handlers.private_movie_actions import action_with_private_movie
from handlers.change_movie_status import set_new_status
from handlers.work_with_personal_datas import change_link, change_last_episode, change_last_timestamp, change_comment, change_rating
from handlers.delete_movie import delete_movie
from handlers.shared_list import shared_list

from handlers.shared_lists_menu import my_shared_lists_menu
from handlers.shared_list_creation import create_shared_list

from database.account import Account

def handle_message(message):

  text = message["text"]
  peer_id = message["peer_id"]
  from_id = message["from_id"]
  payload = json.loads(message.get("payload")) if message.get("payload") else {}

  if from_id < 0: #это типа проверка на то что пишет человек. у сообществ отрицательнвй айди обычно
    return

  user = Account(from_id)
  user_id = user.get_acc_id()
  username = user.get_acc_name()

  if from_id not in users_data:
    get_user_data(from_id)

  if user_id is None:
    registration(text, peer_id, from_id, payload, user)
    user_id = user.get_acc_id()
    if user_id is None:
      return

  dialog_state = users_data[from_id]["state"]

  if dialog_state == "main_menu":
    if not payload:
      send_message(peer_id, f"Добро пожаловать, {username}!", keyboard = keyboard_main_menu.get_keyboard())
    main_menu(payload, user_id, peer_id, from_id)

  elif dialog_state == "my_shared_lists_menu":
    my_shared_lists_menu(payload, peer_id, from_id, user_id)

  elif dialog_state == "personal_list":
    personal_list(payload, peer_id, from_id)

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

  elif dialog_state == "shared_list":
    shared_list(payload, peer_id, from_id, user_id)

if __name__ == "__main__":

  for event in longpoll.listen():

    if event.type == VkBotEventType.MESSAGE_NEW:

      handle_message(event.obj.message)