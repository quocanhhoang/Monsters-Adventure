from src.entities.entity import Entity

import pygame

class Monster(Entity):
    def __init__(self, x, y):

        super().__init__(x, y)

        self.width = 50
        self.height = 50
        self.hp = 100
        self.max_hp = 100

        self.rect = pygame.Rect(
            self.x,
            self.y,
            self.width,
            self.height
        )

    def update(self, dt):
        self.rect.x = self.x
        self.rect.y = self.y

    def draw(self, screen, camera):
        pygame.draw.rect(
            screen,
            (0, 0, 255),
            (
                self.x - camera.x,
                self.y - camera.y,
                self.width,
                self.height
            )
        )

        hp_width = (self.rect.width * self.hp / self.max_hp)

        pygame.draw.rect(
            screen,
            (255, 0, 0),
            (
                self.rect.x - camera.x,
                self.rect.y - camera.y - 10,
                hp_width,
                5
            )
        )

    def take_damage(self, damage):
        self.hp -= damage

        if self.hp < 0:
            self.hp = 0
