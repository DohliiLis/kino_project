from bot.vk_client import send_message
from bot.states import users_data
from bot.keyboards import create_keyboard_lists

from database.lists import Lists

from handlers.main_menu import show_shared_lists

def create_shared_list(text, payload, peer_id, from_id, user_id):
  command = payload.get("command")
  lists = Lists()

  if command == "return":

    show_shared_lists(peer_id, user_id)
    users_data[from_id]["state"] = "shared_lists_menu"
    return

  if lists.create_list(user_id, text):
    send_message(peer_id, "Список успешно создан!")
      
    show_shared_lists(peer_id, user_id)
    users_data[from_id]["state"] = "shared_lists_menu"
    return
