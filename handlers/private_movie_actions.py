from bot.vk_client import send_message
from bot.states import users_data
from bot.keyboards import keyboard_new_status, keyboard_return, keyboard_acception

from handlers.personal_list import print_personal_movie_info
from handlers.shared_list import print_shared_movie_info

from database.movies import Movies

from handlers.main_menu import show_personal_list
  
#взаимодействия с приватными фильмами
def action_with_private_movie(peer_id, from_id, user_id, payload):
  command = payload.get("command")
  movie = Movies()
  movie_id = users_data[from_id]["current_movie"]

  if command == "set_new_status":
    send_message(peer_id, "Выберите новый статус просмотра", keyboard = keyboard_new_status.get_keyboard())
    users_data[from_id]["state"] = "change_movie_status"
    return

  if command == "set_link":
    send_message(peer_id, "Введите ссылку, которую вы хотите закрепить", keyboard = keyboard_return.get_keyboard())
    users_data[from_id]["state"] = "work_with_link"
    return

  if command == "delete_link":
    movie.delete_personal_info(movie_id, "watch_link")
    if users_data[from_id]["current_list"] == "Личный Список":
        print_personal_movie_info(movie_id, peer_id)
               
    else:
      print_shared_movie_info(movie_id, peer_id)
    return

  if command == "set_episode":
    send_message(peer_id, "Введите номер сезона, на котором остановились", keyboard = keyboard_return.get_keyboard())
    users_data[from_id]["state"] = "work_with_episode"
    return

  if command == "delete_episode":
    movie.delete_personal_info(users_data[from_id]["current_movie"], "last_episode")
    if users_data[from_id]["current_list"] == "Личный Список":
      print_personal_movie_info(movie_id, peer_id)
               
    else:
      print_shared_movie_info(movie_id, peer_id)

  if command == "set_timestamp":
    send_message(peer_id, "Введите час, на котором вы остановились", keyboard = keyboard_return.get_keyboard())
    users_data[from_id]["state"] = "work_with_timestamp"
    return

  if command == "delete_timestamp":
    movie.delete_personal_info(users_data[from_id]["current_movie"], "last_timestamp")
    if users_data[from_id]["current_list"] == "Личный Список":
        print_personal_movie_info(movie_id, peer_id)
               
    else:
      print_shared_movie_info(movie_id, peer_id)
    return
  
  if command == "set_comment":
    send_message(peer_id, "Введите комментарий, который хотите оставить!", keyboard = keyboard_return.get_keyboard())
    users_data[from_id]["state"] = "work_with_comment"
    return

  if command == "delete_comment":
    movie.delete_personal_info(users_data[from_id]["current_movie"], "personal_comment")
    print_personal_movie_info(users_data[from_id]["current_movie"], peer_id)
    return
  
  if command == "set_rating":
    send_message(peer_id, "Введите вашу оценку по шкале от 1 до 10", keyboard = keyboard_return.get_keyboard())
    users_data[from_id]["state"] = "work_with_rating"
    return

  if command == "delete_rating":
    movie.delete_personal_info(users_data[from_id]["current_movie"], "rating")
    print_personal_movie_info(users_data[from_id]["current_movie"], peer_id)
    return

  if command == "delete":
    send_message(peer_id, "Вы уверены?", keyboard = keyboard_acception.get_keyboard())
    users_data[from_id]["state"] = "delete_movie"
    return

  if command == "return":

    show_personal_list(from_id, user_id, peer_id)
    users_data[from_id]["current_movie"] = None
    users_data[from_id]["state"] = "personal_list"
    return
  