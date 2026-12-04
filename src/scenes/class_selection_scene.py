import copy
import os
import pygame

from src.core.settings import WIDTH, HEIGHT
from src.core.save_manager import SaveManager
from src.entities.player_classes import PLAYER_CLASSES


class ClassSelectionScene:
    CLASS_IDS = tuple(PLAYER_CLASSES)

    def __init__(self, save_data):
        self.save_data = save_data
        self.selected = 0
        self.started = False
        self.cards = [pygame.Rect(70 + i * 385, 175, 350, 360) for i in range(len(self.CLASS_IDS))]
        self.start_button = pygame.Rect(WIDTH // 2 - 155, 570, 310, 64)
        self.previews = {}
        for class_id in self.CLASS_IDS:
            sprite_name = PLAYER_CLASSES[class_id]["sprite"]
            folder = f"assets/sprites/players/{sprite_name}/idle/right"
            files = sorted(os.listdir(folder)) if os.path.isdir(folder) else []
            if not files:
                folder = "assets/sprites/players/swordsman/idle/right"
                files = sorted(os.listdir(folder))
            if files:
                self.previews[class_id] = pygame.image.load(os.path.join(folder, files[0])).convert_alpha()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                self.selected = (self.selected + (1 if event.key == pygame.K_RIGHT else -1)) % len(self.CLASS_IDS)
            elif event.key == pygame.K_RETURN:
                self._start()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, rect in enumerate(self.cards):
                if rect.collidepoint(event.pos):
                    self.selected = index
                    return
            if self.start_button.collidepoint(event.pos):
                self._start()

    def _start(self):
        class_id = self.CLASS_IDS[self.selected]
        data = copy.deepcopy(self.save_data)
        if "player_class" in data:
            self.started = True
            return
        class_stats = copy.deepcopy(PLAYER_CLASSES[class_id]["stats"])
        old_stats = data.get("stats", {})
        old_hp_max = old_stats.get("hp", 100)
        old_mp_max = old_stats.get("mp", 50)
        hp_ratio = data.get("hp", old_hp_max) / old_hp_max if old_hp_max else 1
        mp_ratio = data.get("mp", old_mp_max) / old_mp_max if old_mp_max else 1
        data["player_class"] = class_id
        data["stats"] = class_stats
        data["hp"] = min(class_stats["hp"], round(class_stats["hp"] * hp_ratio))
        data["mp"] = min(class_stats["mp"], round(class_stats["mp"] * mp_ratio))
        inventory = data.setdefault("inventory", {})
        if data.get("level", 1) == 1:
            inventory["skill_points"] = 1
        SaveManager.save_data(data)
        self.save_data = data
        self.started = True

    def update(self, dt):
        pass

    def draw(self, screen):
        screen.fill((24, 31, 43))
        font = pygame.font.SysFont("segoeui", 36)
        title = pygame.font.SysFont("segoeui", 24)
        small = pygame.font.SysFont("segoeui", 19)
        heading = font.render("Chọn class", True, (250, 230, 190))
        screen.blit(heading, (WIDTH // 2 - heading.get_width() // 2, 65))
        hint = small.render("Lựa chọn này được lưu và không thể đổi sau khi bắt đầu.", True, (210, 215, 225))
        screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 125))
        for index, class_id in enumerate(self.CLASS_IDS):
            class_info = PLAYER_CLASSES[class_id]
            rect = self.cards[index]
            pygame.draw.rect(screen, (64, 79, 99) if index == self.selected else (40, 49, 64), rect, border_radius=12)
            pygame.draw.rect(screen, (225, 190, 120) if index == self.selected else (105, 119, 135), rect, 3, border_radius=12)
            screen.blit(title.render(class_info["name"], True, (255, 240, 210)), (rect.x + 22, rect.y + 18))
            preview = self.previews.get(class_id)
            if preview:
                scale = min(145 / preview.get_width(), 185 / preview.get_height())
                size = (int(preview.get_width() * scale), int(preview.get_height() * scale))
                image = pygame.transform.smoothscale(preview, size)
                screen.blit(image, (rect.centerx - size[0] // 2, rect.y + 65))
            screen.blit(small.render(class_info["description"], True, (220, 225, 230)), (rect.x + 18, rect.y + 260))
            stats = class_info["stats"]
            stat_line = f"HP {stats['hp']}   MP {stats['mp']}   Công {stats['attack']}"
            screen.blit(small.render(stat_line, True, (255, 220, 145)), (rect.x + 22, rect.y + 310))
        pygame.draw.rect(screen, (95, 135, 91), self.start_button, border_radius=8)
        label = title.render("Bắt đầu", True, (255, 255, 255))
        screen.blit(label, (self.start_button.centerx - label.get_width() // 2,
                            self.start_button.centery - label.get_height() // 2))
