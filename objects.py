"""Игровые объекты: корабль, посылка, планета, астероид."""
import math
import random

import settings as S


class Sprite:
    """Базовый объект: картинка на холсте + координаты центра + радиус для столкновений."""

    def __init__(self, canvas, image, x, y, radius):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.radius = radius
        self.id = canvas.create_image(x, y, image=image)

    def move_to(self, x, y):
        self.x, self.y = x, y
        self.canvas.coords(self.id, x, y)

    def touches(self, other):
        return math.hypot(self.x - other.x, self.y - other.y) < self.radius + other.radius

    def set_image(self, image):
        self.canvas.itemconfig(self.id, image=image)

    def hide(self, hidden=True):
        self.canvas.itemconfig(self.id, state="hidden" if hidden else "normal")

    def delete(self):
        self.canvas.delete(self.id)


def random_point(margin=40):
    """Случайная точка на поле (не под верхней панелью)."""
    return (random.randint(margin, S.WIDTH - margin),
            random.randint(S.HUD_HEIGHT + margin, S.HEIGHT - margin))


class Ship(Sprite):
    def __init__(self, canvas, images):
        self.images = images
        super().__init__(canvas, images["ship"], S.WIDTH // 2, S.HEIGHT - 60, 20)
        self.has_cargo = False
        self.invulnerable = 0

    def step(self, keys):
        dx = dy = 0
        if "Left" in keys:
            dx -= S.SHIP_SPEED
        if "Right" in keys:
            dx += S.SHIP_SPEED
        if "Up" in keys:
            dy -= S.SHIP_SPEED
        if "Down" in keys:
            dy += S.SHIP_SPEED
        # не даём вылететь за границы поля
        x = min(max(self.x + dx, 25), S.WIDTH - 25)
        y = min(max(self.y + dy, S.HUD_HEIGHT + 25), S.HEIGHT - 25)
        self.move_to(x, y)

        # мигание во время неуязвимости
        if self.invulnerable > 0:
            self.invulnerable -= 1
            self.hide(self.invulnerable % 10 < 5 and self.invulnerable > 0)

    def take_cargo(self):
        self.has_cargo = True
        self.set_image(self.images["ship_cargo"])

    def drop_cargo(self):
        self.has_cargo = False
        self.set_image(self.images["ship"])


class Asteroid(Sprite):
    def __init__(self, canvas, image, speed, avoid):
        # появляемся подальше от корабля, чтобы не ударить его сразу
        while True:
            x, y = random_point()
            if math.hypot(x - avoid.x, y - avoid.y) > 150:
                break
        super().__init__(canvas, image, x, y, 18)
        angle = random.uniform(0, 2 * math.pi)
        self.vx = speed * math.cos(angle)
        self.vy = speed * math.sin(angle)

    def step(self):
        x, y = self.x + self.vx, self.y + self.vy
        # отскок от стенок
        if x < 20 or x > S.WIDTH - 20:
            self.vx = -self.vx
        if y < S.HUD_HEIGHT + 20 or y > S.HEIGHT - 20:
            self.vy = -self.vy
        self.move_to(self.x + self.vx, self.y + self.vy)

    def speed_up(self, factor):
        self.vx *= factor
        self.vy *= factor
