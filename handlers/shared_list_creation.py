from bot.vk_client import send_message
from bot.states import users_data
from bot.keyboards import keyboard_return

from database.lists import Lists

from handlers.main_menu import show_shared_lists

def create_shared_list(text, payload, peer_id, from_id, user_id):
  command = payload.get("command")
  lists = Lists()

  if command != "return":
    if not text or len(text) > 100 or lists.get_list_id(text, user_id) or not lists.create_list(user_id, text):
      send_message(peer_id, "Введите другое непустое название до 100 символов.", keyboard_return.get_keyboard())
      return
    send_message(peer_id, "Список успешно создан!")
  show_shared_lists(peer_id, user_id)
