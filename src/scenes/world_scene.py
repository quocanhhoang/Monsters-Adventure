# src/scenes/world_scene.py

from src.scenes.base_scene import BaseScene
from src.entities.player import Player
from src.core.camera import Camera
from src.core.settings import (
    WORLD_WIDTH, WORLD_HEIGHT,
    TILE_SIZE
    )
from src.entities.monster import Monster
from src.world.map_loader import MapLoader
from src.world.exit_zone import ExitZone
from src.core.save_manager import SaveManager
from src.world.map_data import MAP_DATA

import pygame

class WorldScene(BaseScene):
    def load_map(self, map_name):
        config = MAP_DATA[map_name]
        path = config["file"]
        self.tile_config = config.get("tiles", {})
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

                    self.ground_tiles.append(
                        rect
                    )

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

        if map_name == "villageMap":
            self.exit_zones.append(ExitZone(5, 507, 10, 100, "forestMap", 3790, 1032))
        elif map_name == "forestMap":
            self.exit_zones.append(ExitZone(3823, 988, 10, 100, "villageMap", 12, 567))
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
            MAP_DATA[self.current_map].get("player_stats")
        )

        self.player.rect.x = self.player.x
        self.player.rect.y = self.player.y
        self.player.hp = save_data.get("hp", self.player.hp)
        self.player.mp = save_data.get("mp", self.player.mp)
        self.player.level = save_data.get("level", self.player.level)
        self.player.experience = save_data.get("experience", 0)
        self.player.currency = save_data.get("currency", 0)


    def update(self, dt):
        self.player.update(dt, self.ground_tiles, self.platform_tiles, self.map_width, self.map_height)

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
            "hp": self.player.hp, "mp": self.player.mp, "level": self.player.level,
            "experience": self.player.experience, "currency": self.player.currency
        })

    def draw(self, screen):
        screen.fill((35, 35, 35))
        
        for row_index, row in enumerate(self.map_data):
            for col_index, cell in enumerate(row):
                if cell not in (1, 2):
                    continue
                rect = (
                        col_index * TILE_SIZE - self.camera.x,
                        row_index * TILE_SIZE - self.camera.y,
                        TILE_SIZE,
                        TILE_SIZE
                    )
                image = self.tile_images.get(cell)
                if image:
                    screen.blit(image, rect[:2])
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
