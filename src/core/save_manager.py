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

        with open(cls.SAVE_PATH, "w") as file:
            json.dump(data, file, indent=4)

    @classmethod
    def load(cls):
        with open(cls.SAVE_PATH, "r") as file:
            return json.load(file)
