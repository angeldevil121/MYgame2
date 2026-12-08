# -*- coding: utf-8 -*-
"""
Сюжетный 2D-файтинг: Python 3 + Kivy (Pydroid 3, горизонтальный экран).
Вся графика рисуется на Canvas, звуки генерируются при запуске.

ГДЕ ПИСАТЬ СЮЖЕТ: список CHAPTERS ниже.
"""
import json
import math
import os
import random
import struct
import tempfile
import wave

from kivy.config import Config

Config.set('graphics', 'orientation', 'landscape')
Config.set('input', 'mouse', 'mouse,multitouch_on_demand')

from kivy.app import App
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.graphics import (Color, Ellipse, Line, PopMatrix, PushMatrix,
                           Rectangle, Rotate, Scale, Translate, Triangle)
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import FadeTransition, Screen, ScreenManager
from kivy.uix.widget import Widget


# =====================================================================
#                              СЮЖЕТ
# =====================================================================
# Одна глава:
#   title  - название
#   scene  - фон: "basement", "street", "parking", "gym", "roof"
#   enemy  - имя соперника
#   dialog - список реплик: ("Кто говорит", "Что говорит"),
# Реплик может быть сколько угодно. Не забывайте запятую после каждой.
CHAPTERS = [
    {"title": "Первый вечер", "scene": "basement", "enemy": "Новичок",
     "dialog": [
         ("Новичок", "Ты тоже первый раз?"),
         ("Боец 1", "Нет. Первый раз был у двери, я три раза уходил."),
         ("Новичок", "А я перчатки забыл."),
         ("Боец 1", "Тут без перчаток."),
         ("Новичок", "Тогда я ничего не забыл!"),
     ]},
    {"title": "Ночная улица", "scene": "street", "enemy": "Задира",
     "dialog": [
         ("Задира", "Эй! Эта улица платная."),
         ("Боец 1", "И сколько стоит пройти?"),
         ("Задира", "А сколько есть?"),
         ("Боец 1", "Проездной и половина шаурмы."),
         ("Задира", "Шаурму оставь. Остальное обсудим кулаками."),
     ]},
    {"title": "Пустая парковка", "scene": "parking", "enemy": "Сторож",
     "dialog": [
         ("Сторож", "Парковка закрыта."),
         ("Боец 1", "Я без машины."),
         ("Сторож", "Тем более. Что ты тут паркуешь?"),
         ("Боец 1", "Свои проблемы."),
         ("Сторож", "Проблемы у нас по двойному тарифу."),
     ]},
    {"title": "Старый зал", "scene": "gym", "enemy": "Тренер",
     "dialog": [
         ("Тренер", "Покажи стойку."),
         ("Боец 1", "Вот."),
         ("Тренер", "Это стойка человека, который ждёт автобус."),
         ("Боец 1", "Зато терпеливого."),
     ]},
    {"title": "Должок", "scene": "basement", "enemy": "Бухгалтер",
     "dialog": [
         ("Бухгалтер", "Я всё посчитал. Ты должен залу за грушу."),
         ("Боец 1", "Она сама порвалась."),
         ("Бухгалтер", "В отчёте нет графы «сама»."),
         ("Боец 1", "Добавь графу «договоримся»."),
         ("Бухгалтер", "Добавлю графу «синяк»."),
     ]},
    {"title": "Дождь", "scene": "street", "enemy": "Курьер",
     "dialog": [
         ("Курьер", "Заказ на имя «Боец»! Один спарринг."),
         ("Боец 1", "Я такого не заказывал."),
         ("Курьер", "Оплачено. Отмены нет."),
         ("Боец 1", "Кто оплатил?"),
         ("Курьер", "Какой-то тип с хвостом. Сказал, тебе пригодится."),
     ]},
    {"title": "Уровень минус два", "scene": "parking", "enemy": "Молчун",
     "dialog": [
         ("Молчун", "..."),
         ("Боец 1", "Ты что-то хотел?"),
         ("Молчун", "..."),
         ("Боец 1", "Ладно. Кивни, если будем драться."),
         ("Молчун", "Наконец-то правильный вопрос."),
     ]},
    {"title": "Реванш", "scene": "gym", "enemy": "Новичок",
     "dialog": [
         ("Новичок", "Помнишь меня?"),
         ("Боец 1", "Парень без перчаток."),
         ("Новичок", "Я тренировался! Целых четыре дня!"),
         ("Боец 1", "Подряд?"),
         ("Новичок", "Не придирайся."),
     ]},
    {"title": "Крыша", "scene": "roof", "enemy": "Голубятник",
     "dialog": [
         ("Голубятник", "Тише! Ты пугаешь голубей."),
         ("Боец 1", "Я ищу человека с хвостом."),
         ("Голубятник", "Был такой. Кормил моих птиц и хвалил себя."),
         ("Боец 1", "Куда он пошёл?"),
         ("Голубятник", "Победишь, скажу."),
     ]},
    {"title": "Подпольный турнир", "scene": "basement", "enemy": "Чемпион района",
     "dialog": [
         ("Чемпион района", "У меня двенадцать побед подряд."),
         ("Боец 1", "Над кем?"),
         ("Чемпион района", "Это закрытая информация."),
         ("Боец 1", "Младший брат считается?"),
         ("Чемпион района", "Он очень крупный для своих лет!"),
     ]},
    {"title": "Неоновая ночь", "scene": "street", "enemy": "Блогер",
     "dialog": [
         ("Блогер", "Подписчики, привет! Сейчас будет разнос!"),
         ("Боец 1", "Сколько их там?"),
         ("Блогер", "Трое. И один из них мама."),
         ("Боец 1", "Передавай привет маме."),
     ]},
    {"title": "Шлагбаум", "scene": "parking", "enemy": "Старший сторож",
     "dialog": [
         ("Старший сторож", "Ты обидел моего напарника."),
         ("Боец 1", "Он первый назвал тариф."),
         ("Старший сторож", "Тариф вырос."),
         ("Боец 1", "Опять инфляция?"),
         ("Старший сторож", "Опять ты."),
     ]},
    {"title": "Перед бурей", "scene": "gym", "enemy": "Тренер",
     "dialog": [
         ("Тренер", "Он ждёт тебя на крыше."),
         ("Боец 1", "Есть совет?"),
         ("Тренер", "Не забывай про блок."),
         ("Боец 1", "И всё?"),
         ("Тренер", "Остальное ты всё равно забудешь."),
     ]},
    {"title": "Лестница наверх", "scene": "roof", "enemy": "Правая рука",
     "dialog": [
         ("Правая рука", "Дальше только по записи."),
         ("Боец 1", "Запиши: пришёл вовремя."),
         ("Правая рука", "Он обещал мне повышение, если ты не пройдёшь."),
         ("Боец 1", "А зарплату он тебе платит?"),
         ("Правая рука", "Не начинай. Дерись."),
     ]},
    {"title": "Финал", "scene": "roof", "enemy": "Боец 2",
     "dialog": [
         ("Боец 2", "Долго поднимался. Лифт же работает."),
         ("Боец 1", "Мог бы предупредить."),
         ("Боец 2", "Я прислал тебе курьера. Ты стал сильнее."),
         ("Боец 1", "Зачем тебе это?"),
         ("Боец 2", "Скучно быть лучшим, когда не с кем сравнить."),
         ("Боец 1", "Сейчас развеселю."),
     ]},
]

