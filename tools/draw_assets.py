"""Рисует всю графику игры в папку img/ с помощью Pillow.

Запуск (один раз, если хочется перерисовать картинки):
    python tools/draw_assets.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "img")
os.makedirs(IMG, exist_ok=True)


def save(img, name):
    img.save(os.path.join(IMG, name))
    print("saved", name)


def background(w=640, h=520):
    random.seed(7)
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    # вертикальный градиент: тёмно-синий -> фиолетовый
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=(int(10 + 40 * t), int(12 + 8 * t), int(40 + 50 * t)))
    # туманность
    neb = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    nd = ImageDraw.Draw(neb)
    for _ in range(6):
        x, y, r = random.randint(0, w), random.randint(0, h), random.randint(80, 170)
        nd.ellipse([x - r, y - r, x + r, y + r], fill=(120, 60, 180, 40))
    neb = neb.filter(ImageFilter.GaussianBlur(40))
    img.paste(neb, (0, 0), neb)
    d = ImageDraw.Draw(img)
    # звёзды
    for _ in range(160):
        x, y = random.randint(0, w), random.randint(0, h)
        b = random.randint(150, 255)
        s = random.choice([0, 0, 0, 1])
        d.ellipse([x - s, y - s, x + s, y + s], fill=(b, b, 255))
    save(img, "background.png")


def ship(cargo=False):
    s = 56
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # пламя двигателя
    d.polygon([(22, 44), (34, 44), (28, 55)], fill=(255, 150, 40))
    d.polygon([(25, 44), (31, 44), (28, 51)], fill=(255, 240, 120))
    # крылья
    d.polygon([(28, 18), (6, 46), (20, 42)], fill=(200, 60, 80))
    d.polygon([(28, 18), (50, 46), (36, 42)], fill=(200, 60, 80))
    # корпус
    d.polygon([(28, 2), (38, 30), (36, 45), (20, 45), (18, 30)], fill=(225, 230, 240))
    d.line([(28, 4), (28, 44)], fill=(170, 175, 190), width=1)
    # кабина
    d.ellipse([23, 14, 33, 26], fill=(80, 200, 255), outline=(30, 90, 140))
    if cargo:
        d.rectangle([21, 31, 35, 42], fill=(240, 180, 60), outline=(120, 70, 20))
        d.line([(28, 31), (28, 42)], fill=(120, 70, 20))
    save(img, "ship_cargo.png" if cargo else "ship.png")


def parcel():
    s = 36
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, s - 1, s - 1], fill=(255, 220, 90, 60))
    d.rectangle([7, 9, 29, 28], fill=(240, 180, 60), outline=(120, 70, 20), width=2)
    d.line([(18, 9), (18, 28)], fill=(120, 70, 20), width=2)
    d.line([(7, 16), (29, 16)], fill=(120, 70, 20), width=2)
    save(img, "parcel.png")


def planet(name, base, ring):
    s = 70
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([10, 10, 60, 60], fill=base)
    # полосы
    dark = tuple(max(0, c - 50) for c in base)
    d.arc([10, 10, 60, 60], 200, 340, fill=dark, width=6)
    d.ellipse([18, 16, 30, 26], fill=tuple(min(255, c + 60) for c in base))
    if ring:
        d.arc([0, 26, 70, 46], 0, 180, fill=ring, width=3)
    save(img, name)


def asteroid():
    random.seed(3)
    s = 48
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = []
    for i in range(11):
        a = 2 * math.pi * i / 11
        r = random.randint(17, 22)
        pts.append((24 + r * math.cos(a), 24 + r * math.sin(a)))
    d.polygon(pts, fill=(130, 110, 95), outline=(80, 65, 55))
    for x, y, r in [(18, 18, 5), (30, 28, 4), (20, 32, 3)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(95, 80, 68))
    save(img, "asteroid.png")


def shield():
    s = 26
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(13, 1), (24, 5), (22, 16), (13, 25), (4, 16), (2, 5)],
              fill=(80, 220, 255), outline=(20, 100, 160))
    d.line([(13, 4), (13, 22)], fill=(200, 250, 255), width=2)
    save(img, "shield.png")


def icon():
    img = Image.open(os.path.join(IMG, "ship.png")).resize((64, 64))
    save(img, "icon.png")


if __name__ == "__main__":
    background()
    ship(False)
    ship(True)
    parcel()
    planet("planet_green.png", (70, 180, 110), None)
    planet("planet_orange.png", (230, 130, 60), (240, 210, 150))
    planet("planet_blue.png", (70, 120, 230), (180, 210, 255))
    asteroid()
    shield()
    icon()
