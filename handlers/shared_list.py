from bot.vk_client import send_message
from bot.states import users_data
from bot.keyboards import create_shared_movie_keyboard, keyboard_return, keyboard_acception

from handlers.main_menu import show_shared_lists, show_current_list
from database.account import Account
from database.lists import Lists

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

def shared_list(text, payload, peer_id, from_id, user_id):
  command = payload.get("command")
  data = users_data[from_id]
  lists = Lists()
  list_id = data["current_list"]
  role = lists.get_user_role(list_id, user_id)

  if data["state"] == "invite" and role == "creator":
    if command != "return":
      matches = Account.find_by_name(text)
      if len(matches) != 1:
        send_message(peer_id, "Нужен точный ник одного зарегистрированного пользователя. Попробуйте ещё.",
                     keyboard_return.get_keyboard())
        return
      if lists.invite(list_id, user_id, matches[0]):
        send_message(peer_id, "Приглашение доступно другу в разделе «Мои Совместные Списки».")
      else:
        send_message(peer_id, "Этот пользователь уже в списке или приглашён.")
    show_current_list(from_id, user_id, peer_id)
    return

  if data["state"] in ("delete_list", "leave_list"):
    if payload.get("answer") == "NO":
      show_current_list(from_id, user_id, peer_id)
    elif payload.get("answer") == "YES":
      if data["state"] == "delete_list" and role == "creator":
        lists.delete_list(list_id, user_id)
      elif data["state"] == "leave_list" and role == "member":
        lists.leave_list(list_id, user_id)
      show_shared_lists(peer_id, user_id)
    else:
      send_message(peer_id, "Подтвердите действие.", keyboard_acception.get_keyboard())
    return

  if command == "invite" and role == "creator":
    data["state"] = "invite"
    send_message(peer_id, "Введите ник друга в боте.", keyboard_return.get_keyboard())
  elif command == "delete_list" and role == "creator":
    data["state"] = command
    send_message(peer_id, "Удалить список и все его просмотры для всех участников?", keyboard_acception.get_keyboard())
  elif command == "leave_list" and role == "member":
    data["state"] = command
    send_message(peer_id, "Покинуть список? Просмотры останутся у участников.", keyboard_acception.get_keyboard())
  elif command == "return":
    show_shared_lists(peer_id, user_id)
  else:
    show_current_list(from_id, user_id, peer_id, payload.get("page", 0))
