from bot.states import users_data

from handlers.work_with_personal_datas import return_back
from handlers.main_menu import show_personal_list

from database.movies import Movies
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
    movie = Movies()
    if movie.delete_movie_by_index(movie_id) and lists.delete_movie_from_list(movie_id, list_id):
      show_personal_list(from_id, user_id, peer_id)
      users_data[from_id]["current_movie"] = None
      users_data[from_id]["state"] = "personal_list"
      return
