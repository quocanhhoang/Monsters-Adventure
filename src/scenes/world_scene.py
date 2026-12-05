# src/scenes/world_scene.py

from src.scenes.base_scene import BaseScene
from src.entities.player import Player
from src.core.camera import Camera
from src.core.settings import (
    WORLD_WIDTH, WORLD_HEIGHT,
    TILE_SIZE, WIDTH, HEIGHT,
    CELL_QUANTITY
    )
from src.entities.monster import Monster
from src.world.map_loader import MapLoader
from src.world.exit_zone import ExitZone
from src.core.save_manager import SaveManager
from src.world.map_data import MAP_DATA
from src.world.tile_types import TILE_TYPES
from src.scenes.inventory import Inventory

import pygame

class WorldScene(BaseScene):
    def load_map(self, map_name):
        config = MAP_DATA[map_name]
        path = config["file"]
        self.background_color = config.get("background_color", (35, 35, 35))
        self.background_image = None
        if config.get("background"):
            image = pygame.image.load(config["background"]).convert()
            self.background_image = pygame.transform.scale(image, (WIDTH, HEIGHT))
        self.tile_config = {tile_id: {**tile, **config.get("tiles", {}).get(tile_id, {})}
                            for tile_id, tile in TILE_TYPES.items()}
        self.tile_images = {}
        for tile_id, tile in self.tile_config.items():
            if tile.get("asset"):
                self.tile_images[int(tile_id)] = pygame.transform.scale(
                    pygame.image.load(tile["asset"]).convert_alpha(), (TILE_SIZE, TILE_SIZE))

        self.map_data = MapLoader.load(path)

        self.map_width = (max(len(row) for row in self.map_data) * TILE_SIZE)
        self.map_height = (len(self.map_data) * TILE_SIZE)

        self.ground_tiles = []
        self.platform_tiles = []
        self.exit_zones = []

        for row_index, row in enumerate(self.map_data):
            for col_index, cell in enumerate(row):
                if cell == 1:
                    rect = pygame.Rect(
                        col_index * TILE_SIZE,
                        row_index * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )

                    # self.ground_tiles.append(
                    # self.platform_tiles.append(
                    #     rect
                    # )

                elif cell == 2:
                    rect = pygame.Rect(
                        col_index * TILE_SIZE,
                        row_index * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )

                    self.platform_tiles.append(
                        rect
                    )

                elif cell == 3:
                    rect = pygame.Rect(
                        col_index * TILE_SIZE,
                        row_index * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )

                    self.platform_tiles.append(
                        rect
                    )

                elif cell == 4:
                    rect = pygame.Rect(
                        col_index * TILE_SIZE,
                        row_index * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )

                    self.platform_tiles.append(
                        rect
                    )

                elif cell == 5:
                    rect = pygame.Rect(
                        col_index * TILE_SIZE,
                        row_index * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )

                    self.platform_tiles.append(
                        rect
                    )

                elif cell == 6:
                    rect = pygame.Rect(
                        col_index * TILE_SIZE,
                        row_index * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )

                    self.platform_tiles.append(
                        rect
                    )

        if map_name == "villageMap":
            self.exit_zones.append(ExitZone(5, 475, 10, 100, "forestMap", 3790, 1032))
        elif map_name == "forestMap":
            self.exit_zones.append(ExitZone(3823, 988, 10, 100, "villageMap", 15, 544))
        self.monsters = [Monster(**monster_config) for monster_config in config.get("monsters", [])]
        self.debug_areas = config.get("debug_areas", False)
        if self.debug_areas:
            for monster in self.monsters:
                monster.debug = True

    def __init__(self):
        self.camera = Camera()

        save_data = SaveManager.load()

        self.current_map = save_data["current_map"] # Bản đồ hiện tại
        self.load_map(self.current_map) # Tải bản đồ ban đầu

        self.player = Player(
            save_data["x"],
            save_data["y"],
            {**MAP_DATA[self.current_map].get("player_stats", {}), **save_data.get("stats", {})},
            save_data.get("player_class", "warrior")
        )

        self.player.rect.x = self.player.x
        self.player.rect.y = self.player.y
        self.player.hp = save_data.get("hp", self.player.hp)
        self.player.mp = save_data.get("mp", self.player.mp)
        self.player.level = save_data.get("level", self.player.level)
        self.player.experience = save_data.get("experience", 0)
        self.player.currency = save_data.get("currency", 0)
        self.player.effects = save_data.get("effects", [])
        self.inventory = Inventory(save_data.get("inventory"))
        self.skill_cooldowns = {skill["name"]: 0 for skill in self.inventory.SKILLS}
        self.inventory.known_level = min(self.inventory.known_level, self.player.level)
        self.inventory.apply_equipment(self.player)


    def update(self, dt):
        if self.inventory.open:
            self.save()
            return
        for name in self.skill_cooldowns:
            self.skill_cooldowns[name] = max(0, self.skill_cooldowns[name] - dt)
        self.player.update(dt, self.ground_tiles, self.platform_tiles, self.map_width, self.map_height)
        self.player.update_effects(dt)
        self.inventory.sync_level(self.player)

        if self.player.is_attacking and not self.player.damage_dealt:
            for monster in self.monsters:
                if monster.hp > 0 and self.player.attack_rect.colliderect(monster.rect):
                    self.player.deal_damage(monster)
                    self.player.damage_dealt = True
                    if monster.hp == 0:
                        self.player.receive_rewards(monster.exp_reward, monster.currency_reward)
                    break

        target_zone = None

        for zone in self.exit_zones:
            if self.player.rect.colliderect(zone.rect):
                target_zone = zone
                break

        if target_zone:
            self.current_map = target_zone.target_map
            self.load_map(self.current_map)

            self.player.x = target_zone.spawn_x
            self.player.y = target_zone.spawn_y

            self.player.rect.x = self.player.x
            self.player.rect.y = self.player.y

        self.save()

        self.camera.update(self.player, self.map_width, self.map_height)
        for monster in self.monsters:
            monster.update(dt, self.player, self.ground_tiles + self.platform_tiles)

    def save(self):
        SaveManager.save(self.current_map, self.player.x, self.player.y, {
            "player_class": self.player.player_class,
            "hp": self.player.hp, "mp": self.player.mp, "level": self.player.level,
            "experience": self.player.experience, "currency": self.player.currency,
            "stats": self.player.stats,
            "effects": self.player.effects,
            **self.inventory.to_dict()
        })

    def handle_event(self, event):
        was_open = self.inventory.open
        self.inventory.handle_event(event, self.player, self.monsters)
        if was_open or (event.type == pygame.KEYDOWN and event.key == pygame.K_F1):
            return
        if event.type == pygame.KEYDOWN and pygame.K_1 <= event.key <= pygame.K_5:
            self.cast_skill(event.key - pygame.K_1)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, rect in enumerate(self.inventory.hotbar_rects):
                if rect.collidepoint(event.pos):
                    self.cast_skill(index)
                    break

    def cast_skill(self, slot):
        skill_name = self.inventory.hotbar[slot]
        skill = next((entry for entry in self.inventory.SKILLS if entry["name"] == skill_name), None)
        if not skill:
            self.inventory._notify("Ô kỹ năng này chưa được gán.")
            return
        if self.skill_cooldowns[skill_name] > 0:
            self.inventory._notify(f"Còn {self.skill_cooldowns[skill_name]:.1f} giây hồi chiêu.")
            return
        if self.player.mp < skill["cost"]:
            self.inventory._notify("Không đủ MP để sử dụng kỹ năng.")
            return
        targets = [monster for monster in self.monsters if monster.hp > 0]
        target = min(targets, key=lambda monster: pygame.Vector2(monster.rect.center).distance_to(self.player.rect.center), default=None)
        if not target or pygame.Vector2(target.rect.center).distance_to(self.player.rect.center) > 180:
            self.inventory._notify("Không có mục tiêu trong tầm kỹ năng.")
            return
        level = self.inventory.skill_levels[skill_name]
        multiplier = skill["multiplier"] + (level - 1) * 0.2
        self.player.mp -= skill["cost"]
        self.player.deal_damage(target, multiplier)
        if target.hp == 0:
            self.player.receive_rewards(target.exp_reward, target.currency_reward)
            self.inventory.sync_level(self.player)
        if skill_name == "Break Shield":
            target.stats["defense"] = max(0, target.stats["defense"] - 5)
        self.skill_cooldowns[skill_name] = max(1, skill["cooldown"] - (level - 1) * 0.2)
        self.inventory._notify(f"Đã dùng {skill_name}.")

    def draw(self, screen):
        screen.fill(self.background_color)
        if self.background_image:
            screen.blit(self.background_image, (0, 0))
        
        for row_index, row in enumerate(self.map_data):
            for col_index, cell in enumerate(row):
                if cell not in (CELL_QUANTITY):
                    continue
                rect = (
                        col_index * TILE_SIZE - self.camera.x,
                        row_index * TILE_SIZE - self.camera.y,
                        TILE_SIZE,
                        TILE_SIZE
                    )
                image = self.tile_images.get(cell)
                if image:
                    screen.blit(image, rect[:5])
                else:
                    color = self.tile_config.get(cell, {}).get("color", (120, 120, 120) if cell == 1 else (200, 170, 0))
                    pygame.draw.rect(screen, color, rect)

        world_rect = pygame.Rect(
            -self.camera.x,
            -self.camera.y,
            self.map_width,
            self.map_height
        )

        pygame.draw.rect(
            screen,
            (100, 100, 100),
            world_rect,
            5
        )

        for wall in self.ground_tiles:
            pygame.draw.rect(
                screen,
                (0,255,0),
                (
                    wall.x - self.camera.x,
                    wall.y - self.camera.y,
                    wall.width,
                    wall.height
                ),
                1
            )
        for platform in self.platform_tiles:
            pygame.draw.rect(
                screen,
                (255,0,255),
                (
                    platform.x - self.camera.x,
                    platform.y - self.camera.y,
                    platform.width,
                    platform.height
                ),
                1
            )

        for zone in self.exit_zones:
            pygame.draw.rect(
                screen,
                (0, 255, 255),
                (
                    zone.rect.x - self.camera.x,
                    zone.rect.y - self.camera.y,
                    zone.rect.width,
                    zone.rect.height
                ),
                2
            )

        self.player.draw(screen, self.camera)
        for monster in self.monsters:
            if monster.hp > 0:
                monster.draw(screen, self.camera)
        self.draw_player_hud(screen)
        self.inventory.draw(screen, self.player)
        self.inventory.draw_hotbar(screen, self.skill_cooldowns)

    def draw_player_hud(self, screen):
        font = pygame.font.SysFont("segoeui", 16)
        small = pygame.font.SysFont("segoeui", 14)
        panel = pygame.Rect(12, 12, 250, 102 + 20 * min(4, len(self.player.effects)))
        background = pygame.Surface(panel.size, pygame.SRCALPHA)
        background.fill((18, 24, 32, 205))
        screen.blit(background, panel)
        pygame.draw.rect(screen, (190, 170, 130), panel, 1, border_radius=5)
        screen.blit(font.render(f"Lv. {self.player.level}", True, (255, 235, 190)), (panel.x + 10, panel.y + 7))
        for label, value, maximum, y, color in (
            ("HP", self.player.hp, self.player.max_hp, panel.y + 34, (190, 65, 65)),
            ("MP", self.player.mp, self.player.max_mp, panel.y + 58, (65, 115, 200)),
        ):
            screen.blit(small.render(f"{label} {value:.0f}/{maximum:.0f}", True, (245, 245, 245)), (panel.x + 10, y))
            bar = pygame.Rect(panel.x + 86, y + 3, 150, 12)
            pygame.draw.rect(screen, (55, 59, 67), bar, border_radius=4)
            fill = bar.copy()
            fill.width = round(bar.width * max(0, min(1, value / maximum))) if maximum else 0
            pygame.draw.rect(screen, color, fill, border_radius=4)
        for index, effect in enumerate(self.player.effects[:4]):
            y = panel.y + 82 + index * 20
            label = f"{effect['name']}  {max(0, effect['remaining']):.0f}s"
            screen.blit(small.render(label, True, (190, 235, 175)), (panel.x + 10, y))
