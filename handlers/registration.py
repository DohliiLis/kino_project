from database.lists import Lists

from bot.keyboards import keyboard_acception_name
from bot.vk_client import send_message
from bot.states import users_data

# регистрация пользователя
reg_list = {}

def registration(text, peer_id, from_id, payload, user):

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
          users_data[from_id]["state"] = "main_menu"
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