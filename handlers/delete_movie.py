from bot.states import users_data

from handlers.work_with_personal_datas import return_back
from handlers.main_menu import show_current_list

from database.lists import Lists


def delete_movie(payload, peer_id, from_id, user_id):
  movie_id = users_data[from_id]["current_movie"]
  list_id = users_data[from_id]["current_list"]
  answer = payload.get("answer")

  if answer == "NO":

    return_back(movie_id, peer_id, from_id)
    return

  if answer == "YES":

    lists = Lists()
    if lists.delete_movie_from_list(movie_id, list_id):
      show_current_list(from_id, user_id, peer_id)
