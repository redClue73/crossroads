"""CROSSROADS - title screen prototype (Python + Kivy, Android).

A detective stands on a road that splits into three paths.
Only one path is open: the sign with START.
"""
import math
import random

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import (Color, Ellipse, Line, Quad, Rectangle,
                           RoundedRectangle, Triangle)
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import FadeTransition, Screen, ScreenManager
from kivy.utils import platform

# --- settings you can change easily ------------------------------------
CORE_VERSION = 1                        # bump when you publish a new game_core.py
GAME_TITLE = "CROSSROADS"
SUBTITLE = "choose your path"
DESIGN_W, DESIGN_H = 360.0, 640.0      # all scene coordinates use this space
HORIZON = 380.0                         # y of the horizon line
JUNCTION = 255.0                        # y where the road splits in three


def lerp(a, b, f):
    return a + (b - a) * f


class StartSign(ButtonBehavior, Label):
    """Wooden sign button."""

    def __init__(self, **kw):
        super().__init__(**kw)
        with self.canvas.before:
            self._col = Color(0.42, 0.27, 0.13, 1)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[10])
            Color(0.93, 0.72, 0.36, 1)
            self._line = Line(rounded_rectangle=(self.x, self.y, self.width, self.height, 10), width=2)
        self.bind(pos=self._update, size=self._update, state=self._state)

    def _update(self, *args):
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._line.rounded_rectangle = (self.x, self.y, self.width, self.height, 10)
        self.text_size = self.size

    def _state(self, *args):
        self._col.rgba = (0.30, 0.18, 0.08, 1) if self.state == "down" else (0.42, 0.27, 0.13, 1)


