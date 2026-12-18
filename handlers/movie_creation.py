from bot.vk_client import send_message
from bot.states import users_data
from bot.keyboards import keyboard_choise_type, keyboard_return, keyboard_choise_genre, keyboard_main_menu

from datetime import datetime
from database.movies import Movies

# создание фильма
def create_movie(text, payload, from_id, peer_id, user_id):
  command = payload.get("command")
  movie_data = users_data[from_id]["creation"]

  if command == "return":
    message = "Возвращаем на главную..."
  elif movie_data["title_name"] is None:
    if not text or payload or len(text) > 200:
      send_message(peer_id, "Введите название от 1 до 200 символов.", keyboard_return.get_keyboard())
      return
    movie_data["title_name"] = text
    send_message(peer_id, "Пожалуйста, выберите тип просмотра из предложенных:", keyboard_choise_type.get_keyboard())
    return
  elif movie_data["title_type"] is None:
    if command != "set_type" or payload.get("type") not in ("film", "serial"):
      send_message(peer_id, "Выберите фильм или сериал.", keyboard_choise_type.get_keyboard())
      return
    movie_data["title_type"] = payload["type"]
    send_message(peer_id, "Введите год выпуска фильма/сериала", keyboard_return.get_keyboard())
    return
  elif movie_data["title_year"] is None:
    try:
      year = int(text)
    except ValueError:
      year = 0
    if not 0 < year <= datetime.now().year:
      send_message(peer_id, "Введите корректный год выпуска.", keyboard_return.get_keyboard())
      return
    movie_data["title_year"] = year
    send_message(peer_id, "Выберите жанры вашего просмотра:", keyboard_choise_genre.get_keyboard())
    return
  elif command != "complete" or not movie_data["genre_list"]:
    if command == "set_genre":
      genre_idx = payload["genre_idx"]
      if genre_idx not in movie_data["genre_list"]:
        movie_data["genre_list"].append(genre_idx)
    prompt = "Следующий жанр..." if movie_data["genre_list"] else "Необходимо выбрать хотя бы один жанр..."
    send_message(peer_id, prompt, keyboard_choise_genre.get_keyboard())
    return
  else:
    result = Movies().create_movie(movie_data["title_name"], movie_data["title_type"],
                                   movie_data["title_year"], user_id,
                                   users_data[from_id]["current_list"], movie_data["genre_list"])
    if result is None:
      message = "Не удалось сохранить просмотр. Проверьте данные."
    elif result == "conflict":
      message = "Такое название уже есть в каталоге с другим годом или типом. Уточните название, например добавьте год."
    elif result:
      message = "Успешно создан новый просмотр! Возвращаем на главную..."
    else:
      message = "Такой просмотр уже есть в этом списке! Возвращаюсь на главное меню!"

  users_data[from_id].update(current_list=None, state="main_menu")
  movie_data.update(title_name=None, title_type=None, title_year=None, genre_list=[])
  send_message(peer_id, message, keyboard_main_menu.get_keyboard())
