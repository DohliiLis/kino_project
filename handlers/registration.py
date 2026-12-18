from bot.keyboards import keyboard_acception, keyboard_main_menu
from bot.vk_client import send_message
from bot.states import users_data

# регистрация пользователя
reg_list = {}

def registration(text, peer_id, from_id, payload, user):

  if peer_id not in reg_list.keys():
    send_message(peer_id,
                 "Здравствуйте, добро пожаловать в KINO_BOT!\n\n" \
                 "Вы для меня новенькое лицо. Введите ник, по которому вас смогут пригласить другие пользователи " \
                 "для составления совместных с вами списков!")
    reg_list[peer_id] = None
    return

  if reg_list[peer_id] is None:
    if payload or not text or len(text) > 40 or user.find_by_name(text):
      send_message(peer_id, "Введите свободный ник длиной от 1 до 40 символов.")
      return
    reg_list[peer_id] = text
    send_message(peer_id, f"Оставить ник «{text}»?", keyboard_acception.get_keyboard())
    return

  answer = payload.get("answer")
  if answer == "YES":
    if user.create_acc(from_id, reg_list[peer_id]):
      reg_list.pop(peer_id)
      users_data[from_id]["state"] = "main_menu"
      send_message(peer_id, "Аккаунт успешно создан! Добро пожаловать в наш бот!", keyboard_main_menu.get_keyboard())
    else:
      reg_list[peer_id] = None
      send_message(peer_id, "Этот ник уже занят. Придумайте новый!")
  elif answer == "NO":
    reg_list[peer_id] = None
    send_message(peer_id, "Окей, подумайте ещё и напишите мне!")
  else:
    send_message(peer_id, "Подтвердите ник или выберите другой.", keyboard_acception.get_keyboard())
