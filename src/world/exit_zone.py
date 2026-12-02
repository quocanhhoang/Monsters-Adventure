import pygame

class ExitZone:

    def __init__(self, x, y, width, height, target_map, spawn_x, spawn_y):
        self.rect = pygame.Rect(x, y, width, height)
        self.target_map = target_map

        self.spawn_x = spawn_x
        self.spawn_y = spawn_y