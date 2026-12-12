from math import dist
from .replay import Timeline
from .gestos import Mouse
from .calibracao import map_point
from .visual import INK, MUTED, WHITE, TEAL, BLUE, MINT, LINE, frame, text, box, cursor


class Desk(Timeline):
    def __init__(self, source=None, profile=None, gain=1, smooth=1, live=False):
        self.profile = profile
        self.gain, self.smooth = gain, smooth
        self.live = live
        self.system = None
        super().__init__(source)

    def reset(self):
        self.mouse = Mouse(self.action, self.gain, self.smooth)
        self.t = 0
        self.card = (500, 300)
        self.held = False
        self.clicks = self.drags = self.steps = 0
        self.log = []

    def observe(self, t, obs):
        self.t = t
        self.mouse.update(t, map_point(obs, self.profile) if self.profile else obs)

    def action(self, name, value, t):
        if name != "mover":
            self.log.append({"evento": name, "valor": value, "t_ms": t})
        if name == "clicar":
            self.clicks += 1
        elif name == "pressionar":
            self.held = dist(value, self.card) < 85
        elif name == "mover" and self.held:
            self.card = value
        elif name == "soltar" and self.held:
            self.drags += 1
            self.held = False
        elif name == "rolar":
            self.steps += value
        if self.live:
            self.dispatch(name, value)

    def dispatch(self, name, value):
        if self.system is None:
            import pyautogui

            self.system = pyautogui
        gui = self.system
        if name == "rolar":
            gui.scroll(-value, _pause=False)
        elif name == "soltar":
            gui.mouseUp(_pause=False)
        else:
            w, h = gui.size()
            x, y = value
            handler = {
                "mover": gui.moveTo,
                "pressionar": gui.mouseDown,
                "clicar": gui.click,
            }
            handler(
                round(x * (w - 5) / 1000) + 2,
                round(y * (h - 5) / 600) + 2,
                _pause=False,
            )

    def stop(self):
        self.mouse.pause(self.t)

    def summary(self):
        return {
            "cliques": self.clicks,
            "arrastos": self.drags,
            "passos": self.steps,
            "cartao": list(self.card),
            "pausado": self.mouse.paused,
            "pressionado": self.mouse.pressed,
        }

    def hint(self):
        return "Punho por 0,7 s: ativar / pausar     •     Pinça curta: clique     •     Pinça longa: arrastar     •     Dois dedos: rolar"

    def controls(self):
        return [("Pausar", self.stop)]

    @staticmethod
    def coords(point):
        return round(50 + point[0] * 1.02), round(169 + point[1] * 0.78)

    def render(self):
        paused = self.mouse.paused
        img, d = frame(
            "AirMouse",
            "Mesa de testes",
            "Pausado" if paused else "Controle ativo",
            not paused,
        )
        text(d, 35, 104, "Leve o cartão até o destino", 26, bold=True)
        text(
            d,
            650,
            110,
            f"Cliques   {self.clicks}      Arrastos   {self.drags}      Rolagem   {self.steps}",
            18,
            MUTED,
        )
        box(d, (30, 150, 1090, 665), WHITE, edge=LINE)
        for x in range(60, 1060, 32):
            for y in range(180, 650, 32):
                d.ellipse((x, y, x + 3, y + 3), fill=LINE)
        x, y = self.coords((800, 450))
        box(d, (x - 100, y - 69, x + 100, y + 69), MINT, 18, TEAL)
        text(d, x, y, "Destino B", 23, TEAL, True, "mm")
        x, y = self.coords(self.card)
        box(d, (x - 84, y - 52, x + 84, y + 52), BLUE if not self.held else TEAL)
        text(d, x, y - 20, "Cartão A", 24, WHITE, True, "mm")
        label = (
            "Em movimento"
            if self.held
            else "Entregue"
            if self.drags
            else "Selecionado"
            if self.clicks
            else "Disponível"
        )
        text(d, x, y + 17, label, 16, WHITE, False, "mm")
        box(d, (1038, 194, 1056, 610), LINE, 9)
        pos = 200 + max(0, min(300, self.steps * 48))
        box(d, (1040, pos, 1054, pos + 100), INK, 7)
        if self.mouse.pos:
            cursor(d, *self.coords(self.mouse.pos), self.mouse.pressed)
        return img