# =====================================================================
#                              БАЛАНС
# =====================================================================
FINAL = len(CHAPTERS) - 1       # индекс финальной главы
HERO_DAMAGE = (15, 19)          # враг со 100 HP падает за 6-7 ударов
ENERGY_PER_HIT = 34             # 3 удара = полная шкала
RAGE_TIME = 10.0
HERO_SPEED = 330
RAGE_SPEED = 540
BOSS_HP = 160
REACH = 150                     # дальность удара
GROUND = 200                    # высота пола (экран = 720 единиц)

# Внешность бойцов
LOOKS = {
    "hero": {"skin": (.76, .55, .40), "top": (.12, .36, .30),
             "pants": (.55, .47, .33), "hair": (.45, .20, .10),
             "wraps": (.85, .80, .65), "style": "band"},
    "rage": {"skin": (.62, .42, .30), "top": (.08, .62, .70),
             "pants": (.16, .12, .28), "hair": (.10, .08, .12),
             "wraps": (1.0, .72, .10), "style": "tail"},
    "enemy": {"skin": (.80, .62, .50), "top": (.35, .35, .40),
              "pants": (.18, .20, .24), "hair": (.30, .30, .30),
              "wraps": (.45, .30, .20), "style": "cap"},
}


# =====================================================================
#                          ЗВУКИ И СОХРАНЕНИЕ
# =====================================================================
def data_path(name):
    app = App.get_running_app()
    try:
        folder = app.user_data_dir
    except Exception:
        folder = tempfile.gettempdir()
    return os.path.join(folder, name)


def write_wav(path, seconds, freq, noise, volume):
    rate = 22050
    total = int(rate * seconds)
    frames = bytearray()
    for i in range(total):
        fade = (1.0 - i / total) ** 3
        tone = math.sin(2 * math.pi * freq * i / rate)
        value = tone * (1 - noise) + random.uniform(-1, 1) * noise
        frames += struct.pack('<h', int(32767 * volume * fade * value))
    with wave.open(path, 'wb') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes(bytes(frames))


class Sounds:
    PRESETS = {  # длительность, частота, доля шума, громкость
        "click": (.06, 900, .0, .45),
        "hit": (.16, 110, .55, .85),
        "block": (.09, 320, .30, .55),
        "heavy": (.35, 60, .50, 1.0),
    }

    def __init__(self):
        self.bank = {}
        for name, params in self.PRESETS.items():
            try:
                path = data_path("snd_%s.wav" % name)
                write_wav(path, *params)
                self.bank[name] = SoundLoader.load(path)
            except Exception as error:
                print("Звук не создан:", name, error)

    def play(self, name):
        sound = self.bank.get(name)
        if sound:
            sound.stop()
            sound.play()


def load_progress():
    try:
        with open(data_path("progress.json"), encoding="utf-8") as f:
            return set(json.load(f))
    except Exception:
        return set()