class TitleScene(FloatLayout):
    """Draws the whole title scene with canvas instructions."""

    def __init__(self, on_start, **kw):
        super().__init__(**kw)
        self.t = 0.0
        rnd = random.Random(7)
        self.stars = [(rnd.random(), rnd.random(), rnd.random() * 6.28) for _ in range(46)]
        self.trees = [(i, rnd.randint(16, 40)) for i in range(-18, 380, 18)]
        self.sign = StartSign(text="START", bold=True, color=(1, 0.93, 0.75, 1),
                              halign="center", valign="middle")
        self.sign.bind(on_release=lambda *a: on_start())
        self.soon_l = Label(text="SOON", color=(0.62, 0.64, 0.7, 1), halign="center", valign="middle")
        self.soon_r = Label(text="SOON", color=(0.62, 0.64, 0.7, 1), halign="center", valign="middle")
        self.title = Label(text=GAME_TITLE, bold=True, color=(1, 0.93, 0.8, 1),
                           halign="center", valign="middle")
        self.sub = Label(text=SUBTITLE, color=(0.95, 0.78, 0.5, 1),
                         halign="center", valign="middle")
        for w in (self.title, self.sub, self.soon_l, self.soon_r, self.sign):
            self.add_widget(w)
        self.bind(pos=self._relayout, size=self._relayout)
        self._relayout()
        Clock.schedule_interval(self.tick, 1 / 30.0)

    # ----- coordinate helpers ------------------------------------------
    def _metrics(self):
        w, h = self.size
        s = min(w / DESIGN_W, h / DESIGN_H)
        ox = self.x + (w - DESIGN_W * s) / 2.0
        oy = self.y + (h - DESIGN_H * s) / 2.0
        return s, ox, oy

    def X(self, x):
        s, ox, _ = self._metrics()
        return ox + x * s

    def Y(self, y):
        s, _, oy = self._metrics()
        return oy + y * s

    def _place(self, widget, x, y, w, h, font=None):
        s = self._metrics()[0]
        widget.size_hint = (None, None)
        widget.pos_hint = {}
        widget.size = (w * s, h * s)
        widget.pos = (self.X(x), self.Y(y))
        widget.text_size = widget.size
        if font:
            widget.font_size = font * s

    def _relayout(self, *args):
        self._place(self.title, 20, 560, 320, 60, 40)
        self._place(self.sub, 20, 528, 320, 30, 17)
        self._place(self.sign, 95, 418, 170, 54, 28)
        self._place(self.soon_l, 24, 384, 80, 26, 14)
        self._place(self.soon_r, 256, 384, 80, 26, 14)
        self.redraw()

    # ----- animation ---------------------------------------------------
    def tick(self, dt):
        self.t += dt
        self.redraw()

    def redraw(self):
        s, ox, oy = self._metrics()
        W, H = self.size
        X, Y, t = self.X, self.Y, self.t
        horizon_y = Y(HORIZON)
        cv = self.canvas.before
        cv.clear()
        with cv:
            # sky gradient
            bands = 26
            top = (0.03, 0.04, 0.15)
            low = (0.80, 0.36, 0.22)
            sky_h = self.y + H - horizon_y
            for i in range(bands):
                f = (i / float(bands)) ** 0.55
                Color(lerp(low[0], top[0], f), lerp(low[1], top[1], f), lerp(low[2], top[2], f), 1)
                Rectangle(pos=(self.x, horizon_y + sky_h * i / bands),
                          size=(W, sky_h / bands + 1))
            # stars
            for sx, sy, ph in self.stars:
                a = 0.35 + 0.4 * math.sin(t * 2.0 + ph)
                Color(1, 1, 0.95, max(0.05, a) * (0.4 + 0.6 * sy))
                Ellipse(pos=(self.x + sx * W, horizon_y + sy * sky_h * 0.95),
                        size=(2 * s + 1, 2 * s + 1))
            # moon with glow
            mx, my = X(285), Y(560)
            for k, al in ((46, .05), (38, .08), (30, .12)):
                Color(1, .95, .8, al)
                Ellipse(pos=(mx - k * s, my - k * s), size=(2 * k * s, 2 * k * s))
            Color(.98, .95, .82, 1)
            Ellipse(pos=(mx - 24 * s, my - 24 * s), size=(48 * s, 48 * s))
            Color(.88, .84, .7, 1)
            Ellipse(pos=(mx - 9 * s, my + 2 * s), size=(10 * s, 10 * s))
            Ellipse(pos=(mx + 4 * s, my - 12 * s), size=(7 * s, 7 * s))
            # ground and tree line
            Color(0.07, 0.09, 0.12, 1)
            Rectangle(pos=(self.x, self.y), size=(W, horizon_y - self.y))
            Color(0.04, 0.06, 0.09, 1)
            for tx, th in self.trees:
                Triangle(points=[X(tx), horizon_y, X(tx + 9), Y(HORIZON + th), X(tx + 18), horizon_y])
            # road: stem + three branches
            Color(0.17, 0.18, 0.23, 1)
            Quad(points=[X(40), Y(0), X(320), Y(0), X(202), Y(JUNCTION + 7), X(158), Y(JUNCTION + 7)])
            Quad(points=[X(158), Y(JUNCTION), X(202), Y(JUNCTION), X(184), Y(368), X(176), Y(368)])
            Quad(points=[X(158), Y(262), X(180), Y(300), X(95), Y(376), X(40), Y(365)])
            Quad(points=[X(202), Y(262), X(180), Y(300), X(265), Y(376), X(320), Y(365)])
            # road edges
            Color(0.45, 0.47, 0.55, 1)
            for pts in ([40, 0, 158, 262], [320, 0, 202, 262], [158, 262, 40, 365],
                        [202, 262, 320, 365], [180, 300, 95, 376], [180, 300, 265, 376],
                        [158, JUNCTION, 176, 368], [202, JUNCTION, 184, 368]):
                Line(points=[X(pts[0]), Y(pts[1]), X(pts[2]), Y(pts[3])], width=1.4 * s)
            # centre dashes
            Color(0.9, 0.82, 0.45, 0.9)
            for k in range(9):
                ya = JUNCTION * (1 - 0.82 ** k)
                yb = JUNCTION * (1 - 0.82 ** (k + 0.45))
                Line(points=[X(180), Y(ya), X(180), Y(yb)], width=max(1.0, (5 - 0.45 * k) * s))
            for ya in (278, 306, 334):
                Line(points=[X(180), Y(ya), X(180), Y(ya + 12)], width=1.6 * s)
            # drifting fog
            Color(0.8, 0.85, 0.9, 0.06)
            Ellipse(pos=(X(-60 + 40 * math.sin(t * 0.25)), Y(300)), size=(300 * s, 70 * s))
            Ellipse(pos=(X(120 - 40 * math.sin(t * 0.2)), Y(330)), size=(300 * s, 60 * s))
            # lamp posts
            for lx in (70, 290):
                Color(0.12, 0.12, 0.15, 1)
                Line(points=[X(lx), Y(110), X(lx), Y(200)], width=3 * s)
                glow = 0.14 + 0.05 * math.sin(t * 3 + lx)
                for r, al in ((40, glow * .5), (26, glow), (14, glow * 2)):
                    Color(1, .8, .4, al)
                    Ellipse(pos=(X(lx) - r * s, Y(200) - r * s), size=(2 * r * s, 2 * r * s))
                Color(1, .9, .6, 1)
                Ellipse(pos=(X(lx) - 5 * s, Y(200) - 5 * s), size=(10 * s, 10 * s))
            # signposts
            Color(0.28, 0.18, 0.1, 1)
            Line(points=[X(180), Y(368), X(180), Y(420)], width=4 * s)
            Line(points=[X(64), Y(372), X(64), Y(384)], width=3 * s)
            Line(points=[X(296), Y(372), X(296), Y(384)], width=3 * s)
            Color(0.12, 0.13, 0.17, 1)
            for bx in (24, 256):
                RoundedRectangle(pos=(X(bx), Y(384)), size=(80 * s, 26 * s), radius=[6 * s])
            # sign glow + bouncing arrow
            pulse = 0.18 + 0.12 * math.sin(t * 3.0)
            Color(1, .78, .35, pulse)
            RoundedRectangle(pos=(X(88), Y(411)), size=(184 * s, 68 * s), radius=[16 * s])
            bounce = 5 * math.sin(t * 4.0)
            Color(1, .8, .35, 1)
            Triangle(points=[X(170), Y(492 + bounce), X(190), Y(492 + bounce), X(180), Y(478 + bounce)])
            self._draw_hero(s, X, Y, t)

    def _draw_hero(self, s, X, Y, t):
        """The detective, seen from behind, standing on the road."""
        dy = math.sin(t * 2.2) * 1.6
        sway = math.sin(t * 1.4) * 2.0
        flutter = math.sin(t * 5.0) * 6.0
        # shadow
        Color(0, 0, 0, 0.4)
        Ellipse(pos=(X(148), Y(32)), size=(64 * s, 14 * s))
        # legs
        Color(0.11, 0.11, 0.15, 1)
        Rectangle(pos=(X(166), Y(40)), size=(11 * s, 46 * s))
        Rectangle(pos=(X(183), Y(40)), size=(11 * s, 46 * s))
        # coat
        Color(0.55, 0.40, 0.25, 1)
        Quad(points=[X(150 + sway * .5), Y(76 + dy), X(210 + sway * .5), Y(76 + dy),
                     X(202), Y(148 + dy), X(158), Y(148 + dy)])
        Color(0.46, 0.33, 0.20, 1)
        Rectangle(pos=(X(147), Y(96 + dy)), size=(12 * s, 52 * s))
        Rectangle(pos=(X(201), Y(96 + dy)), size=(12 * s, 52 * s))
        Rectangle(pos=(X(155), Y(110 + dy)), size=(50 * s, 6 * s))
        Color(0.35, 0.25, 0.15, 1)
        Line(points=[X(180), Y(78 + dy), X(180), Y(148 + dy)], width=1.5 * s)
        # scarf with fluttering tail
        Color(0.82, 0.14, 0.16, 1)
        Rectangle(pos=(X(160), Y(147 + dy)), size=(40 * s, 9 * s))
        Quad(points=[X(194), Y(150 + dy), X(202), Y(146 + dy),
                     X(224 + flutter), Y(126 + dy), X(214 + flutter), Y(130 + dy)])
        # head and hair
        Color(0.12, 0.09, 0.08, 1)
        Ellipse(pos=(X(167), Y(155 + dy)), size=(26 * s, 28 * s))
        # fedora
        Color(0.18, 0.14, 0.12, 1)
        Ellipse(pos=(X(156), Y(177 + dy)), size=(48 * s, 11 * s))
        Quad(points=[X(166), Y(181 + dy), X(194), Y(181 + dy), X(192), Y(199 + dy), X(168), Y(199 + dy)])
        Ellipse(pos=(X(168), Y(195 + dy)), size=(24 * s, 9 * s))
        Color(0.75, 0.12, 0.14, 1)
        Rectangle(pos=(X(166), Y(182 + dy)), size=(28 * s, 4 * s))


