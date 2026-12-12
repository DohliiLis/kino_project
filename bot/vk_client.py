import vk_api

from PERSONAL_DATA import GROUP_ID, VK_TOKEN
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.utils import get_random_id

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
