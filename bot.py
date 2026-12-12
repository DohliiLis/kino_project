from PERSONAL_DATA import GROUP_ID
from PERSONAL_DATA import VK_TOKEN
from account import Account 
from lists import Lists
from movies import Movies

import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.utils import get_random_id
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
import json
import requests

vk_session = vk_api.VkApi(token = VK_TOKEN) 
vk = vk_session.get_api() 

longpoll = VkBotLongPoll(vk_session, GROUP_ID)

#функция для отправки сообщений
def send_message(peer_id, text, keyboard = None):

  params = {
    "peer_id": peer_id,
    "message": text, 
    "random_id": get_random_id(),
    "keyboard": keyboard
  }

  vk.messages.send(**params)

#здесь все клавиатуры

#клавиатура подтверждения регистрации
keyboard_acception_name = VkKeyboard(inline = True)

keyboard_acception_name.add_button("ДА", color = VkKeyboardColor.SECONDARY, payload = {"answer": "YES"})
keyboard_acception_name.add_button("НЕТ", color = VkKeyboardColor.SECONDARY, payload = {"answer": "NO"})

#клавиатура главного меню
keyboard_main_menu = VkKeyboard(one_time = False)

keyboard_main_menu.add_button("Личный список", color = VkKeyboardColor.POSITIVE, payload = {"command": "personal_list"})
keyboard_main_menu.add_line()
keyboard_main_menu.add_button("Мои Совместные Списки", color = VkKeyboardColor.PRIMARY, payload = {"command": "view_shared_lists"})
keyboard_main_menu.add_line()
keyboard_main_menu.add_button("Помощь", color = VkKeyboardColor.SECONDARY, payload = {"command": "help"})

#динамическая клавиатура для совместных списков
def create_keyboard_lists(shared_lists_names):
  keyboard = VkKeyboard(inline = True)

  keyboard.add_button("Создать Совместный Список", color = VkKeyboardColor.POSITIVE, payload = {"command": "new_shared_list"})
  keyboard.add_line()

  if shared_lists_names is not None:
    for i in range(len(shared_lists_names)):
      keyboard.add_button(shared_lists_names[i], color = VkKeyboardColor.SECONDARY, payload = {"command": "view_list", "list_idx": i})
      keyboard.add_line()

  keyboard.add_button("<-- Вернуться обратно", color = VkKeyboardColor.NEGATIVE, payload = {"command": "return"})

  return keyboard.get_keyboard()

#динамическая клавиатура для фильмов личного списка
def create_keyboard_personal_movies(movies_dic):
  keyboard = VkKeyboard(inline = True)

  keyboard.add_button("Добавить Просмотр", color = VkKeyboardColor.POSITIVE, payload = {"command": "new_movie"})
  keyboard.add_line()

  if movies_dic is not None:
    for movie, idx in movies_dic.items():
      keyboard.add_button(movie, color = VkKeyboardColor.SECONDARY, payload = {"command": "view_movie_info", "index": idx})
      keyboard.add_line()

  keyboard.add_button("<-- Вернуться обратно", color = VkKeyboardColor.NEGATIVE, payload = {"command": "return"})

  return keyboard.get_keyboard()

