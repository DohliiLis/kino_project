from bot.vk_client import send_message
from bot.states import users_data
from bot.keyboards import keyboard_choise_type, keyboard_return, keyboard_choise_genre, keyboard_main_menu

from database.lists import Lists
from database.movies import Movies

# создание фильма
def create_movie(text, payload, from_id, peer_id, user_id):
  command = payload.get("command")
  movie_data = users_data[from_id]["creation"]

  if movie_data["title_name"] is None:
    movie_data["title_name"] = text
    send_message(peer_id, "Пожалуйста, выберите тип просмотра из предложенных: ", keyboard = keyboard_choise_type.get_keyboard())
    return

  if command == "set_type" and movie_data["title_type"] is None:
    type = payload.get("type")
    movie_data["title_type"] = type
    send_message(peer_id, "Введите год выпуска фильма/сериала", keyboard = keyboard_return.get_keyboard())
    return

  if movie_data["title_year"] is None:
    try:
      movie_data["title_year"] = int(text)
      send_message(peer_id, "Выберите жанры вашего просмотра:", keyboard = keyboard_choise_genre.get_keyboard())
      return

    except ValueError:
      send_message(peer_id, "Вероятно, вы ввели не число...")
      return

  if command == "set_genre":
    genre_idx = payload.get("genre_idx")
    movie_data["genre_list"].append(genre_idx)
    send_message(peer_id, "Следующий жанр...", keyboard = keyboard_choise_genre.get_keyboard())
    return

  if command == "complete":
    if len(movie_data["genre_list"]) == 0:
      send_message(peer_id, "Необходимо выбрать хотя бы один жанр...", keyboard = keyboard_choise_genre.get_keyboard())
      return

    movies = Movies()
    lists = Lists()

    list_id = lists.get_list_id(users_data[from_id]["current_list"], user_id)
    result = movies.create_movie(movie_data["title_name"], movie_data["title_type"], movie_data["title_year"], user_id)
    movie_id = result[0]
    user_movie_id = result[1]

    if lists.get_movies_in_list_id(list_id) is not None:
      for i in lists.get_movies_in_list_id(list_id):
        if movies.get_normalise_title(i) == movies.get_normalise_title(user_movie_id):
          movies.delete_movie_by_index(user_movie_id)
          send_message(peer_id, "Такой просмотр уже есть в этом списке! Возвращаюсь на главное меню!", keyboard = keyboard_main_menu.get_keyboard())
          users_data[from_id]["current_list"] = None
          users_data[from_id]["creation"] = {
          "title_name": None,
          "title_type": None,
          "title_year": None,
          "genre_list": []
          }
          users_data[from_id]["state"] = "main_menu"
          return

    if movies.add_genres_to_movie(movie_id, movie_data["genre_list"]):

      lists.add_movie_to_list(user_movie_id, list_id)
      send_message(peer_id, "Успешно создан новый просмотр! Возвращаем на главную...", keyboard = keyboard_main_menu.get_keyboard())

      users_data[from_id]["current_list"] = None
      users_data[from_id]["creation"] = {
      "title_name": None,
      "title_type": None,
      "title_year": None,
      "genre_list": []
      }
      users_data[from_id]["state"] = "main_menu"

      return
    
  if command == "return":
    send_message(peer_id, "Возвращаем на главную...", keyboard = keyboard_main_menu.get_keyboard())
    users_data[from_id]["creation"] = {
        "title_name": None,
        "title_type": None,
        "title_year": None,
        "genre_list": []
    }
    users_data[from_id]["state"] = "main_menu"
    return
