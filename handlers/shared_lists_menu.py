from bot.vk_client import send_message
from bot.states import users_data
from bot.keyboards import keyboard_main_menu, keyboard_return, keyboard_acception

from database.lists import Lists
from handlers.main_menu import show_current_list, show_shared_lists

#меню совместных списков
def my_shared_lists_menu(payload, peer_id, from_id, user_id):
  command = payload.get("command")

  if command == "new_shared_list":
    send_message(peer_id, "Введите название совместного списка:", keyboard = keyboard_return.get_keyboard())
    users_data[from_id]["state"] = "create_shared_list"
    return

  if command == "return":
    send_message(peer_id, "Возвращаюсь в главное меню!", keyboard = keyboard_main_menu.get_keyboard())
    users_data[from_id]["state"] = "main_menu"
    return

  lists = Lists()
  data = users_data[from_id]

  if data["state"] == "answer_invitation":
    if payload.get("answer") not in ("YES", "NO"):
      send_message(peer_id, "Принять приглашение?", keyboard_acception.get_keyboard())
      return
    accept = payload["answer"] == "YES"
    if not lists.answer_invitation(data.pop("invitation"), user_id, accept):
      send_message(peer_id, "Приглашение больше не действует.")
    else:
      send_message(peer_id, "Вы вступили в список!" if accept else "Приглашение отклонено.")

  elif command == "invitation":
    for idx, name, owner in lists.get_invitations(user_id):
      if idx == payload.get("id"):
        data.update(state="answer_invitation", invitation=idx)
        send_message(peer_id, f"{owner} приглашает вас в список «{name}». Принять приглашение?",
                     keyboard_acception.get_keyboard())
        return
    send_message(peer_id, "Приглашение больше не действует.")
    
  elif command == "view_list":
    list_id = payload.get("list_idx")
    if lists.get_user_role(list_id, user_id) and not lists.is_list_personal(list_id):
      data["current_list"] = list_id
      show_current_list(from_id, user_id, peer_id)
      return
    send_message(peer_id, "Список больше недоступен.")
  show_shared_lists(peer_id, user_id, payload.get("page", 0))
