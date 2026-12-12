from math import dist


class Mouse:
    def __init__(self, emit, gain=1.0, smooth=1.0):
        self.emit = emit
        self.gain, self.smooth = gain, smooth
        self.pos = None
        self.paused = True
        self.pressed = False
        self.pending = None
        self.fist = self.absent = self.scroll = None
        self.locked = False

    def release(self, t):
        if self.pressed:
            self.emit("soltar", self.pos, t)
        self.pressed = False
        self.pending = self.scroll = None

    def pause(self, t):
        self.release(t)
        self.paused = True
        self.pos = None

    def update(self, t, obs):
        if not obs.get("presente", True):
            if self.absent is None:
                self.absent = t
            self.pending = self.fist = self.scroll = None
            if t - self.absent >= 250:
                self.pause(t)
            return
        self.absent = None
        pose = obs["pose"]
        if pose == "punho":
            self.release(t)
            if self.fist is None:
                self.fist = t
            if t - self.fist >= 700 and not self.locked:
                if self.paused:
                    self.paused = False
                else:
                    self.pause(t)
                self.locked = True
            return
        self.locked = False
        self.fist = None
        if self.paused:
            return
        point = tuple(
            round(max(0, min(1, (obs[k] - 0.5) * self.gain + 0.5)) * limit)
            for k, limit in (("x", 1000), ("y", 600))
        )
        if pose == "dois" and not self.pressed:
            self.pending = None
            if self.scroll is None:
                self.scroll = point[1]
            steps = int((point[1] - self.scroll) / 24)
            if steps:
                self.emit("rolar", steps, t)
                self.scroll += 24 * steps
            return
        self.scroll = None
        if self.pos:
            point = tuple(
                round(old + (new - old) * self.smooth)
                for old, new in zip(self.pos, point)
            )
        self.pos = point
        pinch = obs.get("pinca", 1)
        if pinch <= 0.25 and not self.pressed and self.pending is None:
            self.pending = t, point
        if self.pending and t - self.pending[0] >= 350 and pinch < 0.4:
            self.emit("pressionar", self.pending[1], t)
            self.pressed = True
            self.pending = None
        if self.pressed or not self.pending:
            self.emit("mover", point, t)
        if pinch >= 0.4:
            if (
                self.pending
                and t - self.pending[0] < 350
                and dist(point, self.pending[1]) <= 12
            ):
                self.emit("clicar", self.pending[1], t)
            self.release(t)
