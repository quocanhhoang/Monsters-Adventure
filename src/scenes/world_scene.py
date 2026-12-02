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

import pygame

class WorldScene(BaseScene):
    def load_map(self, map_name):
        path = {
            "villageMap": "data/villageMap.txt",
            "forestMap": "data/forestMap.txt",
            "barrenMap": "data/barrenMap.txt"
        }[map_name]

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

    def __init__(self):
        self.camera = Camera()

        self.monsters = Monster(1500, 1000)

        save_data = SaveManager.load()

        self.current_map = save_data["current_map"] # Bản đồ hiện tại
        self.load_map(self.current_map) # Tải bản đồ ban đầu

        self.player = Player(
            save_data["x"],
            save_data["y"]
        )

        self.player.rect.x = self.player.x
        self.player.rect.y = self.player.y

        for row_index, row in enumerate(self.map_data):
            for col_index, cell in enumerate(row):
                if cell == 1:
                    ground_rect = pygame.Rect(
                        col_index * TILE_SIZE,
                        row_index * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )
                    self.ground_tiles.append(ground_rect)

                elif cell == 2:
                    platform_rect = pygame.Rect(
                        col_index * TILE_SIZE,
                        row_index * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )
                    self.platform_tiles.append(platform_rect)

    def update(self, dt):
        self.player.update(dt, self.ground_tiles, self.platform_tiles, self.map_width, self.map_height)

        if self.player.is_attacking and not self.player.damage_dealt:
            if self.player.attack_rect.colliderect(self.monsters.rect):
                self.monsters.take_damage(10)
                self.player.damage_dealt = True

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

        SaveManager.save(self.current_map, self.player.x, self.player.y)

        self.camera.update(self.player, self.map_width, self.map_height)
        self.monsters.update(dt)

    def draw(self, screen):
        screen.fill((35, 35, 35))
        
        for row_index, row in enumerate(self.map_data):
            for col_index, cell in enumerate(row):
                if cell == 1:
                    color = (120, 120, 120)
                elif cell == 2:
                    color = (200, 170, 0)
                else:
                    continue
                pygame.draw.rect(
                    screen,
                    color,
                    (
                        col_index * TILE_SIZE - self.camera.x,
                        row_index * TILE_SIZE - self.camera.y,
                        TILE_SIZE,
                        TILE_SIZE
                    )
                )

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
        self.monsters.draw(screen, self.camera)