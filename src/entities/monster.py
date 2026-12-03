import os
import pygame

from src.entities.entity import Entity


class Monster(Entity):
    def __init__(self, x, y, stats=None, patrol_area=None, aggro_range=220,
                 attack_range=42, attack_cooldown=1.0, exp_reward=10,
                 currency_reward=2, sprite_path=None, debug=False):
        super().__init__(x, y)
        self.stats = {"attack": 8, "hp": 100, "defense": 0,
                      "damage_element": "physical", "element_resistance": {}, "speed": 90}
        self.stats.update(stats or {})
        self.hp = self.max_hp = self.stats["hp"]
        self.width = self.height = 50
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.home = pygame.Vector2(x, y)
        self.patrol_area = patrol_area or (x - 120, y - 120, x + 120, y + 120)
        self.aggro_range = aggro_range
        self.attack_range = attack_range
        self.attack_cooldown = attack_cooldown
        self.attack_timer = 0
        self.exp_reward = exp_reward
        self.currency_reward = currency_reward
        self.debug = debug
        self.sprite = pygame.image.load(sprite_path).convert_alpha() if sprite_path and os.path.isfile(sprite_path) else None

    def update(self, dt, player=None, obstacles=()):
        self.attack_timer = max(0, self.attack_timer - dt)
        if player is None or self.hp <= 0:
            return False
        delta = pygame.Vector2(player.rect.center) - pygame.Vector2(self.rect.center)
        dist = delta.length()
        left, top, right, bottom = self.patrol_area
        player_in_area = left <= player.rect.centerx <= right and top <= player.rect.centery <= bottom
        if player_in_area and dist <= self.attack_range:
            if self.attack_timer == 0:
                player.take_damage(self.stats["attack"], self.stats["damage_element"])
                self.attack_timer = self.attack_cooldown
            return False
        if dist > self.aggro_range or not player_in_area:
            target = self.home
            if pygame.Vector2(self.rect.center).distance_to(target) < 3:
                return False
        else:
            target = pygame.Vector2(player.rect.center)
        target.x = max(left + self.width / 2, min(right - self.width / 2, target.x))
        target.y = max(top + self.height / 2, min(bottom - self.height / 2, target.y))
        direction = target - pygame.Vector2(self.rect.center)
        if direction.length_squared() == 0:
            return False
        old = self.rect.copy()
        step = direction.normalize() * self.stats["speed"] * dt
        self.rect.x += round(step.x)
        if any(self.rect.colliderect(rect) for rect in obstacles):
            self.rect.x = old.x
        self.rect.y += round(step.y)
        if any(self.rect.colliderect(rect) for rect in obstacles):
            self.rect.y = old.y
        self.x, self.y = self.rect.topleft
        return False

    def draw(self, screen, camera):
        dest = (self.rect.x - camera.x, self.rect.y - camera.y)
        if self.sprite:
            screen.blit(pygame.transform.scale(self.sprite, self.rect.size), dest)
        else:
            pygame.draw.rect(screen, (0, 0, 255), (*dest, self.width, self.height))
        pygame.draw.rect(screen, (255, 0, 0), (dest[0], dest[1] - 10, self.width * max(0, self.hp) / self.max_hp, 5))
        if self.debug:
            pygame.draw.rect(screen, (255, 180, 0), (self.patrol_area[0] - camera.x, self.patrol_area[1] - camera.y,
                             self.patrol_area[2] - self.patrol_area[0], self.patrol_area[3] - self.patrol_area[1]), 1)
            pygame.draw.circle(screen, (255, 0, 0), (self.rect.centerx-camera.x, self.rect.centery-camera.y), self.aggro_range, 1)

    def take_damage(self, damage, pierce_defense=0):
        self.hp = max(0, self.hp - max(0, damage - max(0, self.stats["defense"] - pierce_defense)))
