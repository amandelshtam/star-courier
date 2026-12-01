"""Игровой движок: состояния игры, игровой цикл, логика доставки и столкновений."""
import math
import os
import random
import tkinter as tk

import settings as S
from objects import Asteroid, Ship, Sprite, random_point

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "img")

PLANET_NAMES = {
    "planet_green.png": ("зелёная", "#5fd38a"),
    "planet_orange.png": ("оранжевая", "#ff9a4d"),
    "planet_blue.png": ("синяя", "#6fa0ff"),
}


def load_images():
    names = ["background", "ship", "ship_cargo", "parcel", "asteroid", "shield"]
    images = {n: tk.PhotoImage(file=os.path.join(IMG_DIR, n + ".png")) for n in names}
    for p in S.PLANETS:
        images[p] = tk.PhotoImage(file=os.path.join(IMG_DIR, p))
    return images


def load_record():
    try:
        with open(os.path.join(BASE_DIR, S.RECORD_FILE), encoding="utf-8") as f:
            return int(f.read().strip() or 0)
    except (FileNotFoundError, ValueError):
        return 0


def save_record(value):
    with open(os.path.join(BASE_DIR, S.RECORD_FILE), "w", encoding="utf-8") as f:
        f.write(str(value))


class Game:
    """Состояния: menu -> play <-> pause -> over -> play ..."""

    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, width=S.WIDTH, height=S.HEIGHT, highlightthickness=0)
        self.canvas.pack()
        self.images = load_images()
        self.record = load_record()
        self.keys = set()
        self.state = "menu"

        root.bind("<KeyPress>", self.on_key_down)
        root.bind("<KeyRelease>", self.on_key_up)

        self.show_menu()
        self.loop()

    # ---------- управление ----------
    def on_key_down(self, event):
        key = event.keysym
        self.keys.add(key)
        if key in ("space", "Return") and self.state in ("menu", "over"):
            self.start()
        elif key.lower() in ("p", "з") and self.state in ("play", "pause"):
            self.toggle_pause()
        elif key == "Escape":
            self.root.destroy()

    def on_key_up(self, event):
        self.keys.discard(event.keysym)

    # ---------- экраны ----------
    def draw_background(self):
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.images["background"], anchor="nw")

    def show_menu(self):
        self.draw_background()
        c = self.canvas
        c.create_image(S.WIDTH // 2, 120, image=self.images["ship_cargo"])
        c.create_text(S.WIDTH // 2, 185, text="ЗВЁЗДНЫЙ КУРЬЕР", fill="white",
                      font=("Arial", 34, "bold"))
        rules = (
            "Ты — курьер на краю галактики.\n\n"
            "1. Подбери посылку 📦\n"
            "2. Отвези её на планету, которая подсвечена кольцом\n"
            "3. Уворачивайся от астероидов — у тебя 3 щита\n"
            "4. Каждая доставка: очки и +5 секунд\n"
            "5. Каждые 3 доставки — новый уровень, астероидов больше\n\n"
            "Стрелки — полёт,  P — пауза,  Esc — выход"
        )
        c.create_text(S.WIDTH // 2, 330, text=rules, fill="#dfe6ff",
                      font=("Arial", 14), justify="center")
        c.create_text(S.WIDTH // 2, 470, text="Нажми ПРОБЕЛ, чтобы начать",
                      fill="#ffd166", font=("Arial", 18, "bold"), tags="blink")
        c.create_text(S.WIDTH // 2, 500, text=f"Рекорд: {self.record}",
                      fill="#9fb3ff", font=("Arial", 12))

    def show_game_over(self, reason):
        self.state = "over"
        new_record = self.score > self.record
        if new_record:
            self.record = self.score
            save_record(self.record)
        c = self.canvas
        c.create_rectangle(110, 150, S.WIDTH - 110, 380, fill="#0d1030",
                           outline="#ffd166", width=3)
        c.create_text(S.WIDTH // 2, 190, text="КОНЕЦ СМЕНЫ", fill="white",
                      font=("Arial", 28, "bold"))
        c.create_text(S.WIDTH // 2, 230, text=reason, fill="#ff8080", font=("Arial", 14))
        c.create_text(S.WIDTH // 2, 275,
                      text=f"Доставлено посылок: {self.deliveries}\nОчки: {self.score}",
                      fill="#dfe6ff", font=("Arial", 16), justify="center")
        c.create_text(S.WIDTH // 2, 320,
                      text="🏆 Новый рекорд!" if new_record else f"Рекорд: {self.record}",
                      fill="#ffd166", font=("Arial", 15, "bold"))
        c.create_text(S.WIDTH // 2, 355, text="ПРОБЕЛ — ещё раз", fill="#9fb3ff",
                      font=("Arial", 13), tags="blink")

    def toggle_pause(self):
        if self.state == "play":
            self.state = "pause"
            self.canvas.create_text(S.WIDTH // 2, S.HEIGHT // 2, text="ПАУЗА",
                                    fill="white", font=("Arial", 36, "bold"), tags="pause")
        else:
            self.state = "play"
            self.canvas.delete("pause")

    # ---------- старт и уровни ----------
    def start(self):
        self.draw_background()
        self.score = 0
        self.level = 1
        self.deliveries = 0
        self.shields = S.START_SHIELDS
        self.time_left = float(S.START_TIME)
        self.asteroid_speed = S.ASTEROID_START_SPEED
        self.frame = 0

        self.planets = []
        self.place_planets()
        self.ship = Ship(self.canvas, self.images)
        self.asteroids = [Asteroid(self.canvas, self.images["asteroid"],
                                   self.asteroid_speed, self.ship)
                          for _ in range(S.ASTEROID_START_COUNT)]
        self.parcel = None
        self.target = None
        self.spawn_parcel()
        self.canvas.tag_raise(self.ship.id)
        self.state = "play"

    def place_planets(self):
        """Ставим три планеты так, чтобы они не налезали друг на друга."""
        for p in self.planets:
            p.delete()
        self.planets = []
        for name in S.PLANETS:
            for _ in range(200):
                x, y = random_point(60)
                if all(math.hypot(x - p.x, y - p.y) > 160 for p in self.planets):
                    break
            planet = Sprite(self.canvas, self.images[name], x, y, 28)
            planet.name = name
            self.planets.append(planet)

    def far_point(self, min_dist=110):
        """Случайная точка подальше от планет и от корабля."""
        others = self.planets + ([self.ship] if hasattr(self, "ship") else [])
        for _ in range(300):
            x, y = random_point()
            if all(math.hypot(x - o.x, y - o.y) > min_dist for o in others):
                return x, y
        return random_point()

    def spawn_parcel(self):
        x, y = self.far_point()
        self.parcel = Sprite(self.canvas, self.images["parcel"], x, y, 16)
        # куда нужно отвезти эту посылку — любая планета, кроме прошлой
        choices = [p for p in self.planets if p is not self.target] or self.planets
        self.target = random.choice(choices)

    def level_up(self):
        self.level += 1
        self.asteroid_speed += S.ASTEROID_SPEED_STEP
        for a in self.asteroids:
            a.speed_up(self.asteroid_speed / (self.asteroid_speed - S.ASTEROID_SPEED_STEP))
        self.asteroids.append(Asteroid(self.canvas, self.images["asteroid"],
                                       self.asteroid_speed, self.ship))
        self.flash(f"УРОВЕНЬ {self.level}!", "#ffd166")

    def flash(self, text, color):
        """Короткая надпись по центру экрана."""
        tag = "flash"
        self.canvas.delete(tag)
        self.canvas.create_text(S.WIDTH // 2, S.HEIGHT // 2 - 40, text=text, fill=color,
                                font=("Arial", 26, "bold"), tags=tag)
        self.root.after(900, lambda: self.canvas.delete(tag))

    # ---------- игровая логика за один кадр ----------
    def update(self):
        self.frame += 1
        self.time_left -= S.FPS_DELAY / 1000
        if self.time_left <= 0:
            self.time_left = 0
            self.draw_hud()
            self.show_game_over("Закончилось топливо ⛽")
            return

        self.ship.step(self.keys)
        for a in self.asteroids:
            a.step()

        # 1) подобрали посылку
        if self.parcel and not self.ship.has_cargo and self.ship.touches(self.parcel):
            self.parcel.delete()
            self.parcel = None
            self.ship.take_cargo()

        # 2) доставили на нужную планету
        if self.ship.has_cargo and self.ship.touches(self.target):
            self.ship.drop_cargo()
            self.deliveries += 1
            bonus = 10 * self.level + int(self.time_left) // 10
            self.score += bonus
            self.time_left += S.TIME_BONUS
            self.flash(f"+{bonus} очков, +{S.TIME_BONUS} сек", "#7dffa8")
            if self.deliveries % S.DELIVERIES_PER_LEVEL == 0:
                self.level_up()
            self.spawn_parcel()

        # 3) столкновение с астероидом
        if self.ship.invulnerable == 0:
            for a in self.asteroids:
                if self.ship.touches(a):
                    self.shields -= 1
                    self.ship.invulnerable = S.INVULNERABLE_FRAMES
                    if self.shields <= 0:
                        self.ship.hide(False)
                        self.draw_hud()
                        self.show_game_over("Корабль разбит астероидом ☄️")
                        return
                    self.flash("Удар! −1 щит", "#ff8080")
                    break

        self.draw_target_ring()
        self.draw_hud()
        self.canvas.tag_raise(self.ship.id)
        self.canvas.tag_raise("flash")

    def draw_target_ring(self):
        self.canvas.delete("ring")
        if not self.ship.has_cargo:
            return
        t = self.target
        r = 38 + 4 * math.sin(self.frame / 6)  # пульсирующее кольцо
        color = PLANET_NAMES[t.name][1]
        self.canvas.create_oval(t.x - r, t.y - r, t.x + r, t.y + r, outline=color,
                                width=3, dash=(6, 4), tags="ring")
        # стрелка от корабля к цели
        dx, dy = t.x - self.ship.x, t.y - self.ship.y
        dist = math.hypot(dx, dy) or 1
        if dist > 90:
            sx, sy = self.ship.x + dx / dist * 34, self.ship.y + dy / dist * 34
            ex, ey = self.ship.x + dx / dist * 54, self.ship.y + dy / dist * 54
            self.canvas.create_line(sx, sy, ex, ey, fill=color, width=3,
                                    arrow="last", tags="ring")

    def draw_hud(self):
        c = self.canvas
        c.delete("hud")
        c.create_rectangle(0, 0, S.WIDTH, S.HUD_HEIGHT, fill="#0a0c24", outline="#3a3f7a",
                           tags="hud")
        c.create_text(12, 20, anchor="w", text=f"Очки: {self.score}", fill="white",
                      font=("Arial", 14, "bold"), tags="hud")
        c.create_text(130, 20, anchor="w", text=f"Уровень: {self.level}", fill="#ffd166",
                      font=("Arial", 14, "bold"), tags="hud")
        time_color = "#ff8080" if self.time_left < 10 else "#7dffa8"
        c.create_text(255, 20, anchor="w", text=f"⛽ {int(self.time_left)} c",
                      fill=time_color, font=("Arial", 14, "bold"), tags="hud")
        for i in range(self.shields):
            c.create_image(340 + i * 24, 20, image=self.images["shield"], tags="hud")
        if self.ship.has_cargo:
            name, color = PLANET_NAMES[self.target.name]
            task = f"Цель: {name} планета"
        else:
            task, color = "Цель: посылка", "#ffd166"
        c.create_text(S.WIDTH - 12, 20, anchor="e", text=task, fill=color,
                      font=("Arial", 12, "bold"), tags="hud")

    # ---------- главный цикл ----------
    def loop(self):
        if self.state == "play":
            self.update()
        elif self.state in ("menu", "over"):
            # мигающая подсказка
            visible = (self.root.tk.call("clock", "milliseconds") // 500) % 2 == 0
            self.canvas.itemconfig("blink", state="normal" if visible else "hidden")
        self.root.after(S.FPS_DELAY, self.loop)
