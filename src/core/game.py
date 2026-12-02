# src/core/game.py

import pygame
import os
import sys

from src.core.settings import *
from src.scenes.world_scene import WorldScene
from src.core.save_manager import SaveManager

class Game:

    def __init__(self):

        pygame.init()

        self.screen = pygame.display.set_mode(
            (WIDTH, HEIGHT)
        )

        pygame.display.set_caption(TITLE)

        self.clock = pygame.time.Clock()

        self.running = True

        self.scene = WorldScene()

    def run(self):

        while self.running:

            dt = self.clock.tick(FPS) / 1000

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    self.running = False
                    SaveManager.save(self.current_map, self.player.x, self.player.y)

            self.scene.update(dt)

            self.scene.draw(self.screen)

            pygame.display.flip()

        pygame.quit()