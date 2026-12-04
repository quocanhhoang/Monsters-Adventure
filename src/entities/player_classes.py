PLAYER_CLASSES = {
    "warrior": {
        "name": "Chiến binh", "sprite": "swordsman",
        "description": "Bền bỉ, cân bằng giữa tấn công và phòng thủ.",
        "stats": {"attack": 12, "hp": 120, "mp": 40, "level": 1, "defense": 3,
                  "pierce_defense": 0, "dodge": 0, "element_resistance": {"water": 0, "ice": 0, "fire": 0},
                  "all_element_resistance": 0, "ignore_element_resistance": 0,
                  "critical_rate": 0.03, "critical_damage": 1.5, "speed": 280, "attack_element": "physical"},
    },
    "archer": {
        "name": "Cung thủ", "sprite": "archer",
        "description": "Nhanh nhẹn, cơ động và tấn công chí mạng tốt.",
        "stats": {"attack": 10, "hp": 95, "mp": 60, "level": 1, "defense": 1,
                  "pierce_defense": 1, "dodge": 0.03, "element_resistance": {"water": 0, "ice": 0, "fire": 0},
                  "all_element_resistance": 0, "ignore_element_resistance": 0,
                  "critical_rate": 0.08, "critical_damage": 1.7, "speed": 320, "attack_element": "physical"},
    },
    "assassin": {
        "name": "Sát thủ", "sprite": "assassin",
        "description": "Tốc độ cao, né tránh và chí mạng vượt trội.",
        "stats": {"attack": 11, "hp": 90, "mp": 50, "level": 1, "defense": 0,
                  "pierce_defense": 2, "dodge": 0.08, "element_resistance": {"water": 0, "ice": 0, "fire": 0},
                  "all_element_resistance": 0, "ignore_element_resistance": 0,
                  "critical_rate": 0.12, "critical_damage": 1.8, "speed": 350, "attack_element": "physical"},
    },
}
