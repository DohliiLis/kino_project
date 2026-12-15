from bot.vk_client import send_message
from bot.states import users_data
from bot.keyboards import create_shared_movie_keyboard, keyboard_return

from handlers.main_menu import show_shared_lists

from database.movies import Movies

#вывод информации о фильме
def print_shared_movie_info(idx, peer_id):
    
  movies = Movies()
  info = movies.get_movie_info(idx)
  genres = movies.get_movie_genres(idx)

  type = "Фильм" if info['type'] == "film" else "Сериал"
  if info['status'] == "to watch":
    status = "в планах"
  elif info['status'] == "watching":
    status = "смотрю"
  elif info['status'] == "completed":
    status = "просмотрено"
  else:
    status = "любимый"

  watch_link = info['watch_link'] if info['watch_link'] is not None else "не добавлена"
  last_episode = info['last_episode'] if info['last_episode'] is not None else "не добавлен"
  last_timestamp = info['last_timestamp'] if info['last_timestamp'] is not None else "не добавлен"

  send_message(peer_id, f"Инфо просмотра: \n\n" \
  f"Название: \"{info['title']}\"\n"
  f"Тип: {type}\n"
  f"Год выпуска: {info['year']}\n"
  f"Жанры: {genres}\n"
  f"Статус просмотра: {status}\n\n"
  f"Ссылка на просмотр: {watch_link}\n"
  f"Последний просмотренный эпизод: {last_episode}\n"
  f"Последний таймкод: {last_timestamp}\n\n",
  keyboard = create_shared_movie_keyboard(idx))

def shared_list(payload, peer_id, from_id, user_id):
  command = payload.get("command")

  if command == "new_movie":

    send_message(peer_id, "Введи полное название фильма/сериала", keyboard = keyboard_return.get_keyboard())
    users_data[from_id]["state"] = "create_movie"
    return

  if command == "return":

    show_shared_lists(peer_id, user_id)
    users_data[from_id]["state"] = "my_shared_lists_menu"
    users_data[from_id]["current_list"] = None
    return

  if command == "view_movie_info":
    idx = payload.get("index")
    print_shared_movie_info(idx, peer_id)
    users_data[from_id]["current_movie"] = idx
    users_data[from_id]["state"] = "private_movie"
    return