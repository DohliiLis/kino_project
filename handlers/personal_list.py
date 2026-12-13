from bot.vk_client import send_message
from bot.states import users_data
from bot.keyboards import keyboard_main_menu, keyboard_return, create_keyboard_action_with_movie

from database.movies import Movies

#вывод информации о фильме
def print_personal_movie_info(idx, peer_id):
    
  movies = Movies()
  info = movies.get_movie_info(idx)
  genres = movies.get_movie_genres(idx)
  personal_info = movies.get_personal_movie_info(idx)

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
  comment = personal_info['personal_comment'] if personal_info['personal_comment'] is not None else "не добавлен"
  rating = "⭐" * int(personal_info['rating']) if personal_info['rating'] is not None else "отсутствует"

  send_message(peer_id, f"Инфо просмотра: \n\n" \
  f"Название: \"{info['title']}\"\n"
  f"Тип: {type}\n"
  f"Год выпуска: {info['year']}\n"
  f"Жанры: {genres}\n"
  f"Статус просмотра: {status}\n\n"
  f"Ссылка на просмотр: {watch_link}\n"
  f"Последний просмотренный эпизод: {last_episode}\n"
  f"Последний таймкод: {last_timestamp}\n\n"
  f"Мой комментарий: {comment}\n"
  f"Моя оценка: {rating}\n", 
  keyboard = create_keyboard_action_with_movie(idx))

# персональный список
def personal_list(payload, peer_id, from_id):
  command = payload.get("command")

  if command == "new_movie":
    send_message(peer_id, "Введи полное название фильма/сериала", keyboard = keyboard_return.get_keyboard())
    users_data[from_id]["state"] = "create_movie"
    return

  if command == "return":
    send_message(peer_id, "Возвращаюсь в главное меню!", keyboard = keyboard_main_menu.get_keyboard())
    users_data[from_id]["current_list"] = None
    users_data[from_id]["state"] = "main_menu"
    return

  if command == "view_movie_info":
    idx = payload.get("index")
    print_personal_movie_info(idx, peer_id)
    users_data[from_id]["current_movie"] = idx
    users_data[from_id]["state"] = "private_movie"
    return