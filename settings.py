"""Все настройки игры в одном месте — их удобно менять."""

TITLE = "Звёздный курьер"

WIDTH = 640
HEIGHT = 520
HUD_HEIGHT = 40          # высота верхней панели со счётом

FPS_DELAY = 20           # мс между кадрами (~50 кадров в секунду)

SHIP_SPEED = 5           # пикселей за кадр
START_SHIELDS = 3        # сколько ударов выдержит корабль
INVULNERABLE_FRAMES = 60 # сколько кадров корабль неуязвим после удара

START_TIME = 60          # секунд на старте
TIME_BONUS = 5           # секунд за доставку
DELIVERIES_PER_LEVEL = 3 # доставок до следующего уровня

ASTEROID_START_COUNT = 2
ASTEROID_START_SPEED = 2.0
ASTEROID_SPEED_STEP = 0.4  # насколько быстрее становятся астероиды с уровнем

RECORD_FILE = "record.txt"

PLANETS = ["planet_green.png", "planet_orange.png", "planet_blue.png"]