class GameScreen(Screen):
    """Placeholder for the real game. Back returns to the title."""

    def __init__(self, on_back, **kw):
        super().__init__(**kw)
        root = FloatLayout()
        with root.canvas.before:
            Color(0.05, 0.05, 0.08, 1)
            self._bg = Rectangle(pos=root.pos, size=root.size)
        root.bind(pos=lambda w, v: setattr(self._bg, "pos", v),
                  size=lambda w, v: setattr(self._bg, "size", v))
        root.add_widget(Label(text="Chapter 1\ncoming soon", font_size=34, halign="center",
                              color=(1, 0.93, 0.8, 1), pos_hint={"center_x": .5, "center_y": .55}))
        back = StartSign(text="BACK", bold=True, font_size=22, color=(1, .93, .75, 1),
                         size_hint=(.5, .08), pos_hint={"center_x": .5, "center_y": .3},
                         halign="center", valign="middle")
        back.bind(on_release=lambda *a: on_back())
        root.add_widget(back)
        self.add_widget(root)


class CrossroadsApp(App):
    title = GAME_TITLE

    def build(self):
        if platform not in ("android", "ios"):
            Window.size = (360, 640)
        Window.clearcolor = (0.03, 0.04, 0.1, 1)
        Window.bind(on_keyboard=self._on_key)
        self.sm = ScreenManager(transition=FadeTransition(duration=0.35))
        home = Screen(name="title")
        home.add_widget(TitleScene(on_start=self.start_game))
        self.sm.add_widget(home)
        self.sm.add_widget(GameScreen(on_back=self.back_to_title, name="game"))
        return self.sm

    def start_game(self):
        self.sm.current = "game"

    def back_to_title(self):
        self.sm.current = "title"

    def _on_key(self, window, key, *args):
        if key == 27 and self.sm.current == "game":   # Android back button / Esc
            self.back_to_title()
            return True
        return False

