from bot.states import users_data
from bot.vk_client import send_message
from bot.keyboards import create_keyboard_personal_movies, create_keyboard_lists, create_keyboard_shared_movies

from database.lists import Lists
from database.movies import Movies

# Возврат из карточки в тот список, из которого открыли просмотр.
def show_current_list(from_id, user_id, peer_id, page=0):
  data = users_data[from_id]
  lists = Lists()
  list_id = data["current_list"]
  role = lists.get_user_role(list_id, user_id)
  if not role:
    show_shared_lists(peer_id, user_id)
    return
  ids = lists.get_movies_in_list_id(list_id)
  names = Movies().get_movies_names_with_indexes(ids)
  data["current_movie"] = None
  if lists.is_list_personal(list_id):
    data["state"] = "personal_list"
    send_message(peer_id, "Мой Список", keyboard=create_keyboard_personal_movies(names, page))
  else:
    data["state"] = "shared_list"
    name = next((name for name, idx in lists.get_shares_lists_names(user_id) if idx == list_id), None)
    if not name:
      show_shared_lists(peer_id, user_id)
      return
    send_message(peer_id, name, keyboard=create_keyboard_shared_movies(names, role, page))

def show_shared_lists(peer_id, user_id, page=0):
  lists = Lists()
  names = lists.get_shares_lists_names(user_id)
  invitations = lists.get_invitations(user_id)
  users_data[peer_id].update(state="my_shared_lists_menu", current_list=None, current_movie=None)
  send_message(peer_id, "Мои Совместные Списки", keyboard=create_keyboard_lists(names, invitations, page))

#основное меню
def main_menu(payload, user_id, peer_id, from_id):

  command = payload.get("command")

  if command == "personal_list":

    users_data[from_id]["current_list"] = Lists().get_list_id("Личный Список", user_id)
    show_current_list(from_id, user_id, peer_id)

    return

  if command == "view_shared_lists":

    show_shared_lists(peer_id, user_id)
    return

  if command == "help":

    send_message(peer_id, "Этот бот предназначен для планирования просмотра кино!\n\n"
    "Изначально вам доступен ваш единственный персональный список. Его вы можете просмотреть по кнопке [Личный список]!\n\n"
    "Так же вы можете создавать списки для планирования просмотра вместе с своим другом!\n"
    "В разделе [Мои Совместные Списки] создайте список и нажмите [Пригласить по нику]. "
    "Друг должен открыть этот раздел и принять приглашение. Оба могут менять и удалять просмотры.\n"
    "[Рандомайзер] открывает случайный просмотр из текущего списка.\n"
    "Для отмены незавершённого действия напишите /menu.\n"
    "Будьте внимательны! Ваши записи о фильмах не копируются из личного списка в совместный и обратно. Записи могут отличаться!\n\n"
    "Надеюсь, вам понравится пользоваться нашим KINO_BOT! ;)")
