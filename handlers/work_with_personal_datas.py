from urllib.parse import urlparse

from bot.states import users_data
from bot.vk_client import send_message
from bot.keyboards import keyboard_return

from handlers.personal_list import print_personal_movie_info
from handlers.shared_list import print_shared_movie_info

from database.movies import Movies

def return_back(movie_id, peer_id, from_id):
  users_data[from_id]["state"] = "private_movie"
  if from_id in temp.keys():
        temp.pop(from_id)
        
  if users_data[from_id]["current_list"] == "Личный Список":
    print_personal_movie_info(movie_id, peer_id)
           
  else:
    print_shared_movie_info(movie_id, peer_id)

    
def is_valid_url(text):
    parsed = urlparse(text)

    return (
        parsed.scheme in ("http", "https")
        and bool(parsed.netloc)
        and "." in parsed.netloc
    )

temp = {}

def create_temp(from_id):
  return temp.setdefault(from_id, {
    "season": None,
    "episode": None,
    "hour": None,
    "minute": None,
    "second": None
  })

def create_format_timestamp(from_id):
  timestamp = ""

  if temp[from_id]["hour"]//10 > 0:
    timestamp+= f"{temp[from_id]["hour"]}:"
  else:
    timestamp += f"0{temp[from_id]["hour"]}:"

  if temp[from_id]["minute"]//10 > 0:
    timestamp += f"{temp[from_id]["minute"]}:"
  else:
    timestamp += f"0{temp[from_id]["minute"]}:"

  if temp[from_id]["second"]//10 > 0:
    timestamp += f"{temp[from_id]["second"]}"
  else:
    timestamp += f"0{temp[from_id]["second"]}"

  return timestamp

def change_link(payload, text, peer_id, from_id):
  command = payload.get("command")
  movie = Movies()
  movie_id = users_data[from_id]["current_movie"]

  if command == "return":

    return_back(movie_id, peer_id, from_id)
    return
  
  if is_valid_url(text) and movie.set_personal_info(movie_id, "watch_link", text):

    return_back(movie_id, peer_id, from_id)
    return

  else:
    send_message(peer_id, "Вы передали не ссылку. Попробуйте ещё", keyboard = keyboard_return.get_keyboard())
    return

def change_last_episode(payload, text, peer_id, from_id):
  command = payload.get("command")
  movie = Movies()
  movie_id = users_data[from_id]["current_movie"]

  if command == "return":

    return_back(movie_id, peer_id, from_id)
    return

  if from_id not in temp.keys():
    create_temp(from_id)
  
  try:
    number = int(text)
    if number > 0:
      if temp[from_id]["season"] is None:
        temp[from_id]["season"] = number
        send_message(peer_id, "Введите последнюю просмотренную серию", keyboard = keyboard_return.get_keyboard())
        return

      if temp[from_id]["episode"] is None:
        temp[from_id]["episode"] = number

      if movie.set_personal_info(movie_id, "last_episode", f"Сезон {temp[from_id]["season"]}, Серия {temp[from_id]["episode"]}"):
        return_back(movie_id, peer_id, from_id)
        return

    else:
      send_message(peer_id, "Серия и сезон не могут быть нулевыми и отрицательными...", keyboard = keyboard_return.get_keyboard())
      return

  except ValueError:
    send_message(peer_id, "Вы передали не число, напишите число пожалуйста!", keyboard = keyboard_return.get_keyboard())
    return

def change_last_timestamp(peer_id, payload, text, from_id):

  command = payload.get("command")
  movie = Movies()
  movie_id = users_data[from_id]["current_movie"]

  if command == "return":

    return_back(movie_id, peer_id, from_id)
    return

  if from_id not in temp.keys():
    create_temp(from_id)
  
  try:
    number = int(text)
    if number > 0:

      if temp[from_id]["hour"] is None:
        temp[from_id]["hour"] = number
        send_message(peer_id, "Введите минуту, на которой остановились", keyboard = keyboard_return.get_keyboard())
        return

      if number > 60:
        send_message(peer_id, "Дружеское напоминание: минут в часе не более 60, как и секунд в минуте", keyboard = keyboard_return.get_keyboard())
        return
      
      if temp[from_id]["minute"] is None:
        temp[from_id]["minute"] = number
        send_message(peer_id, "Введите секунду, на которой остановились", keyboard = keyboard_return.get_keyboard())
        return

      if temp[from_id]["second"] is None:
        temp[from_id]["second"] = number

      timestamp = create_format_timestamp(from_id)
      if movie.set_personal_info(movie_id, "last_timestamp", timestamp):
        return_back(movie_id, peer_id, from_id)
        return
    
    else:
      send_message(peer_id, "Серия и сезон не могут быть нулевыми и отрицательными...", keyboard = keyboard_return.get_keyboard())
      return

  
  except ValueError:
    send_message(peer_id, "Вы передали не число, напишите число пожалуйста!", keyboard = keyboard_return.get_keyboard())
    return

def change_comment(payload, text, from_id, peer_id):

  command = payload.get("command")
  movie = Movies()
  movie_id = users_data[from_id]["current_movie"]

  if command == "return":

    return_back(movie_id, peer_id, from_id)
    return

  if movie.set_personal_info(movie_id, "personal_comment", text):
          return_back(movie_id, peer_id, from_id)
          return

def change_rating(payload, text, from_id, peer_id):
  command = payload.get("command")
  movie = Movies()
  movie_id = users_data[from_id]["current_movie"]

  if command == "return":

    return_back(movie_id, peer_id, from_id)
    return

  try:

    number = int(text)

    if 0 < number <= 10:
      if movie.set_personal_info(movie_id, "rating", number):
        return_back(movie_id, peer_id, from_id)
        return

    send_message(peer_id, "Вводите цифру от 1 до 10", keyboard = keyboard_return.get_keyboard())

  except ValueError:
    send_message(peer_id, "Вы ввели не цифру. Введите цифру от 1 до 10", keyboard = keyboard_return.get_keyboard())
    return