# src/core/game.py

import pygame
from src.core.settings import *
from src.scenes.world_scene import WorldScene
from src.scenes.class_selection_scene import ClassSelectionScene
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

        save_data = SaveManager.load()
        self.scene = ClassSelectionScene(save_data) if "player_class" not in save_data else WorldScene()

    def run(self):

        while self.running:

            dt = self.clock.tick(FPS) / 1000

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    self.running = False
                    if hasattr(self.scene, "save"):
                        self.scene.save()
                else:
                    self.scene.handle_event(event)
                    if getattr(self.scene, "started", False):
                        self.scene = WorldScene()

            self.scene.update(dt)

            self.scene.draw(self.screen)

            pygame.display.flip()

        pygame.quit()
