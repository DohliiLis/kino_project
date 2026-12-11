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

# отслеживание этапа диалога
dialog_state_list = {}

def change_dialog_state(from_id, new_state):
  dialog_state_list[from_id] = new_state

def get_dialog_state(from_id):
  if from_id not in dialog_state_list:
    dialog_state_list[from_id] = "main_menu"
  return dialog_state_list[from_id]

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

    personal_list_id = lists.get_list_id("Личный Список", user_id)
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
    send_message(peer_id, "Возвращаюсь в главное меню!")
    change_dialog_state(from_id, "main_menu")
    return

  if command == "view_list":
    send_message(peer_id, "Скоро научусь показывать ваши списки, но пока не могу:(")
    return

def personal_list(payload, peer_id, from_id):
  command = payload.get("command")

  if command == "new_movie":
    send_message(peer_id, "Извини, пока что не умею создавать новые просмотры :(")
    return

  if command == "return":
    send_message(peer_id, "Возвращаюсь в главное меню!")
    change_dialog_state(from_id, "main_menu")
    return

  if command == "view_movie_info":
    send_message(peer_id, "Скоро научусь показывать инфо ваших просмотров, но пока не могу :(")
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