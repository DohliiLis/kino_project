# отслеживание этапа диалога
users_data = {}

def get_user_data(from_id):
    return users_data.setdefault(from_id, {
        "state": "main_menu",
        "current_list": None,
        "current_movie": None,
        "creation": {
            "title_name": None,
            "title_type": None,
            "title_year": None,
            "genre_list": []
        }
    })