def save_progress(done):
    try:
        with open(data_path("progress.json"), "w", encoding="utf-8") as f:
            json.dump(sorted(done), f)
    except Exception as error:
        print("Прогресс не сохранён:", error)


# =====================================================================
#                          ЭЛЕМЕНТЫ ИНТЕРФЕЙСА
# =====================================================================
def auto_font(widget, ratio):
    """Размер шрифта как доля высоты экрана."""
    def update(*_):
        widget.font_size = max(10, Window.height * ratio)
    Window.bind(size=update)
    update()
    return widget


def wrap_text(label):
    label.bind(size=lambda w, s: setattr(w, "text_size", s))
    return label


def text(content, ratio=.04, **kw):
    return auto_font(Label(text=content, **kw), ratio)


def button(content, action=None, ratio=.042, color=(.30, .07, .08, .95), **kw):
    btn = Button(text=content, background_normal="", background_down="",
                 background_color=color, halign="center", **kw)
    auto_font(btn, ratio)

    def pressed(widget):
        App.get_running_app().sounds.play("click")
        widget.background_color = [min(1, c * 1.6) for c in color[:3]] + [1]

    def released(widget):
        widget.background_color = color

    btn.bind(on_press=pressed, on_release=released)
    if action:
        btn.bind(on_release=lambda *_: action())
    return btn


# =====================================================================
#                              РИСОВАНИЕ
# =====================================================================
def rect(x, y, w, h):
    Rectangle(pos=(x, y), size=(w, h))


def circle(x, y, r):
    Ellipse(pos=(x - r, y - r), size=(r * 2, r * 2))


def limb(points, width):
    Line(points=points, width=width, cap="round", joint="round")


