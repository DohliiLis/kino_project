from PERSONAL_DATA import GROUP_ID
from PERSONAL_DATA import VK_TOKEN
from account import Account 
from lists import Lists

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

#клавиатура меню
keyboard_main_menu = VkKeyboard(one_time = False)

keyboard_main_menu.add_button("Мои Списки", color = VkKeyboardColor.PRIMARY, payload = {"command": "view_lists"})
keyboard_main_menu.add_line()
keyboard_main_menu.add_button("Добавить Список", color = VkKeyboardColor.POSITIVE, payload = {"command": "create_list"})

# отслеживание этапа диалога
dialog_temp = None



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
          reg_list.pop(peer_id)
          return
        print("что то не так с созданием списка")
    
      send_message(peer_id,
                   "Вероятно, этот юзернейм уже занят. Придумайте новый!")
      return

    if answer == "NO":
      reg_list[peer_id] = None
      send_message(peer_id, 
                   "Окей, подумайте ещё и напишите мне!")
      return

#основная логика после запуска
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
      registrarion(text, peer_id, from_id, payload, user)