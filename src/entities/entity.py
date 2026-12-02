# src/entities/entity.py

class Entity:

    def __init__(self, x, y):

        self.x = x
        self.y = y

    def update(self, dt):
        pass

    def draw(self, screen, camera):
        pass