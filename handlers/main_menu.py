from bot.states import users_data
from bot.vk_client import send_message
from bot.keyboards import create_keyboard_personal_movies, create_keyboard_lists

from database.lists import Lists
from database.movies import Movies

#вывод персонального списка
def show_personal_list(from_id, user_id, peer_id):
    lists = Lists()
    movies = Movies()

    personal_list_id = lists.get_list_id(users_data[from_id]["current_list"], user_id)
    movies_in_list_id = lists.get_movies_in_list_id(personal_list_id)
    movie_names = movies.get_movies_names_with_indexes(movies_in_list_id)

    send_message(peer_id, "Мой Список", keyboard = create_keyboard_personal_movies(movie_names))

#вывод списка совместных списков
def show_shared_lists(peer_id, user_id):
      
  lists = Lists()
  shared_lists_names = lists.get_shares_lists_names(user_id)

  send_message(peer_id, "Мои Совместные Списки", keyboard = create_keyboard_lists(shared_lists_names))

#основное меню
def main_menu(payload, user_id, peer_id, from_id):

  command = payload.get("command")

  if command == "personal_list":

    users_data[from_id]["current_list"] = "Личный Список"
    show_personal_list(from_id, user_id, peer_id)
    users_data[from_id]["state"] = "personal_list"

    return

  if command == "view_shared_lists":

    show_shared_lists(peer_id, user_id)
    users_data[from_id]["state"] = "my_shared_lists_menu"
    return

  if command == "help":

    send_message(peer_id, "Этот бот предназначен для планирования просмотра кино!\n\n"
    "Изначально вам доступен ваш единственный персональный список. Его вы можете просмотреть по кнопке [Личный список]!\n\n"
    "Так же вы можете создавать списки для планирования просмотра вместе с своим другом!\n"
    "Для этого перейдите в [Мои Совместные Списки] и нажмите [Создать Новый Список]\n"
    "Будьте внимательны! Ваши записи о фильмах не копируются из личного списка в совместный и обратно. Записи могут отличаться!\n\n"
    "Надеюсь, вам понравится пользоваться нашим KINO_BOT! ;)")
