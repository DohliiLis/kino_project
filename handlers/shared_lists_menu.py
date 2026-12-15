from bot.vk_client import send_message
from bot.states import users_data
from bot.keyboards import keyboard_main_menu, keyboard_return

#меню совместных списков
def my_shared_lists_menu(payload, peer_id, from_id):
  command = payload.get("command")

  if command == "new_shared_list":
    send_message(peer_id, "Введите название совместного списка:", keyboard = keyboard_return.get_keyboard())
    users_data[from_id]["state"] = "create_shared_list"
    return

  if command == "return":
    send_message(peer_id, "Возвращаюсь в главное меню!", keyboard = keyboard_main_menu.get_keyboard())
    users_data[from_id]["state"] = "main_menu"
    return

  if command == "view_list":
    send_message(peer_id, "Скоро научусь показывать ваши списки, но пока не могу:(")
    return