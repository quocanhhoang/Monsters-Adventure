# src/entities/player.py

import pygame
import os
import random
import copy

from src.entities.entity import Entity
from src.graphics.animation import Animation
from src.entities.player_classes import PLAYER_CLASSES

class Player(Entity):

    def __init__(self, x, y, stats=None, player_class="warrior"):

        super().__init__(x, y)

        self.player_class = player_class if player_class in PLAYER_CLASSES else "warrior"
        self.sprite_class = PLAYER_CLASSES[self.player_class]["sprite"]
        self.stats = {"attack": 10, "hp": 100, "mp": 50, "level": 1,
                      "defense": 0, "pierce_defense": 0, "dodge": 0,
                      "element_resistance": {"water": 0, "ice": 0, "fire": 0},
                      "all_element_resistance": 0, "ignore_element_resistance": 0,
                      "critical_rate": 0, "critical_damage": 1.5, "speed": 300,
                      "attack_element": "physical"}
        self.stats.update(copy.deepcopy(PLAYER_CLASSES[self.player_class]["stats"]))
        self.stats.update(copy.deepcopy(stats or {}))
        self.stats.setdefault("element_resistance", {})
        for element in ("water", "ice", "fire"):
            self.stats["element_resistance"].setdefault(element, 0)
        self.stats.setdefault("all_element_resistance", 0)
        self.hp = self.max_hp = self.stats["hp"]
        self.mp = self.max_mp = self.stats["mp"]
        self.level = self.stats["level"]
        self.experience = 0
        self.currency = 0
        self.equipment_bonus = {"attack": 0, "defense": 0, "critical_rate": 0}
        self.effects = []

        self.speed = self.stats["speed"]
        self.width = 24
        self.height = 32
        self.state = "idle"
        self.direction = "right"
        self.is_attacking = False
        self.velocity_x = 0 # tốc độ ngang
        self.velocity_y = 0 # tốc độ dọc
        self.jump_force = -700 # lực nhảy ban đầu
        self.gravity = 1800 # trọng lực kéo xuống
        self.ground_y = 250 # vị trí mặt đất (y-coordinate)
        self.is_grounded = False
        self.sprite_offset_x = -1
        self.sprite_offset_y = 3
        self.damage_dealt = False

        self.rect = pygame.Rect(
            self.x,
            self.y,
            self.width,
            self.height
        )

        # Tạo Attack Hitbox
        self.attack_rect = pygame.Rect(
            0,
            0,
            60,
            60
        )

        # Load hoạt ảnh cho các trạng thái và hướng khác nhau
        self.animations = {
            "idle": {
                "left": self.load_frames(
                    f"assets/sprites/players/{self.sprite_class}/idle/left"
                ),
                "right": self.load_frames(
                    f"assets/sprites/players/{self.sprite_class}/idle/right"
                )
            },

            "walk": {
                "left": self.load_frames(
                    f"assets/sprites/players/{self.sprite_class}/walk/left"
                ),
                "right": self.load_frames(
                    f"assets/sprites/players/{self.sprite_class}/walk/right"
                )
            },

            "attack": {
                "left": self.load_frames(
                    f"assets/sprites/players/{self.sprite_class}/attack/left"
                ),
                "right": self.load_frames(
                    f"assets/sprites/players/{self.sprite_class}/attack/right"
                )
            },

            "jump": {
                "left": self.load_frames(
                    f"assets/sprites/players/{self.sprite_class}/jump/left"
                ),
                "right": self.load_frames(
                    f"assets/sprites/players/{self.sprite_class}/jump/right"
                )
            },
        }

        # Khởi tạo Animation hiện tại với trạng thái "idle" và hướng "right"
        self.current_animation = Animation(
            self.animations[
                "idle"
            ][
                "right"
            ]
        )

    def take_damage(self, damage, element="physical"):
        if random.random() < self.stats["dodge"]:
            return 0
        resistance = self.stats.get("all_element_resistance", 0)
        if element != "physical":
            resistance += self.stats["element_resistance"].get(element, 0)
        final = max(0, damage - self.stats["defense"] - self.equipment_bonus["defense"] - self.effect_bonus("defense")) * max(0, 1 - resistance)
        self.hp = max(0, self.hp - final)
        return final

    def deal_damage(self, target, multiplier=1):
        damage = (self.stats["attack"] + self.equipment_bonus["attack"] + self.effect_bonus("attack")) * multiplier
        if random.random() < self.stats["critical_rate"] + self.equipment_bonus["critical_rate"]:
            damage *= self.stats["critical_damage"]
        resistance = target.stats.get("element_resistance", {}).get(self.stats["attack_element"], 0)
        damage *= max(0, 1 - max(0, resistance - self.stats["ignore_element_resistance"]))
        target.take_damage(damage, self.stats["pierce_defense"])

    def apply_effect(self, effect_id, name, duration, modifiers=None, source="system"):
        effect = next((entry for entry in self.effects if entry["id"] == effect_id), None)
        if effect:
            effect.update({"name": name, "remaining": duration, "modifiers": modifiers or {}, "source": source})
        else:
            self.effects.append({"id": effect_id, "name": name, "remaining": duration,
                                 "modifiers": modifiers or {}, "source": source})

    def update_effects(self, dt):
        for effect in self.effects:
            modifiers = effect.get("modifiers", {})
            self.hp = min(self.max_hp, self.hp + modifiers.get("hp_regen", 0) * dt)
            self.mp = min(self.max_mp, self.mp + modifiers.get("mp_regen", 0) * dt)
            effect["remaining"] -= dt
        self.effects = [effect for effect in self.effects if effect["remaining"] > 0]

    def effect_bonus(self, stat):
        return sum(effect.get("modifiers", {}).get(stat, 0) for effect in self.effects)

    def receive_rewards(self, experience, currency):
        self.experience += experience
        self.currency += currency
        while self.experience >= self.level * 100:
            self.experience -= self.level * 100
            self.level += 1

    def update(self, dt, ground_tiles, platform_tiles, map_width, map_height):

        keys = pygame.key.get_pressed()

        move_x = 0 # Tốc độ di chuyển theo trục x
        move_y = self.velocity_y * dt

        # Xử lý các phím di chuyển và tấn công
        if keys[pygame.K_SPACE] and not self.is_attacking:
            self.state = "attack"
            self.is_attacking = True
            self.damage_dealt = False
        if keys[pygame.K_a]:
            move_x -= self.speed * dt
            self.direction = "left"
        if keys[pygame.K_d]:
            move_x += self.speed * dt
            self.direction = "right"
        if keys[pygame.K_w] and self.is_grounded:
            self.velocity_y = self.jump_force
            self.is_grounded = False

        if not self.is_attacking:
            if not self.is_grounded:
                self.state = "jump"
            elif move_x != 0:
                self.state = "walk"
            else:
                self.state = "idle"

        self.is_grounded = False # Đặt lại trạng thái grounded trước khi kiểm tra va chạm với mặt đất
        self.velocity_y += self.gravity * dt # Cập nhật vận tốc theo trọng lực
        move_y += self.velocity_y * dt # Cập nhật vị trí theo vận tốc

        # Cập nhật Animation hiện tại dựa trên trạng thái và hướng
        frames = self.animations[
            self.state
        ][
            self.direction
        ]
        # Nếu Animation hiện tại khác với Animation mới, tạo một Animation mới
        if self.current_animation.frames != frames:
            if self.state == "attack":
                self.current_animation = Animation(
                    frames,
                    speed=0.08,
                    loop=False
                )
            else:
                self.current_animation = Animation(
                    frames,
                    speed=0.1,
                    loop=True
                )

        # Cập nhật vị trí của Attack Hitbox dựa trên hướng hiện tại
        if self.direction == "right":
            self.attack_rect.x = self.rect.right
            self.attack_rect.y = (
                self.rect.centery
                - self.attack_rect.height // 2
            )
        else:
            self.attack_rect.x = (
                self.rect.left
                - self.attack_rect.width
            )
            self.attack_rect.y = (
                self.rect.centery
                - self.attack_rect.height // 2
            )

        self.x += move_x
        self.rect.x = self.x
        for wall in ground_tiles:
            if self.rect.colliderect(wall):
                if move_x > 0:
                    self.rect.right = wall.left
                elif move_x < 0:
                    self.rect.left = wall.right
                self.x = self.rect.x

        old_bottom = self.rect.bottom
        self.y += move_y
        self.rect.y = self.y
        for wall in ground_tiles:
            if self.rect.colliderect(wall):
                if move_y > 0:
                    self.rect.bottom = wall.top
                    self.velocity_y = 0
                    self.is_grounded = True
                elif move_y < 0:
                    self.rect.top = wall.bottom
                    self.velocity_y = 0
                self.y = self.rect.y
        for platform in platform_tiles:
            if move_y > 0 and self.rect.colliderect(platform) and old_bottom <= platform.top and self.rect.bottom >= platform.top:
                    self.rect.bottom = platform.top
                    self.velocity_y = 0
                    self.is_grounded = True
                    self.y = self.rect.y

        # Left boundary
        if self.x < 0:
            self.x = 0
        # Right boundary
        if self.x > map_width - self.rect.width:
            self.x = (map_width - self.rect.width)
        # Top boundary
        if self.y < 0:
            self.y = 0
            self.velocity_y = 0
        # Bottom boundary
        if self.y > map_height - self.rect.height:
            self.y = (map_height - self.rect.height)
            self.velocity_y = 0
            self.is_grounded = True

        self.rect.x = self.x
        self.rect.y = self.y

        self.current_animation.update(dt)

        if (self.state == "attack" and self.current_animation.finished):
            self.is_attacking = False
            self.state = "idle"

    def draw(self, screen, camera):
        frame = self.current_animation.get_frame()
        screen.blit(
            frame,
            (
                self.rect.x - camera.x + self.sprite_offset_x,
                self.rect.y - camera.y + self.sprite_offset_y
            )
        )

        if self.state == "attack":
            pygame.draw.rect(
                screen,
                (255, 255, 0),
                (
                    self.attack_rect.x - camera.x,
                    self.attack_rect.y - camera.y,
                    self.attack_rect.width,
                    self.attack_rect.height
                ),
                2
            )
        pygame.draw.rect(
            screen,
            (255, 0, 0),
            (
                self.rect.x - camera.x,
                self.rect.y - camera.y,
                self.rect.width,
                self.rect.height
            ),
            2
        )

    def load_frames(self, folder):
        frames = []
        files = sorted(os.listdir(folder)) if os.path.isdir(folder) else []
        if not files and self.sprite_class != "swordsman":
            fallback = folder.replace(f"players/{self.sprite_class}/", "players/swordsman/")
            files = sorted(os.listdir(fallback)) if os.path.isdir(fallback) else []
            folder = fallback

        for file in files:
            image = pygame.image.load(
                os.path.join(folder, file)
            ).convert_alpha()

            frames.append(image)

        return frames
