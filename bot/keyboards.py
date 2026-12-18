from vk_api.keyboard import VkKeyboard, VkKeyboardColor

from database.movies import Movies

#здесь все клавиатуры

#клавиатура подтверждения регистрации
keyboard_acception = VkKeyboard(inline = True)

keyboard_acception.add_button("ДА", color = VkKeyboardColor.SECONDARY, payload = {"answer": "YES"})
keyboard_acception.add_button("НЕТ", color = VkKeyboardColor.SECONDARY, payload = {"answer": "NO"})

#клавиатура главного меню
keyboard_main_menu = VkKeyboard(one_time = False)

keyboard_main_menu.add_button("Личный список", color = VkKeyboardColor.POSITIVE, payload = {"command": "personal_list"})
keyboard_main_menu.add_line()
keyboard_main_menu.add_button("Мои Совместные Списки", color = VkKeyboardColor.PRIMARY, payload = {"command": "view_shared_lists"})
keyboard_main_menu.add_line()
keyboard_main_menu.add_button("Помощь", color = VkKeyboardColor.SECONDARY, payload = {"command": "help"})

# Оставляем строки для навигации и действий. VK допускает 6 строк inline.
def add_page(keyboard, items, page, size):
  start = page * size
  for label, payload in items[start:start + size]:
    keyboard.add_button(label[:39] + "…" if len(label) > 40 else label, payload=payload)
    keyboard.add_line()
  if page > 0:
    keyboard.add_button("Назад", payload={"command": "page", "page": page - 1})
  if start + size < len(items):
    keyboard.add_button("Далее", payload={"command": "page", "page": page + 1})
  keyboard.add_button("<-- Вернуться обратно", color=VkKeyboardColor.NEGATIVE, payload={"command": "return"})

def create_keyboard_lists(shared_lists_names, invitations, page=0):
  keyboard = VkKeyboard(inline=True)
  keyboard.add_button("Создать Совместный Список", color=VkKeyboardColor.POSITIVE, payload={"command": "new_shared_list"})
  keyboard.add_line()
  items = [(f"Приглашение #{idx}: {name}", {"command": "invitation", "id": idx})
           for idx, name, owner in invitations]
  items += [(f"#{idx} {name}", {"command": "view_list", "list_idx": idx})
            for name, idx in shared_lists_names]
  add_page(keyboard, items, page, 4)
  return keyboard.get_keyboard()

def create_keyboard_personal_movies(movies_dic, page=0, role=None):
  keyboard = VkKeyboard(inline=True)
  keyboard.add_button("Добавить Просмотр", color=VkKeyboardColor.POSITIVE, payload={"command": "new_movie"})
  keyboard.add_button("Рандомайзер", color=VkKeyboardColor.PRIMARY, payload={"command": "random"})
  keyboard.add_line()
  if role == "creator":
    keyboard.add_button("Пригласить по нику", payload={"command": "invite"})
    keyboard.add_button("Удалить Список", color=VkKeyboardColor.NEGATIVE, payload={"command": "delete_list"})
    keyboard.add_line()
  elif role == "member":
    keyboard.add_button("Покинуть Список", color=VkKeyboardColor.NEGATIVE, payload={"command": "leave_list"})
    keyboard.add_line()
  items = [(name, {"command": "view_movie_info", "index": idx})
           for name, idx in (movies_dic or {}).items()]
  add_page(keyboard, items, page, 3 if role else 4)
  return keyboard.get_keyboard()

def create_keyboard_shared_movies(movies_dic, role, page=0):
  return create_keyboard_personal_movies(movies_dic, page, role)