def draw_scene(kind, w, t):
    """Фон в координатах: ширина w, высота 720."""
    sky = {"basement": (.09, .07, .07), "street": (.04, .05, .11),
           "parking": (.07, .08, .09), "gym": (.12, .09, .07),
           "roof": (.10, .04, .09)}.get(kind, (.08, .08, .08))
    Color(*sky)
    rect(0, 0, w, 720)

    if kind == "basement":
        Color(.16, .11, .10)
        for row in range(8):
            shift = 60 if row % 2 else 0
            for col in range(-1, int(w // 120) + 1):
                rect(col * 120 + shift, GROUND + row * 52, 114, 46)
        swing = math.sin(t * 1.3) * 40
        Color(.3, .3, .3)
        Line(points=[w / 2, 720, w / 2 + swing, 590], width=2)
        Color(1, .85, .45, .10)
        Triangle(points=[w / 2 + swing, 590, w / 2 - 260 + swing * 3, GROUND,
                         w / 2 + 260 + swing * 3, GROUND])
        Color(1, .9, .6)
        circle(w / 2 + swing, 580, 14)
    elif kind in ("street", "roof"):
        Color(.85, .85, .75, .8)
        circle(w * .82, 610, 42)
        x, i = 0, 0
        while x < w:
            height = 150 + (i * 97) % 230
            Color(.07, .07, .12)
            rect(x, GROUND, 130, height)
            Color(.95, .75, .30, .55)
            for wy in range(30, height - 30, 52):
                for wx in range(18, 110, 38):
                    if (wx + wy + i * 7) % 5 < 2:
                        rect(x + wx, GROUND + wy, 16, 24)
            x += 142
            i += 1
        if kind == "roof":
            Color(.28, .28, .32)
            rect(0, GROUND + 70, w, 8)
            for px in range(0, int(w), 90):
                rect(px, GROUND, 7, 74)
    elif kind == "parking":
        Color(.18, .19, .20)
        for px in range(60, int(w), 340):
            rect(px, GROUND, 46, 520)
        Color(.7, .8, .85, .8)
        for px in range(200, int(w), 340):
            rect(px, 640, 120, 12)
    elif kind == "gym":
        Color(.22, .16, .11)
        for px in range(0, int(w), 70):
            rect(px, GROUND, 64, 420)
        for px in (w * .15, w * .85):
            sway = math.sin(t * 1.7 + px) * 12
            Color(.2, .2, .2)
            Line(points=[px, 720, px + sway, 480], width=2)
            Color(.40, .12, .10)
            limb([px + sway, 470, px + sway * 1.5, 340], 34)

    Color(.13, .11, .11)
    rect(0, 0, w, GROUND)
    Color(.32, .26, .22)
    rect(0, GROUND - 6, w, 6)


def draw_fighter(look_name, x, facing, t, punch=0.0, block=False,
                 walking=False, hurt=0.0, windup=False, down=False,
                 y=GROUND, size=1.0):
    """Боец смотрит вправо (facing=1) или влево (facing=-1)."""
    look = LOOKS[look_name]
    pace = 11 if walking else 4
    bob = 0 if down else math.sin(t * pace) * 5
    sway = 0 if down else math.sin(t * pace / 2) * 7
    step = math.sin(t * pace) * 20 if walking else 0

    Color(0, 0, 0, .45)
    Ellipse(pos=(x - 75 * size, y - 14), size=(150 * size, 28))

    PushMatrix()
    Translate(x, y, 0)
    Scale(facing * size, size, 1)
    if down:
        Translate(60, 25, 0)
        Rotate(angle=88, axis=(0, 0, 1), origin=(0, 0))

    lean = sway + punch * 28 - (18 if hurt > 0 else 0)
    hip_y = 105 + bob * .5
    neck_x, neck_y = lean, 200 + bob
    head_x, head_y = lean + 5, 238 + bob

    # ноги и обувь
    Color(*look["pants"])
    limb([0, hip_y, -32 - step * .5, 58, -48 - step, 8], 13)
    limb([0, hip_y, 36 + step * .5, 60, 44 + step, 8], 13)
    Color(.07, .07, .07)
    limb([-48 - step, 8, -30 - step, 7], 9)
    limb([44 + step, 8, 64 + step, 7], 9)

    # дальняя рука
    if block:
        back_arm = [neck_x - 8, neck_y - 12, 22, 150, head_x + 22, head_y - 4]
    else:
        back_arm = [neck_x - 8, neck_y - 12, -20, 148 + bob, 22, 180 + bob]
    Color(*[c * .7 for c in look["top"]])
    limb(back_arm, 10)
    Color(*look["wraps"])
    circle(back_arm[-2], back_arm[-1], 14)

    # корпус
    Color(*look["top"])
    limb([0, hip_y + 10, neck_x, neck_y - 16], 29)

    # причёска позади головы
    if look["style"] == "tail":
        Color(*look["hair"])
        flow = math.sin(t * 7) * 10
        limb([head_x - 22, head_y + 14, head_x - 52, head_y + flow,
              head_x - 62, head_y - 34 + flow], 9)

    # голова
    Color(*look["skin"])
    circle(head_x, head_y, 31)
    Color(*look["hair"])
    Ellipse(pos=(head_x - 32, head_y - 29), size=(64, 64),
            angle_start=-80, angle_end=65 if look["style"] != "cap" else 90)
    if look["style"] == "band":
        Color(*look["wraps"])
        limb([head_x - 27, head_y + 14, head_x + 28, head_y + 14], 4.5)
    elif look["style"] == "cap":
        Color(*look["top"])
        limb([head_x - 5, head_y + 24, head_x + 40, head_y + 20], 6)
    Color(.05, .05, .05)
    circle(head_x + 15, head_y + 2, 4)
    brow = 12 if windup else 9
    limb([head_x + 8, head_y + brow + 1, head_x + 24, head_y + brow - 3], 1.5)
    limb([head_x + 12, head_y - 15, head_x + 24, head_y - 14], 1.2)

    # ближняя рука
    if block:
        arm = [neck_x + 4, neck_y - 14, 48, 158, head_x + 36, head_y + 8]
    elif punch > 0:
        fist_x = 55 + punch * 90
        arm = [neck_x + 4, neck_y - 14, (neck_x + fist_x) / 2, 180, fist_x, 190]
    elif windup:
        arm = [neck_x + 4, neck_y - 14, -48, 170, -10, 195]
    else:
        arm = [neck_x + 4, neck_y - 14, 30, 138 + bob, 62, 175 + bob]
    Color(*look["top"])
    limb(arm, 11)
    Color(*look["wraps"])
    circle(arm[-2], arm[-1], 16)

    PopMatrix()


class SceneView(Widget):
    """Анимированный фон с бойцами для меню и диалогов."""

    def __init__(self, **kw):
        super().__init__(**kw)
        self.scene = "basement"
        self.actors = []        # (внешность, позиция 0..1, направление)
        self.dim = 0.0
        self.time = 0.0
        self.event = None

    def start(self):
        self.stop()
        self.event = Clock.schedule_interval(self.tick, 1 / 30)

    def stop(self):
        if self.event:
            self.event.cancel()
            self.event = None

    def tick(self, dt):
        self.time += dt
        scale = max(self.height, 1) / 720
        width = self.width / scale
        self.canvas.clear()
        with self.canvas:
            PushMatrix()
            Translate(self.x, self.y, 0)
            Scale(scale, scale, 1)
            draw_scene(self.scene, width, self.time)
            for index, (look, pos, facing) in enumerate(self.actors):
                draw_fighter(look, width * pos, facing,
                             self.time + index * 1.7, y=GROUND + 40, size=1.25)
            Color(0, 0, 0, self.dim)
            rect(0, 0, width, 720)
            PopMatrix()


class MiniPlayer(FloatLayout):
    """Декоративный плеер: музыку не играет."""
    TRACKS = ["Подвал", "Неон и дождь", "Последний раунд"]

    def __init__(self, **kw):
        super().__init__(**kw)
        self.track = 0
        self.playing = True
        self.time = 0.0
        self.bars = Widget(pos_hint={"x": 0, "y": 0}, size_hint=(1, 1))
        self.add_widget(self.bars)
        self.title = text("", .032, size_hint=(1, .35),
                          pos_hint={"x": 0, "top": 1})
        self.add_widget(self.title)
        self.toggle_button = button("Пауза", self.toggle, .028,
                                    size_hint=(.46, .28),
                                    pos_hint={"x": .03, "y": .04})
        self.add_widget(self.toggle_button)
        self.add_widget(button("След.", self.next_track, .028,
                               size_hint=(.46, .28),
                               pos_hint={"right": .97, "y": .04}))
        self.event = None
        self.next_track(0)

    def toggle(self):
        self.playing = not self.playing
        self.toggle_button.text = "Пауза" if self.playing else "Играть"

    def next_track(self, step=1):
        self.track = (self.track + step) % len(self.TRACKS)
        self.title.text = self.TRACKS[self.track]

    def start(self):
        self.stop()
        self.event = Clock.schedule_interval(self.tick, 1 / 20)

    def stop(self):
        if self.event:
            self.event.cancel()
            self.event = None

    def tick(self, dt):
        if self.playing:
            self.time += dt
        self.bars.canvas.clear()
        with self.bars.canvas:
            Color(0, 0, 0, .75)
            Rectangle(pos=self.pos, size=self.size)
            Color(.75, .12, .12)
            Line(rectangle=(self.x, self.y, self.width, self.height), width=1.2)
            step = self.width * .9 / 14
            for i in range(14):
                level = .15 + .85 * abs(math.sin(self.time * (3 + i % 4) + i))
                Rectangle(pos=(self.x + self.width * .05 + i * step,
                               self.y + self.height * .36),
                          size=(step * .65, self.height * .28 * level))


# =====================================================================
#                              ЭКРАНЫ
# =====================================================================
class MenuScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = FloatLayout()
        self.view = SceneView()
        self.view.actors = [("hero", .13, 1), ("rage", .87, -1)]
        self.view.dim = .35
        root.add_widget(self.view)
        root.add_widget(text("ПОСЛЕДНИЙ РАУНД", .11, bold=True,
                             color=(.92, .16, .14, 1), size_hint=(1, .2),
                             pos_hint={"x": 0, "top": .95}))
        items = [("Новая игра", self.new_game),
                 ("Выбор главы", self.chapters),
                 ("Выход", self.quit)]
        for i, (title, action) in enumerate(items):
            root.add_widget(button(title, action, .05, size_hint=(.34, .13),
                                   pos_hint={"center_x": .5,
                                             "y": .52 - i * .16}))
        self.player = MiniPlayer(size_hint=(.23, .22),
                                 pos_hint={"right": .99, "y": .02})
        root.add_widget(self.player)
        self.add_widget(root)

    def new_game(self):
        App.get_running_app().open_chapter(0)

    def chapters(self):
        self.manager.current = "chapters"

    def quit(self):
        App.get_running_app().stop()

    def on_pre_enter(self, *_):
        self.view.start()
        self.player.start()

    def on_leave(self, *_):
        self.view.stop()
        self.player.stop()


class ChapterScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = FloatLayout()
        root.add_widget(text("ВЫБОР ГЛАВЫ", .07, bold=True, size_hint=(1, .16),
                             pos_hint={"x": 0, "top": .98}))
        self.cells = []
        for i in range(len(CHAPTERS)):
            cell = button(str(i + 1), ratio=.04, size_hint=(.17, .18),
                          pos_hint={"x": .05 + (i % 5) * .182,
                                    "y": .60 - (i // 5) * .21})
            cell.bind(on_release=lambda _w, n=i:
                      App.get_running_app().open_chapter(n))
            self.cells.append(cell)
            root.add_widget(cell)
        root.add_widget(button("Назад", self.back, size_hint=(.2, .11),
                               pos_hint={"center_x": .5, "y": .02}))
        self.add_widget(root)

    def on_pre_enter(self, *_):
        done = App.get_running_app().done
        for i, cell in enumerate(self.cells):
            mark = "\nпройдена" if i in done else ""
            cell.text = "%d%s" % (i + 1, mark)

    def back(self):
        self.manager.current = "menu"


class DialogScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.chapter = 0
        self.line = 0
        root = FloatLayout()
        self.view = SceneView()
        root.add_widget(self.view)
        self.panel = Widget(size_hint=(.96, .34),
                            pos_hint={"x": .02, "y": .02})
        self.panel.bind(pos=self.draw_panel, size=self.draw_panel)
        root.add_widget(self.panel)
        self.header = text("", .045, size_hint=(.7, .1),
                           pos_hint={"x": .02, "top": .98})
        self.speaker = wrap_text(text(
            "", .048, bold=True, color=(.95, .35, .25, 1), halign="left",
            valign="middle", size_hint=(.7, .09),
            pos_hint={"x": .05, "y": .26}))
        self.words = wrap_text(text(
            "", .042, halign="left", valign="top", size_hint=(.70, .22),
            pos_hint={"x": .05, "y": .04}))
        for widget in (self.header, self.speaker, self.words):
            root.add_widget(widget)
        root.add_widget(button("Далее", self.next_line, size_hint=(.18, .13),
                               pos_hint={"right": .96, "y": .05}))
        root.add_widget(button("Меню", self.to_menu, .032,
                               size_hint=(.13, .09),
                               pos_hint={"right": .98, "top": .98}))
        self.add_widget(root)

    def draw_panel(self, widget, *_):
        widget.canvas.clear()
        with widget.canvas:
            Color(0, 0, 0, .85)
            Rectangle(pos=widget.pos, size=widget.size)
            Color(.7, .12, .12)
            Line(rectangle=(widget.x, widget.y, widget.width, widget.height),
                 width=1.5)

    def load(self, number):
        self.chapter = number
        self.line = 0
        data = CHAPTERS[number]
        self.view.scene = data["scene"]
        opponent = "rage" if number == FINAL else "enemy"
        self.view.actors = [("hero", .28, 1), (opponent, .72, -1)]
        self.header.text = "Глава %d. %s" % (number + 1, data["title"])
        self.show_line()

    def show_line(self):
        dialog = CHAPTERS[self.chapter]["dialog"]
        if self.line < len(dialog):
            self.speaker.text, self.words.text = dialog[self.line]
        else:
            self.speaker.text, self.words.text = "", ""

    def next_line(self):
        self.line += 1
        if self.line >= len(CHAPTERS[self.chapter]["dialog"]):
            App.get_running_app().start_fight(self.chapter)
        else:
            self.show_line()

    def to_menu(self):
        self.manager.current = "menu"

    def on_pre_enter(self, *_):
        self.view.start()

    def on_leave(self, *_):
        self.view.stop()


class Fighter:
    def __init__(self, x, facing, hp):
        self.x = x
        self.facing = facing
        self.hp = self.max_hp = hp
        self.punch_time = 0.0    # идёт анимация удара
        self.cooldown = 0.0
        self.hurt = 0.0
        self.windup = 0.0        # замах врага
        self.struck = True       # урон этого удара уже посчитан
        self.walking = False
        self.block = False

    def punch(self, duration, pause):
        self.punch_time = self.duration = duration
        self.cooldown = pause
        self.struck = False

    def extension(self):
        if self.punch_time <= 0:
            return 0.0
        return math.sin(math.pi * (1 - self.punch_time / self.duration))

    def update(self, dt):
        self.punch_time = max(0.0, self.punch_time - dt)
        self.cooldown = max(0.0, self.cooldown - dt)
        self.hurt = max(0.0, self.hurt - dt)

    def impact_ready(self):
        """True один раз в середине удара."""
        if not self.struck and self.punch_time <= self.duration / 2:
            self.struck = True
            return True
        return False


class FightScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.event = None
        self.chapter = 0
        self.world_w = 1280
        self.overlay = []
        root = self.root_box = FloatLayout()
        self.stage = Widget()
        root.add_widget(self.stage)

        def label(ratio, **place):
            widget = text("", ratio, bold=True, **place)
            root.add_widget(widget)
            return widget

        self.hero_name = label(.033, size_hint=(.36, .06),
                               pos_hint={"x": .02, "top": .99})
        self.enemy_name = label(.033, size_hint=(.36, .06),
                                pos_hint={"right": .98, "top": .99})
        self.info = label(.036, size_hint=(.22, .12),
                          pos_hint={"center_x": .5, "top": .86})
        self.info.halign = "center"

        def control(title, x, width, color=(.18, .18, .22, .85)):
            widget = button(title, None, .04, color, size_hint=(width, .17),
                            pos_hint={"x": x, "y": .02})
            root.add_widget(widget)
            return widget

        self.btn_left = control("Влево", .01, .13)
        self.btn_right = control("Вправо", .15, .13)
        self.btn_rage = control("Второе\nдыхание", .40, .20,
                                (.05, .38, .45, .9))
        self.btn_block = control("Блок", .70, .13, (.15, .22, .40, .9))
        self.btn_punch = control("Удар", .85, .14, (.50, .08, .08, .9))
        self.btn_punch.bind(on_press=lambda *_: self.hero_punch())
        self.btn_rage.bind(on_press=lambda *_: self.second_wind())
        root.add_widget(button("Меню", self.to_menu, .028,
                               size_hint=(.10, .08),
                               pos_hint={"center_x": .5, "top": .99}))
        self.add_widget(root)
        self.setup(0)

    # ---------------- подготовка боя ----------------
    def setup(self, number):
        self.clear_overlay()
        self.chapter = number
        self.is_final = number == FINAL
        scale = max(Window.height, 1) / 720
        self.world_w = Window.width / scale
        self.hero = Fighter(self.world_w * .30, 1, 100)
        self.enemy = Fighter(self.world_w * .70, -1,
                             BOSS_HP if self.is_final else 100)
        self.enemy.cooldown = .3 if self.is_final else 1.2
        self.energy = 0
        self.rage = 0.0
        self.shake = 0.0
        self.time = 0.0
        self.particles = []
        self.over = False
        self.hero_name.text = "Боец 1"
        self.enemy_name.text = CHAPTERS[number]["enemy"]
        self.btn_rage.disabled = True
        self.draw()

    def on_pre_enter(self, *_):
        self.stop_loop()
        self.event = Clock.schedule_interval(self.tick, 1 / 60)

    def on_leave(self, *_):
        self.stop_loop()

    def stop_loop(self):
        if self.event:
            self.event.cancel()
            self.event = None

    def to_menu(self):
        self.manager.current = "menu"

    # ---------------- действия ----------------
    def hero_punch(self):
        hero = self.hero
        if self.over or hero.cooldown > 0 or self.btn_block.state == "down":
            return
        if self.rage > 0:
            hero.punch(.18, .30)
        else:
            hero.punch(.26, .42)

    def second_wind(self):
        if self.over or self.is_final or self.energy < 100 or self.rage > 0:
            return
        self.rage = RAGE_TIME
        self.energy = 0
        self.hero_name.text = "Боец 2"
        self.shake = .3
        self.burst(self.hero.x, GROUND + 150, 25)
        App.get_running_app().sounds.play("heavy")

    def burst(self, x, y, amount):
        for _ in range(amount):
            self.particles.append([x, y, random.uniform(-380, 380),
                                   random.uniform(-100, 480),
                                   random.uniform(.35, .8)])

    def hero_hits(self):
        hero, enemy = self.hero, self.enemy
        gap = (enemy.x - hero.x) * hero.facing
        if not 0 <= gap <= REACH:
            return
        sounds = App.get_running_app().sounds
        if self.rage > 0:
            # обычный враг падает с двух ударов
            damage = math.ceil(enemy.max_hp / 2)
            self.shake = .35
            self.burst(enemy.x, GROUND + 180, 35)
            sounds.play("heavy")
        else:
            damage = random.randint(*HERO_DAMAGE)
            if not self.is_final:
                self.energy = min(100, self.energy + ENERGY_PER_HIT)
            sounds.play("hit")
        enemy.hp = max(0, enemy.hp - damage)
        enemy.hurt = .2
        enemy.x += hero.facing * 22
        # в ярости удар сбивает замах
        if self.rage > 0:
            enemy.windup = 0
            enemy.cooldown = max(enemy.cooldown, .6)

    def enemy_hits(self):
        hero, enemy = self.hero, self.enemy
        gap = (hero.x - enemy.x) * enemy.facing
        if not 0 <= gap <= REACH + 10:
            return
        if self.is_final:
            damage = 28
        else:
            damage = 7 + self.chapter // 2
        sounds = App.get_running_app().sounds
        if hero.block and hero.facing == -enemy.facing:
            damage = max(1, damage // 6)
            sounds.play("block")
        else:
            hero.hurt = .22
            sounds.play("hit")
            if self.is_final:
                self.shake = .25
                self.burst(hero.x, GROUND + 180, 18)
        hero.hp = max(0, hero.hp - damage)
        hero.x += enemy.facing * 18

    def enemy_ai(self, dt):
        hero, enemy = self.hero, self.enemy
        enemy.walking = False
        if enemy.windup > 0:
            enemy.windup -= dt
            if enemy.windup <= 0:
                pause = .35 if self.is_final else max(.8, 1.7 - self.chapter * .06)
                enemy.punch(.26, pause + random.uniform(0, .35))
            return
        if enemy.punch_time > 0 or enemy.hurt > 0:
            return
        enemy.facing = 1 if hero.x > enemy.x else -1
        if abs(hero.x - enemy.x) > REACH - 20:
            speed = 260 if self.is_final else 140 + self.chapter * 7
            enemy.x += enemy.facing * speed * dt
            enemy.walking = True
        elif enemy.cooldown <= 0:
            enemy.windup = .35 if self.is_final else .50

    # ---------------- цикл игры ----------------
    def tick(self, dt):
        dt = min(dt, .05)
        self.time += dt
        self.shake = max(0.0, self.shake - dt)
        self.update_particles(dt)
        if not self.over:
            self.update_fight(dt)
        self.draw()

    def update_particles(self, dt):
        alive = []
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] -= 900 * dt
            p[4] -= dt
            if p[4] > 0:
                alive.append(p)
        self.particles = alive[-200:]

    def update_fight(self, dt):
        hero, enemy = self.hero, self.enemy
        hero.update(dt)
        enemy.update(dt)

        if self.rage > 0:
            self.rage = max(0.0, self.rage - dt)
            if self.rage == 0:
                self.hero_name.text = "Боец 1"

        hero.block = self.btn_block.state == "down" and hero.punch_time == 0
        move = ((self.btn_right.state == "down")
                - (self.btn_left.state == "down"))
        hero.walking = bool(move) and not hero.block
        if hero.walking:
            speed = RAGE_SPEED if self.rage > 0 else HERO_SPEED
            hero.x += move * speed * dt
        hero.facing = 1 if enemy.x > hero.x else -1

        self.enemy_ai(dt)

        # границы арены и дистанция между бойцами
        hero.x = min(max(hero.x, 70), self.world_w - 70)
        enemy.x = min(max(enemy.x, 70), self.world_w - 70)
        gap = enemy.x - hero.x
        if abs(gap) < 90:
            side = 1 if gap >= 0 else -1
            hero.x = min(max(enemy.x - side * 90, 70), self.world_w - 70)
            if abs(enemy.x - hero.x) < 90:
                enemy.x = hero.x + side * 90

        if hero.impact_ready():
            self.hero_hits()
        if enemy.hp > 0 and enemy.impact_ready():
            self.enemy_hits()

        self.btn_rage.disabled = (self.is_final or self.energy < 100
                                  or self.rage > 0)
        if self.is_final:
            self.info.text = "ФИНАЛ\nвторое дыхание закрыто"
        elif self.rage > 0:
            self.info.text = "ЯРОСТЬ: %.1f" % self.rage
        elif self.energy >= 100:
            self.info.text = "Энергия готова!"
        else:
            self.info.text = "Энергия: %d%%" % self.energy

        if enemy.hp <= 0:
            self.finish(True)
        elif hero.hp <= 0:
            self.finish(False)

    # ---------------- отрисовка ----------------
    def draw(self):
        stage = self.stage
        scale = max(stage.height, 1) / 720
        self.world_w = max(stage.width / scale, 400)
        hero, enemy = self.hero, self.enemy
        stage.canvas.clear()
        with stage.canvas:
            PushMatrix()
            Scale(scale, scale, 1)
            if self.shake > 0:
                power = self.shake * 55
                Translate(random.uniform(-power, power),
                          random.uniform(-power, power), 0)
            draw_scene(CHAPTERS[self.chapter]["scene"], self.world_w,
                       self.time)
            if self.is_final:
                enemy_look = "rage"
            else:
                enemy_look = "enemy"
            draw_fighter(enemy_look, enemy.x, enemy.facing, self.time + 1.5,
                         punch=enemy.extension(), walking=enemy.walking,
                         hurt=enemy.hurt, windup=enemy.windup > 0,
                         down=enemy.hp <= 0)
            draw_fighter("rage" if self.rage > 0 else "hero", hero.x,
                         hero.facing, self.time, punch=hero.extension(),
                         block=hero.block, walking=hero.walking,
                         hurt=hero.hurt, down=hero.hp <= 0)
            # знак предупреждения во время замаха
            if enemy.windup > 0:
                Color(1, .8, .1)
                limb([enemy.x, GROUND + 330, enemy.x, GROUND + 305], 6)
                circle(enemy.x, GROUND + 286, 6)
            Color(.95, .08, .05)
            for p in self.particles:
                circle(p[0], p[1], 3 + p[4] * 7)
            PopMatrix()

            PushMatrix()
            Scale(scale, scale, 1)
            bar_w = self.world_w * .36
            self.bar(25, 650, bar_w, 24, hero.hp / hero.max_hp,
                     (.20, .75, .30))
            self.bar(self.world_w - bar_w - 25, 650, bar_w, 24,
                     enemy.hp / enemy.max_hp, (.80, .15, .12))
            if not self.is_final:
                if self.rage > 0:
                    self.bar(25, 622, bar_w * .8, 14, self.rage / RAGE_TIME,
                             (.95, .20, .10))
                else:
                    self.bar(25, 622, bar_w * .8, 14, self.energy / 100,
                             (.10, .75, .90))
            PopMatrix()

    def bar(self, x, y, w, h, share, color):
        Color(0, 0, 0, .75)
        rect(x - 3, y - 3, w + 6, h + 6)
        Color(*color)
        rect(x, y, w * max(0, min(1, share)), h)

    # ---------------- конец боя ----------------
    def finish(self, won):
        self.over = True
        app = App.get_running_app()
        if won:
            app.done.add(self.chapter)
            save_progress(app.done)
        self.btn_rage.disabled = True
        if won and self.is_final:
            title, action, caption = "ИГРА ПРОЙДЕНА", self.to_menu, "В меню"
        elif won:
            title, caption = "ПОБЕДА", "Следующая глава"
            action = lambda: app.open_chapter(self.chapter + 1)
        else:
            title, caption = "ПОРАЖЕНИЕ", "Ещё раз"
            action = lambda: self.setup(self.chapter)
        self.overlay = [
            text(title, .11, bold=True, color=(1, .9, .8, 1),
                 size_hint=(1, .18), pos_hint={"x": 0, "y": .52}),
            button(caption, action, size_hint=(.32, .14),
                   pos_hint={"center_x": .5, "y": .34}),
        ]
        for widget in self.overlay:
            self.root_box.add_widget(widget)

    def clear_overlay(self):
        for widget in self.overlay:
            self.root_box.remove_widget(widget)
        self.overlay = []


# =====================================================================
#                              ПРИЛОЖЕНИЕ
# =====================================================================
class FightingApp(App):
    title = "Последний раунд"

    def build(self):
        Window.clearcolor = (.03, .02, .03, 1)
        self.sounds = Sounds()
        self.done = load_progress()
        self.manager = ScreenManager(transition=FadeTransition(duration=.2))
        self.menu = MenuScreen(name="menu")
        self.dialog = DialogScreen(name="dialog")
        self.fight = FightScreen(name="fight")
        for screen in (self.menu, ChapterScreen(name="chapters"),
                       self.dialog, self.fight):
            self.manager.add_widget(screen)
        self.menu.on_pre_enter()
        Window.bind(on_keyboard=self.on_back_key)
        return self.manager

    def open_chapter(self, number):
        self.dialog.load(number)
        self.manager.current = "dialog"

    def start_fight(self, number):
        self.fight.setup(number)
        self.manager.current = "fight"

    def on_back_key(self, window, key, *args):
        """Кнопка «Назад» на Android."""
        if key == 27 and self.manager.current != "menu":
            self.manager.current = "menu"
            return True
        return False

    def on_pause(self):
        return True


if __name__ == "__main__":
    FightingApp().run()