#клавиатура выбора типа просмотра
keyboard_choise_type = VkKeyboard(inline = True)
keyboard_choise_type.add_button("Сериал", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_type", "type": "serial"})
keyboard_choise_type.add_button("Фильм", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_type", "type": "film"})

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

#клавиатура действий с просмотром
keyboard_action_with_movie = VkKeyboard(inline = True)

keyboard_action_with_movie.add_button("Изменить Статус Просмотра", color = VkKeyboardColor.PRIMARY, payload = {"command": "set_new_status"})
keyboard_action_with_movie.add_line()
keyboard_action_with_movie.add_button("Добавить ссылку на просмотр", color = VkKeyboardColor.POSITIVE, payload = {"command": "set_link"})
keyboard_action_with_movie.add_line()
keyboard_action_with_movie.add_button("Установить просмотренный эпизод", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_episode"})
keyboard_action_with_movie.add_button("Установить таймкод", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_timestamp"})
keyboard_action_with_movie.add_line()
keyboard_action_with_movie.add_button("Добавить комментарий", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_comment"})
keyboard_action_with_movie.add_button("Добавить рейтинг", color = VkKeyboardColor.SECONDARY, payload = {"command": "set_rating"})
keyboard_action_with_movie.add_line()
keyboard_action_with_movie.add_button("Удалить просмотр", color = VkKeyboardColor.NEGATIVE, payload = {"command": "delete"})
keyboard_action_with_movie.add_line()
keyboard_action_with_movie.add_button("<-- Вернуться обратно", color = VkKeyboardColor.NEGATIVE, payload = {"command": "return"})

# отслеживание этапа диалога
dialog_state_list = {}

def change_dialog_state(from_id, new_state):
  dialog_state_list[from_id] = new_state

def get_dialog_state(from_id):
  if from_id not in dialog_state_list:
    dialog_state_list[from_id] = "main_menu"
  return dialog_state_list[from_id]

#отслеживание нынешнего списка
current_list_name = {}

def change_current_list_name(from_id, new_name):
  current_list_name[from_id] = new_name

def get_current_list_name(from_id):
  if from_id not in current_list_name:
    current_list_name[from_id] = None
  return current_list_name[from_id]

# создание просмотра
creation = {}

def start_creation(from_id):
  return creation.setdefault(from_id, {
    "title_name": None, 
    "title_type": None,
    "title_year": None,
    "genre_list": []
    })


#вывод информации
def print_movie_info(idx):
    
  movies = Movies()
  info = movies.get_movie_info(idx)
  genres = movies.get_movie_genres(idx)
  personal_info = movies.get_personal_movie_info(idx)

  type = "Фильм" if info['type'] == "film" else "Сериал"
  if info['status'] == "to watch":
    status = "в планах"
  elif info['statis'] == "watching":
    status = "смотрю"
  elif info['status'] == "completed":
    status = "просмотрено"
  else:
    status = "любимый"

  send_message(peer_id, f"Инфо просмотра: \n\n" \
  f"Название: \"{info['title']}\"\n"
  f"Тип: {type}\n"
  f"Год выпуска: {info['year']}\n"
  f"Жанры: {genres}\n"
  f"Статус просмотра: {status}\n\n"
  f"Ссылка на просмотр: {info['watch_link'] if info['watch_link'] is not None else "не добавлена"}\n"
  f"Последний просмотренный эпизод: {info['last_episode'] if info['last_episode'] is not None else "не добавлен"}\n"
  f"Последний таймкод: {info['last_timestamp'] if info['last_timestamp'] is not None else "не добавлен"}\n\n"
  f"Мой комментарий: {personal_info['personal_comment'] if personal_info['personal_comment'] is not None else "не добавлен"}\n"
  f"Моя оценка: {"⭐" * personal_info['rating'] if personal_info['rating'] is not None else "отсутствует"}\n", 
   keyboard = keyboard_action_with_movie.get_keyboard())
  
# регистрация пользователя
reg_list = {}

def registrarion(text, peer_id, from_id, payload, user):

  if peer_id not in reg_list.keys():
    send_message(peer_id,
                 "Здравствуйте, добро пожаловать в KINO_BOT!\n\n" \
                 "Вы для меня новенькое лицо. Введите ник, по которому вас смогут пригласить другие пользователи" \
                 "для составления совместных с вами списков!")
    reg_list[peer_id] = None
    return

  if reg_list[peer_id] is None:
    reg_list[peer_id] = text
    send_message(peer_id, 
                 "Вы уверены, что вам нравится это имя?", keyboard_acception_name.get_keyboard())
    return

  if payload:
    answer = payload.get("answer")
    if answer == "YES":

      if user.create_acc(from_id, reg_list[peer_id]):
        send_message(peer_id, 
                     "Аккаунт успешно создан! Добро пожаловать в наш бот!")

        if Lists().create_list(user.get_acc_id(), "Личный Список", "personal"):
          change_dialog_state(from_id, "main_menu")
          reg_list.pop(peer_id)
          return
    
      send_message(peer_id,
                   "Вероятно, этот юзернейм уже занят. Придумайте новый!")
      return

    if answer == "NO":
      reg_list[peer_id] = None
      send_message(peer_id, 
                   "Окей, подумайте ещё и напишите мне!")
      return

#основное меню
def main_menu(payload, user_id, peer_id, from_id):

  command = payload.get("command")

  if command == "personal_list":
    lists = Lists()
    movies = Movies()

    change_current_list_name(from_id, "Личный Список")

    personal_list_id = lists.get_list_id(get_current_list_name(from_id), user_id)
    movies_in_list_id = lists.get_movies_in_list_id(personal_list_id)
    movie_names = movies.get_movies_names_with_indexes(movies_in_list_id)

    send_message(peer_id, "Мой Список", keyboard = create_keyboard_personal_movies(movie_names))
    change_dialog_state(from_id, "personal_list")
    return

  if command == "view_shared_lists":
    lists = Lists()
    shared_lists_names = lists.get_shares_lists_names(user_id)

    send_message(peer_id, "Мои Совместные Списки", keyboard = create_keyboard_lists(shared_lists_names))
    change_dialog_state(from_id, "my_shared_lists_menu")
    return

  if command == "help":
    send_message(peer_id, "Этот бот предназначен для планирования просмотра кино!\n\n"
    "Изначально вам доступен ваш единственный персональный список. Его вы можете просмотреть по кнопке [Личный список]!\n\n"
    "Так же вы можете создавать списки для планирования просмотра вместе с своим другом!\n"
    "Для этого перейдите в [Мои Совместные Списки] и нажмите [Создать Новый Список]\n"
    "Будьте внимательны! Ваши записи о фильмах не копируются из личного списка в совместный и обратно. Записи могут отличаться!\n\n"
    "Надеюсь, вам понравится пользоваться нашим KINO_BOT! ;)")

#меню совместных списков
def my_shared_lists_menu(payload, peer_id, from_id):
  command = payload.get("command")

  if command == "new_shared_list":
    send_message(peer_id, "Скоро научусь создавать, но пока не могу:(")
    return

  if command == "return":
    send_message(peer_id, "Возвращаюсь в главное меню!", keyboard = keyboard_main_menu.get_keyboard())
    change_dialog_state(from_id, "main_menu")
    return

  if command == "view_list":
    send_message(peer_id, "Скоро научусь показывать ваши списки, но пока не могу:(")
    return

# персональный список
def personal_list(payload, peer_id, from_id):
  command = payload.get("command")

  if command == "new_movie":
    send_message(peer_id, "Введи полное название фильма/сериала", keyboard = keyboard_return.get_keyboard())
    change_dialog_state(from_id, "create_movie")
    return

  if command == "return":
    send_message(peer_id, "Возвращаюсь в главное меню!", keyboard = keyboard_main_menu.get_keyboard())
    change_current_list_name(from_id, None)
    change_dialog_state(from_id, "main_menu")
    return

  if command == "view_movie_info":
    idx = payload.get("index")
    print_movie_info(idx)
    change_dialog_state(from_id, idx)
    return

def create_movie(text, payload, from_id, peer_id, user_id):
  command = payload.get("command")

  if from_id not in creation.keys():
    movie_data = start_creation(from_id)
  else:
    movie_data = creation[from_id]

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

    result = movies.create_movie(movie_data["title_name"], movie_data["title_type"], movie_data["title_year"], user_id)

    movie_id = result[0]
    if movies.add_genres_to_movie(movie_id, movie_data["genre_list"]):

      list_id = lists.get_list_id(get_current_list_name(from_id), user_id)
      lists.add_movie_to_list(movie_id, list_id)
      send_message(peer_id, "Успешно создан новый просмотр! Возаращаем на главную...", keyboard = keyboard_main_menu.get_keyboard())
      change_current_list_name(from_id, None)
      change_dialog_state(from_id, "main_menu")

      return
    
  if command == "return":
    send_message(peer_id, "Возвращаем на главную...", keyboard = keyboard_main_menu.get_keyboard())
    change_dialog_state("main_menu")
    return

def action_with_movie(peer_id, from_id, payload):
  command = payload.get("command")

  if command == "set_new_status":
    send_message(peer_id, "Пока не умею менять статус просмотра, но обязательно научусь..:(")
    return

  if command == "set_link":
    send_message(peer_id, "Пока не умею добавлять ссылки, но обязательно научусь..:(")
    return

  if command == "set_episode":
    send_message(peer_id, "Пока не умею добавлять эпизод, но обязательно научусь..:(")
    return

  if command == "set_timestamp":
    send_message(peer_id, "Пока не умею добавлять таймкод, но обязательно научусь..:(")
    return

  if command == "set_comment":
    send_message(peer_id, "Пока не умею добавлять комментарий, но обязательно научусь..:(")
    return

  if command == "set_rating":
    send_message(peer_id, "Пока не умею добавлять рейтинг, но обязательно научусь..:(")
    return

  if command == "delete":
    send_message(peer_id, "Пока не умею удалять просмотр, но обязательно научусь..:(")
    return

  if command == "return":
    idx = get_dialog_state(from_id)
    lists = Lists()
    movies = Movies()
    
    personal_list_id = lists.get_list_id(get_current_list_name(from_id), user_id)
    movies_in_list_id = lists.get_movies_in_list_id(personal_list_id)
    movie_names = movies.get_movies_names_with_indexes(movies_in_list_id)

    send_message(peer_id, "Мой Список", keyboard = create_keyboard_personal_movies(movie_names))
    change_dialog_state(from_id, "personal_list" if get_current_list_name(from_id) == "Личный Список" else "main_menu")
    return

#основная логика обработки ответа
for event in longpoll.listen():
  if event.type == VkBotEventType.MESSAGE_NEW:

    message = event.obj.message
    text = message["text"]
    peer_id = message["peer_id"]
    from_id = message["from_id"]
    payload = json.loads(message.get("payload")) if message.get("payload") else {}

    if from_id < 0: #это типа проверка на то что пишет человек. у сообществ отрицательнвй айди обычно
      continue

    user = Account(from_id)
    user_id = user.get_acc_id()
    username = user.get_acc_name()

    if user_id is None:
      change_dialog_state(from_id, "registration")
      registrarion(text, peer_id, from_id, payload, user)

    dialog_state = get_dialog_state(from_id)

    if dialog_state == "main_menu":
      if not payload:
        send_message(peer_id, f"Добро пожаловать, {username}!", keyboard = keyboard_main_menu.get_keyboard())
      main_menu(payload, user_id, peer_id, from_id)

    elif dialog_state == "my_shared_lists_menu":
      my_shared_lists_menu(payload, peer_id, from_id)

    elif dialog_state == "personal_list":
      personal_list(payload, peer_id, from_id)

    elif dialog_state == "create_movie":
      create_movie(text, payload, from_id, peer_id, user_id)

    elif type(dialog_state) is int:
      action_with_movie(peer_id, from_id, payload)