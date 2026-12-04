import json
import os

class SaveManager:
    SAVE_PATH = "save/save.json"

    @classmethod
    def save(cls, current_map, player_x, player_y, player_state=None):
        os.makedirs("save", exist_ok=True)

        data = {
            "current_map": current_map,
            "x": player_x,
            "y": player_y
        }
        if player_state:
            data.update(player_state)

        cls.save_data(data)

    @classmethod
    def save_data(cls, data):
        os.makedirs(os.path.dirname(cls.SAVE_PATH), exist_ok=True)
        with open(cls.SAVE_PATH, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

    @classmethod
    def load(cls):
        with open(cls.SAVE_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
