from bot.states import users_data
from bot.vk_client import send_message
from bot.keyboards import keyboard_new_status

from handlers.personal_list import print_personal_movie_info
from handlers.shared_list import print_shared_movie_info

from database.movies import Movies

def set_new_status(from_id, peer_id, payload):
  command = payload.get("command")

  if command == "change_status":
    new_status = payload.get("new_status")

    movie = Movies()
    current_status = movie.take_movie_status(users_data[from_id]["current_movie"])

    if current_status == new_status:

      send_message(peer_id, "Этот статус уже установлен, нет необходимости изменять. Выберите другой.", keyboard = keyboard_new_status.get_keyboard())
      return

    if movie.change_movie_status(users_data[from_id]["current_movie"], new_status):
      users_data[from_id]["state"] = "private_movie" if users_data[from_id]["current_list"] == "Личный Список" else "shared_list"

    if users_data[from_id]["state"] == "private_movie":

      print_personal_movie_info(users_data[from_id]["current_movie"], peer_id)
      return

    else:
      print_shared_movie_info(users_data[from_id]["current_movie"], peer_id)
      return

  if command == "return":
    users_data[from_id]["state"] = "private_movie" if users_data[from_id]["current_list"] == "Личный Список" else "shared_list"

    if users_data[from_id]["state"] == "private_movie":

      print_personal_movie_info(users_data[from_id]["current_movie"], peer_id)
      return

    else:
      print_shared_movie_info(users_data[from_id]["current_movie"], peer_id)
      return