#клавиатура выбора типа просмотра
keyboard_choise_type = VkKeyboard(inline = True)
keyboard_choise_type.add_button("Сериал", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_type", "type": "serial"})
keyboard_choise_type.add_button("Фильм", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_type", "type": "film"})

keyboard_choise_type.add_line()
keyboard_choise_type.add_button("<-- Вернуться обратно", color=VkKeyboardColor.NEGATIVE, payload={"command": "return"})

#клавиатура возврата
keyboard_return = VkKeyboard(inline = True)
keyboard_return.add_button("<-- Вернуться обратно", color = VkKeyboardColor.NEGATIVE, payload = {"command": "return"})

#клавиатура выбора жанров
keyboard_choise_genre = VkKeyboard(inline = True)

keyboard_choise_genre.add_button("Драма", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_genre", "genre_idx": 1})
keyboard_choise_genre.add_button("Комедия", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_genre", "genre_idx": 2})
keyboard_choise_genre.add_line()
keyboard_choise_genre.add_button("Боевик", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_genre", "genre_idx": 3})
keyboard_choise_genre.add_button("Детектив", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_genre", "genre_idx": 4})
keyboard_choise_genre.add_line()
keyboard_choise_genre.add_button("Ужасы", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_genre", "genre_idx": 5})
keyboard_choise_genre.add_button("Триллер", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_genre", "genre_idx": 6})
keyboard_choise_genre.add_line()
keyboard_choise_genre.add_button("Фантастика", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_genre", "genre_idx": 7})
keyboard_choise_genre.add_button("Мультфильм", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_genre", "genre_idx": 8})
keyboard_choise_genre.add_line()
keyboard_choise_genre.add_button("Завершить Выбор", color = VkKeyboardColor.POSITIVE, payload = {"command": "complete"})

keyboard_choise_genre.add_button("Отмена", color=VkKeyboardColor.NEGATIVE, payload={"command": "return"})

#клавиатура действий с просмотром
def create_keyboard_action_with_movie(movie_id):
  keyboard = VkKeyboard(inline = True)

  movie = Movies()

  keyboard.add_button("Изменить Статус Просмотра", color = VkKeyboardColor.PRIMARY, payload = {"command": "set_new_status"})
  keyboard.add_line()

  if movie.is_info_is_NULL(movie_id, "watch_link"):
    keyboard.add_button("Добавить ссылку на просмотр", color = VkKeyboardColor.POSITIVE, payload = {"command": "set_link"})
  else:
    keyboard.add_button("Удалить ссылку на просмотр", color = VkKeyboardColor.NEGATIVE, payload = {"command": "delete_link"})

  keyboard.add_line()

  if movie.get_movie_info(movie_id)["type"] != "film":
    if movie.is_info_is_NULL(movie_id, "last_episode"):
      keyboard.add_button("Установить просмотренный эпизод", color = VkKeyboardColor.POSITIVE, payload = {"command": "set_episode"})
    else:
      keyboard.add_button("Удалить последний эпизод", color = VkKeyboardColor.NEGATIVE, payload = {"command": "delete_episode"})

  if movie.is_info_is_NULL(movie_id, "last_timestamp"):
    keyboard.add_button("Установить таймкод", color = VkKeyboardColor.POSITIVE, payload = {"command": "set_timestamp"})
  else:
    keyboard.add_button("Удалить таймкод", color = VkKeyboardColor.NEGATIVE, payload = {"command": "delete_timestamp"})
  
  keyboard.add_line()

  if movie.is_info_is_NULL(movie_id, "personal_comment"):
    keyboard.add_button("Добавить комментарий", color = VkKeyboardColor.POSITIVE, payload = {"command": "set_comment"})
  else:
    keyboard.add_button("Удалить комментарий", color = VkKeyboardColor.NEGATIVE, payload = {"command": "delete_comment"})

  if movie.is_info_is_NULL(movie_id, "rating"):
    keyboard.add_button("Добавить рейтинг", color = VkKeyboardColor.POSITIVE, payload = {"command": "set_rating"})
  else:
    keyboard.add_button("Удалить рейтинг", color = VkKeyboardColor.NEGATIVE, payload = {"command": "delete_rating"})

  keyboard.add_line()
  keyboard.add_button("Удалить просмотр", color = VkKeyboardColor.NEGATIVE, payload = {"command": "delete"})
  keyboard.add_line()
  keyboard.add_button("<-- Вернуться обратно", color = VkKeyboardColor.NEGATIVE, payload = {"command": "return"})

  return keyboard.get_keyboard()

#клавиатура выбора статуса
keyboard_new_status = VkKeyboard(inline = True)

keyboard_new_status.add_button("В Планах", color = VkKeyboardColor.SECONDARY, payload = {"command": "change_status", "new_status": "to watch"})
keyboard_new_status.add_button("Смотрю", color = VkKeyboardColor.SECONDARY, payload = {"command": "change_status", "new_status": "watching"})
keyboard_new_status.add_line()
keyboard_new_status.add_button("Просмотрено", color = VkKeyboardColor.SECONDARY, payload = {"command": "change_status", "new_status": "completed"})
keyboard_new_status.add_button("Любимый", color = VkKeyboardColor.SECONDARY, payload = {"command": "change_status", "new_status": "favorite"})
keyboard_new_status.add_line()
keyboard_new_status.add_button("<-- Вернуться обратно", color = VkKeyboardColor.NEGATIVE, payload = {"command": "return"})

#клавиатура для shared фильмов

def create_shared_movie_keyboard(movie_id):
  keyboard = VkKeyboard(inline = True)

  movie = Movies()

  keyboard.add_button("Изменить Статус Просмотра", color = VkKeyboardColor.PRIMARY, payload = {"command": "set_new_status"})
  keyboard.add_line()

  if movie.is_info_is_NULL(movie_id, "watch_link"):
    keyboard.add_button("Добавить ссылку на просмотр", color = VkKeyboardColor.POSITIVE, payload = {"command": "set_link"})
  else:
    keyboard.add_button("Удалить ссылку на просмотр", color = VkKeyboardColor.NEGATIVE, payload = {"command": "delete_link"})

  keyboard.add_line()

  if movie.get_movie_info(movie_id)["type"] != "film":
    if movie.is_info_is_NULL(movie_id, "last_episode"):
      keyboard.add_button("Установить просмотренный эпизод", color = VkKeyboardColor.POSITIVE, payload = {"command": "set_episode"})
    else:
      keyboard.add_button("Удалить последний эпизод", color = VkKeyboardColor.NEGATIVE, payload = {"command": "delete_episode"})

  if movie.is_info_is_NULL(movie_id, "last_timestamp"):
    keyboard.add_button("Установить таймкод", color = VkKeyboardColor.POSITIVE, payload = {"command": "set_timestamp"})
  else:
    keyboard.add_button("Удалить таймкод", color = VkKeyboardColor.NEGATIVE, payload = {"command": "delete_timestamp"})
  
  keyboard.add_line()
  keyboard.add_button("Удалить просмотр", color = VkKeyboardColor.NEGATIVE, payload = {"command": "delete"})
  keyboard.add_line()
  keyboard.add_button("<-- Вернуться обратно", color = VkKeyboardColor.NEGATIVE, payload = {"command": "return"})

  return keyboard.get_keyboard()
