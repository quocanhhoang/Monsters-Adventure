MAP_DATA = {
    "villageMap": {
        "file": "data/villageMap.txt",
        "background": "assets/background/Summer2.png",
        "background_color": (46, 64, 57),
        "tiles": {1: {"asset": "assets/tileset/Fields/FieldsTile_01.png"}, 2: {"color": (200, 170, 0)}},
        "player_stats": {},
        "debug_areas": False,
        "monsters": [{"x": 1500, "y": 1000, "patrol_area": (1380, 880, 1620, 1120), "debug": False}]
    },

    "forestMap": {
        "file": "data/forestMap.txt",
        "background": None,
        "background_color": (36, 57, 45),
        "tiles": {1: {"asset": "assets/tileset/Fields/FieldsTile_01.png"}, 2: {"color": (200, 170, 0)}},
        "player_stats": {}, "debug_areas": False, "monsters": []
    },

    "barrenLand": {
        "file": "data/barrenLand.txt",
        "background": None,
        "background_color": (83, 66, 48),
        "tiles": {1: {"asset": "assets/tileset/Fields/FieldsTile_01.png"}, 2: {"color": (200, 170, 0)}},
        "player_stats": {}, "debug_areas": False, "monsters": []
    }
}
