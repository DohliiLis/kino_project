from bot.states import users_data
from bot.vk_client import send_message
from bot.keyboards import keyboard_new_status

from handlers.work_with_personal_datas import return_back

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
      return_back(users_data[from_id]["current_movie"], peer_id, from_id)
    return

  if command == "return":
    return_back(users_data[from_id]["current_movie"], peer_id, from_id)
