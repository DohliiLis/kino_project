from bot.vk_client import send_message
from bot.states import users_data
from bot.keyboards import keyboard_new_status

from handlers.main_menu import show_personal_list
  
#взаимодействия с приватными фильмами
def action_with_private_movie(peer_id, from_id, user_id, payload):
  command = payload.get("command")

  if command == "set_new_status":
    send_message(peer_id, "Выберите новый статус просмотра", keyboard = keyboard_new_status.get_keyboard())
    users_data[from_id]["state"] = "change_movie_status"
    return

  if command == "set_link":
    send_message(peer_id, "Пока не умею добавлять ссылки, но обязательно научусь..:(")
    return

  if command == "set_episode":
    send_message(peer_id, "Пока не умею добавлять эпизод, но обязательно научусь..:(")
    return

  if command == "set_timestamp":
    send_message(peer_id, "Пока не умею добавлять таймкод, но обязательно научусь..:(")
    return

  if command == "set_comment":
    send_message(peer_id, "Пока не умею добавлять комментарий, но обязательно научусь..:(")
    return

  if command == "set_rating":
    send_message(peer_id, "Пока не умею добавлять рейтинг, но обязательно научусь..:(")
    return

  if command == "delete":
    send_message(peer_id, "Пока не умею удалять просмотр, но обязательно научусь..:(")
    return

  if command == "return":

    show_personal_list(from_id, user_id, peer_id)
    users_data[from_id]["current_movie"] = None
    users_data[from_id]["state"] = "personal_list" if users_data[from_id]["current_list"] == "Личный Список" else "main_menu"
    return