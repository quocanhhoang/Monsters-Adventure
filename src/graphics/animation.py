class Animation:
    def __init__(self, frames, speed=0.1, loop=True):
        self.frames = frames
        self.speed = speed
        self.frame_index = 0
        self.timer = 0
        self.loop = loop
        self.finished = False
    def update(self, dt):
        if self.finished:
            return

        self.timer += dt

        if self.timer >= self.speed:
            self.timer = 0
            self.frame_index += 1

            if self.frame_index >= len(self.frames):
                if self.loop:
                    self.frame_index = 0
                else:
                    self.frame_index = len(self.frames) - 1
                    self.finished = True

    def get_frame(self):
        return self.frames[
            self.frame_index
        ]