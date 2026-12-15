from bot.vk_client import send_message
from bot.states import users_data
from bot.keyboards import keyboard_main_menu, keyboard_return, create_keyboard_shared_movies

from database.lists import Lists
from database.movies import Movies

#меню совместных списков
def my_shared_lists_menu(payload, peer_id, from_id, user_id):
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
    lists = Lists()
    movies = Movies()

    current_list = payload.get("list_idx")
    user_role = lists.get_user_role(current_list, user_id)
    list_name = payload.get("name")
    movies_in_list_id = lists.get_movies_in_list_id(current_list)
    movie_names = movies.get_movies_names_with_indexes(movies_in_list_id)

    send_message(peer_id, str(list_name), keyboard = create_keyboard_shared_movies(movie_names, user_role))

    users_data[from_id]["current_list"] = list_name
    users_data[from_id]["state"] = "shared_list"
    return