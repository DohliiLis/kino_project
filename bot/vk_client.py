import json
import secrets
import vk_api
from vk_api.bot_longpoll import VkBotLongPoll
from vk_api.utils import get_random_id

from PERSONAL_DATA import GROUP_ID, VK_TOKEN
from bot.states import get_user_data

vk = None


def connect():
  global vk

  vk_session = vk_api.VkApi(
      token=VK_TOKEN,
      api_version="5.199"
  )
  vk_session.error_handlers.pop(6, None)

  vk = vk_session.get_api()

  return VkBotLongPoll(vk_session, GROUP_ID)


def send_message(peer_id, text, keyboard=None):
  if keyboard:
    layout = json.loads(keyboard)
    buttons = []

    if layout["inline"]:
      key = secrets.token_hex(6)

      for row in layout["buttons"]:
        for button in row:
          action = button["action"]
          payload = json.loads(action["payload"])

          payload["key"] = key
          buttons.append(payload)

          action["payload"] = json.dumps(
              payload,
              ensure_ascii=False
          )

      keyboard = json.dumps(layout, ensure_ascii=False)

    get_user_data(peer_id)["buttons"] = buttons

  while len(text) > 3000:
    vk.messages.send(
        peer_id=peer_id,
        message=text[:3000],
        random_id=get_random_id()
    )
    text = text[3000:]

  params = {
      "peer_id": peer_id,
      "message": text,
      "random_id": get_random_id()
  }

  if keyboard:
    params["keyboard"] = keyboard

  vk.messages.send(**params)