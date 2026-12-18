import os
import sys
import math
import random
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QVBoxLayout, QMenu, QSystemTrayIcon
)
from PyQt6.QtCore import Qt, QTimer, QPoint, QPointF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QPixmap, QIcon, QAction, QImage
)
from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from bunny_sound import (
    play_bunny_squeak, play_binky, play_crunch, play_dig, play_water, play_golden_carrot, play_loaf_nap
)

# 16-bit Pixel Bunny (faces right +X; 20x18 grid)
BUNNY_SPRITE = [
    ".......OO...OO......",
    "......OPPO.OPPO.....",
    "......OPPO.OPPO.....",
    "......OBBO.OBBO.....",
    ".......OBBBBBBO.....",
    "......OBBBBBBBBO....",
    "......OBBBBBBEBO....",
    ".....OBBBBBBBBNBO...",
    "..OO.OBBBBBBBBBBO...",
    ".OBBOOBBBBBBBBBO....",
    ".OBBBBBBBBBBBBBO....",
    "..OOBBBBBBBBBBO.....",
    "....OBBBBBBBBBO.....",
    "....OBBO...OBBO.....",
    "....OOO.....OOO.....",
]

# Cozy round "Bunny Loaf" pose when sleeping/resting
BUNNY_LOAF = [
    "....................",
    "....................",
    "......OO...OO.......",
    ".....OPPO.OPPO......",
    "......OBBOOBBO......",
    ".....OBBBBBBBBO.....",
    "....OBBBBBBBBEBO....",
    "...OBBBBBBBBBBNBO...",
    "..OBBBBBBBBBBBBBO...",
    ".OBBBBBBBBBBBBBBBO..",
    ".OBBBBBBBBBBBBBBBO..",
    "..OOOOOOOOOOOOOOO...",
    "....................",
    "....................",
    "....................",
]

BREEDS = {
    "Snowball White": {"O": QColor(58, 52, 68), "B": QColor(250, 248, 255), "P": QColor(255, 175, 198), "E": QColor(36, 28, 44), "N": QColor(255, 130, 165)},
    "Caramel Lop":    {"O": QColor(68, 42, 28), "B": QColor(218, 158, 98),  "P": QColor(245, 170, 175), "E": QColor(32, 22, 18), "N": QColor(235, 115, 135)},
    "Oreo Dutch":     {"O": QColor(30, 32, 42), "B": QColor(56, 60, 74),    "P": QColor(245, 165, 185), "E": QColor(20, 20, 28), "N": QColor(255, 135, 165)},
    "Strawberry Cream":{"O": QColor(88, 48, 66),"B": QColor(255, 226, 236), "P": QColor(255, 140, 178), "E": QColor(52, 28, 42), "N": QColor(245, 95, 145)},
}

def draw_pixel_bunny(painter: QPainter, px_size: int = 3, breed: str = "Snowball White", loaf: bool = False, happy: bool = False, nose_twitch: bool = False, golden: bool = False):
    grid = BUNNY_LOAF if loaf else BUNNY_SPRITE
    pal = BREEDS.get(breed, BREEDS["Snowball White"])
    w = len(grid[0]) * px_size
    h = len(grid) * px_size
    ox, oy = -w // 2, -h // 2
    painter.setPen(Qt.PenStyle.NoPen)

    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == ".":
                continue
            col = pal[ch]
            if golden and ch == "B":
                col = QColor(255, 232, 125)
            if breed == "Oreo Dutch" and ch == "B" and (c >= 12 or r in (8, 9)):
                col = QColor(248, 248, 252)
            if ch == "E" and (loaf or happy):
                col = pal["B"] if not golden else QColor(255, 232, 125)
            ny_off = -1 if (ch == "N" and nose_twitch) else 0
            painter.fillRect(ox + c * px_size, oy + r * px_size + ny_off, px_size, px_size, col)

    # Cute eye expressions
    eye_r = 6 if loaf else 6
    eye_c = 13
    if loaf:
        painter.fillRect(ox + eye_c * px_size, oy + eye_r * px_size + 1, px_size * 2, 2, pal["O"])
    elif happy:
        painter.fillRect(ox + eye_c * px_size, oy + eye_r * px_size, px_size, px_size, pal["O"])
        painter.fillRect(ox + (eye_c + 1) * px_size, oy + (eye_r - 1) * px_size, px_size, px_size, pal["O"])

class CarrotPatchWidget(QWidget):
    """4-stage taskbar carrot crop: 0=Seeds, 1=Sprouts, 2=Leafy, 3=Ripe Carrot (or Golden Carrot!)."""
    def __init__(self, x: int, floor_bottom: int, on_remove_cb):
        super().__init__()
        self.on_remove_cb = on_remove_cb
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(42, 44)
        self.move(x - 21, floor_bottom - 42)
        self.growth = 0.0       # 0.0 -> 100.0 (ripe at >= 100)
        self.watered = False
        self.golden = (random.random() < 0.22)
        self.show()

    def center_x(self):
        return self.pos().x() + 21

    def stage(self):
        if self.growth < 30:
            return 0
        elif self.growth < 65:
            return 1
        elif self.growth < 100:
            return 2
        return 3

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if not self.watered and self.stage() < 3:
                self.watered = True
                play_water()
                self.update()
        elif event.button() == Qt.MouseButton.RightButton:
            self.on_remove_cb(self)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        st = self.stage()

        # Dirt mound
        soil_c = QColor(92, 58, 36) if self.watered else QColor(138, 92, 58)
        p.fillRect(5, 32, 32, 10, QColor(58, 36, 22))
        p.fillRect(7, 30, 28, 10, soil_c)

        if st == 0:
            # Tiny planted seeds
            p.fillRect(14, 28, 3, 3, QColor(235, 205, 135))
            p.fillRect(24, 28, 3, 3, QColor(235, 205, 135))
        elif st == 1:
            # Green sprouts
            p.fillRect(15, 22, 3, 8, QColor(85, 195, 85))
            p.fillRect(23, 21, 3, 9, QColor(85, 195, 85))
        elif st == 2:
            # Leafy green carrot tops
            p.fillRect(16, 14, 10, 16, QColor(65, 185, 75))
            p.fillRect(12, 16, 6, 8, QColor(95, 215, 95))
            p.fillRect(24, 16, 6, 8, QColor(95, 215, 95))
        else:
            # Ripe Orange (or Golden!) Carrot peeking out of the soil!
            body_c = QColor(255, 215, 55) if self.golden else QColor(255, 132, 36)
            hi_c = QColor(255, 248, 175) if self.golden else QColor(255, 178, 85)
            p.fillRect(15, 6, 12, 12, QColor(58, 185, 72))
            p.fillRect(12, 8, 5, 7, QColor(88, 215, 95))
            p.fillRect(25, 8, 5, 7, QColor(88, 215, 95))
            p.fillRect(15, 17, 12, 14, body_c)
            p.fillRect(17, 20, 4, 9, hi_c)

class BurrowHoleWidget(QWidget):
    """Dirt burrow hole on the taskbar that the bunny can dive into and pop out of!"""
    def __init__(self, x: int, floor_bottom: int, on_remove_cb):
        super().__init__()
        self.on_remove_cb = on_remove_cb
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(52, 24)
        self.move(x - 26, floor_bottom - 22)
        self.show()

    def center_x(self):
        return self.pos().x() + 26

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            self.on_remove_cb(self)

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(4, 10, 44, 12, QColor(128, 84, 52))
        p.fillRect(10, 6, 32, 12, QColor(36, 22, 16))
        p.fillRect(2, 14, 10, 8, QColor(156, 108, 72))
        p.fillRect(40, 14, 10, 8, QColor(156, 108, 72))

class CarrotMeadowGame(QWidget):
    """Pac-Man-style Carrot Meadow arcade mini-game where Bunny collects carrots & dodges crows/foxes!"""
    def __init__(self, breed: str, on_exit_cb):
        super().__init__()
        self.breed = breed
        self.on_exit_cb = on_exit_cb
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        geom = QApplication.primaryScreen().availableGeometry()
        self.setGeometry(geom)

        self.cell = 46
        self.cols = max(13, geom.width() // self.cell)
        self.rows = max(9, geom.height() // self.cell)
        self.ox = (geom.width() - self.cols * self.cell) // 2
        self.oy = (geom.height() - self.rows * self.cell) // 2

        self.score, self.golden_timer, self.stun_timer, self.frame = 0, 0, 0, 0
        self.dir_x, self.dir_y, self.next_dx, self.next_dy, self.facing_right = 1, 0, 1, 0, True
        self._build_meadow()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.step_game)
        self.timer.start(30)

    def _build_meadow(self):
        self.hedges, self.carrots, self.golden_carrots = set(), set(), set()
        mid_c, mid_r = self.cols // 2, self.rows // 2
        for r in range(self.rows):
            for c in range(self.cols):
                if r == 0 or r == self.rows - 1 or c == 0 or c == self.cols - 1:
                    self.hedges.add((c, r))
                elif (c % 4 == 2 and r % 3 == 2) and abs(c - mid_c) > 2 and not (c <= 3 and r <= 3):
                    self.hedges.add((c, r))
                elif abs(c - mid_c) <= 1 and abs(r - mid_r) <= 1:
                    continue
                else:
                    self.carrots.add((c, r))
        for corner in [(1, 1), (self.cols - 2, 1), (1, self.rows - 2), (self.cols - 2, self.rows - 2)]:
            self.carrots.discard(corner)
            if corner != (1, 1):
                self.golden_carrots.add(corner)
        self.bx, self.by = 1.0, 1.0
        self.critters = [
            {"x": float(mid_c - 1), "y": float(mid_r), "dx": 0, "dy": -1, "color": QColor(235, 110, 40)},
            {"x": float(mid_c), "y": float(mid_r), "dx": 0, "dy": -1, "color": QColor(65, 65, 85)},
            {"x": float(mid_c + 1), "y": float(mid_r), "dx": 0, "dy": -1, "color": QColor(185, 85, 195)},
        ]

    def _can_move(self, gx, gy):
        return (int(round(gx)), int(round(gy))) not in self.hedges

    def keyPressEvent(self, event):
        k = event.key()
        if k == Qt.Key.Key_Escape:
            self.exit_game()
        elif k in (Qt.Key.Key_Left, Qt.Key.Key_A):
            self.next_dx, self.next_dy = -1, 0
        elif k in (Qt.Key.Key_Right, Qt.Key.Key_D):
            self.next_dx, self.next_dy = 1, 0
        elif k in (Qt.Key.Key_Up, Qt.Key.Key_W):
            self.next_dx, self.next_dy = 0, -1
        elif k in (Qt.Key.Key_Down, Qt.Key.Key_S):
            self.next_dx, self.next_dy = 0, 1

    def exit_game(self):
        self.timer.stop()
        self.close()
        if self.on_exit_cb:
            self.on_exit_cb(self.score)

    def step_game(self):
        self.frame += 1
        if self.golden_timer > 0:
            self.golden_timer -= 1
        if self.stun_timer > 0:
            self.stun_timer -= 1
            self.update()
            return

        spd = 0.115 if self.golden_timer > 0 else 0.095
        cx, cy = round(self.bx), round(self.by)
        if abs(self.bx - cx) < 0.18 and abs(self.by - cy) < 0.18:
            if self._can_move(cx + self.next_dx, cy + self.next_dy):
                self.dir_x, self.dir_y = self.next_dx, self.next_dy
            if not self._can_move(cx + self.dir_x, cy + self.dir_y):
                self.dir_x, self.dir_y = 0, 0
        if self.dir_x != 0:
            self.facing_right = (self.dir_x > 0)
        self.bx += self.dir_x * spd
        self.by += self.dir_y * spd

        cell_pos = (int(round(self.bx)), int(round(self.by)))
        if cell_pos in self.carrots:
            self.carrots.remove(cell_pos)
            self.score += 10
            play_crunch()
        if cell_pos in self.golden_carrots:
            self.golden_carrots.remove(cell_pos)
            self.score += 50
            self.golden_timer = 260
            play_golden_carrot()
        if not self.carrots and not self.golden_carrots:
            self._build_meadow()

        for cr in self.critters:
            fx, fy = round(cr["x"]), round(cr["y"])
            if abs(cr["x"] - fx) < 0.16 and abs(cr["y"] - fy) < 0.16:
                opts = [(math.hypot((fx + dx) - self.bx, (fy + dy) - self.by), dx, dy)
                        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]
                        if (dx, dy) != (-cr["dx"], -cr["dy"]) and self._can_move(fx + dx, fy + dy)]
                if not opts:
                    opts = [(0, dx, dy) for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)] if self._can_move(fx + dx, fy + dy)]
                if opts:
                    opts.sort(key=lambda item: item[0], reverse=(self.golden_timer > 0))
                    cr["dx"], cr["dy"] = opts[0][1], opts[0][2]
            c_spd = 0.045 if self.golden_timer > 0 else 0.065
            cr["x"] += cr["dx"] * c_spd
            cr["y"] += cr["dy"] * c_spd
            if math.hypot(cr["x"] - self.bx, cr["y"] - self.by) < 0.65:
                if self.golden_timer > 0:
                    cr["x"], cr["y"] = float(self.cols // 2), float(self.rows // 2)
                    self.score += 200
                    play_binky()
                else:
                    self.stun_timer = 65
                    self.bx, self.by = 1.0, 1.0
                    play_loaf_nap()
                    break
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        p.fillRect(self.rect(), QColor(18, 36, 22, 95))
        for (c, r) in self.hedges:
            wx, wy, sz = self.ox + c * self.cell + 4, self.oy + r * self.cell + 4, self.cell - 8
            p.fillRect(wx, wy, sz, sz, QColor(56, 138, 68, 165))
            p.setPen(QPen(QColor(135, 225, 125, 200), 2))
            p.drawRect(wx, wy, sz, sz)
            p.setPen(Qt.PenStyle.NoPen)
        for (c, r) in self.carrots:
            bx, by = self.ox + c * self.cell + self.cell // 2, self.oy + r * self.cell + self.cell // 2
            p.fillRect(bx - 3, by - 7, 6, 4, QColor(75, 205, 85))
            p.fillRect(bx - 4, by - 3, 8, 9, QColor(255, 135, 38))
        for (c, r) in self.golden_carrots:
            bx, by = self.ox + c * self.cell + self.cell // 2, self.oy + r * self.cell + self.cell // 2
            p.fillRect(bx - 5, by - 10, 10, 5, QColor(95, 235, 105))
            p.fillRect(bx - 6, by - 5, 12, 13, QColor(255, 218, 55))
        for cr in self.critters:
            fx, fy = int(self.ox + cr["x"] * self.cell + self.cell // 2), int(self.oy + cr["y"] * self.cell + self.cell // 2)
            col = QColor(135, 195, 255) if self.golden_timer > 0 else cr["color"]
            p.fillRect(fx - 11, fy - 9, 22, 18, col)
            p.fillRect(fx - 6, fy - 4, 4, 4, QColor(255, 255, 255))
            p.fillRect(fx + 2, fy - 4, 4, 4, QColor(255, 255, 255))
        sx, sy = self.ox + self.bx * self.cell + self.cell // 2, self.oy + self.by * self.cell + self.cell // 2
        p.save()
        p.translate(sx, sy)
        if not self.facing_right:
            p.scale(-1, 1)
        draw_pixel_bunny(p, px_size=2, breed=self.breed, loaf=(self.stun_timer > 0), golden=(self.golden_timer > 0))
        p.restore()
        p.fillRect(self.ox + 16, self.oy + 10, 470, 32, QColor(22, 42, 26, 220))
        p.setPen(QColor(240, 255, 240))
        status = "SUPER GOLDEN BUNNY!" if self.golden_timer > 0 else "Arrow Keys / WASD  |  ESC to Exit"
        p.drawText(self.ox + 26, self.oy + 31, f"CARROT MEADOW DASH  |  Score: {self.score}  |  {status}")

class BunnyPet(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMouseTracking(True)
        self.resize(220, 170)

        self.frame = 0
        self.breed = "Snowball White"
        self.state = "hopping"  # hopping, binky, zoomies, loaf, falling, digging
        self.state_timer = 0
        self.dir = 1
        self.facing_right = True
        self.hop_phase = 0.0
        self.vy = 0.0
        self.dragging = False
        self.drag_offset = QPoint()

        self.pet_timer = 0
        self.pet_rubs = 0
        self.last_mouse = None
        self.carrots_eaten = 0
        self.golden_timer = 0
        self.burrow_cooldown = 0

        self.patches = []
        self.burrows = []
        self.particles = []
        self.mini_game = None

        layout = QVBoxLayout()
        self.bubble = QLabel("")
        self.bubble.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.bubble.setFixedHeight(32)
        self.bubble.setStyleSheet(
            "background-color: rgba(255, 250, 245, 238); color: #4a2e22;"
            "border: 2px solid #f2a2b8; border-radius: 10px; padding: 4px 8px;"
            "font-family: Arial; font-size: 11px; font-weight: bold;"
        )
        self.bubble.hide()
        layout.addWidget(self.bubble)
        layout.addStretch()
        self.setLayout(layout)

        self._setup_tray()
        avail = QApplication.primaryScreen().availableGeometry()
        self.move(avail.width() // 2 - 110, self.floor_y())

        self.tick_timer = QTimer(self)
        self.tick_timer.timeout.connect(self.tick)
        self.tick_timer.start(30)

        self.ai_timer = QTimer(self)
        self.ai_timer.timeout.connect(self.autonomous_step)
        self.ai_timer.start(6500)

    def floor_y(self):
        return QApplication.primaryScreen().availableGeometry().bottom() - 134

    def say(self, text, ms=2500):
        if not hasattr(self, "_hide_t"):
            self._hide_t = QTimer(self)
            self._hide_t.setSingleShot(True)
            self._hide_t.timeout.connect(self.bubble.hide)
        self._hide_t.stop()
        self.bubble.setText(text)
        self.bubble.show()
        self._hide_t.start(ms)

    def _setup_tray(self):
        pix = QPixmap(32, 32)
        pix.fill(Qt.GlobalColor.transparent)
        p = QPainter(pix)
        p.translate(16, 18)
        draw_pixel_bunny(p, px_size=1, breed=self.breed)
        p.end()

        self.tray = QSystemTrayIcon(QIcon(pix), self)
        self.menu = QMenu()

        game_act = QAction("Play Carrot Meadow Dash (Mini-Game)", self.menu)
        game_act.triggered.connect(self.launch_mini_game)
        self.menu.addAction(game_act)
        self.menu.addSeparator()

        plant_act = QAction("Plant Carrot Patch Here (Click Patch to Water)", self.menu)
        plant_act.triggered.connect(self.plant_carrot_here)
        self.menu.addAction(plant_act)

        water_all_act = QAction("Water All Carrot Patches (2x Growth)", self.menu)
        water_all_act.triggered.connect(self.water_all_patches)
        self.menu.addAction(water_all_act)

        burrow_act = QAction("Dig Burrow Hole Here", self.menu)
        burrow_act.triggered.connect(self.dig_burrow_here)
        self.menu.addAction(burrow_act)

        clear_farm_act = QAction("Clear Garden & Burrows", self.menu)
        clear_farm_act.triggered.connect(self.clear_garden)
        self.menu.addAction(clear_farm_act)
        self.menu.addSeparator()

        tricks_menu = QMenu("Bunny Tricks", self.menu)
        for label, st, msg in [
            ("Joyful Binky Jump!", "binky", "*Binky!!*"),
            ("Bunny Zoomies!", "zoomies", "*Zoom zoom!*"),
            ("Cozy Bunny Loaf (Nap)", "loaf", "*Loaf mode... Zzz...*"),
            ("Wake Up & Hop", "hopping", "*Twitch twitch!*"),
        ]:
            act = QAction(label, tricks_menu)
            act.triggered.connect(lambda checked=False, s=st, m=msg: self.trigger_trick(s, m))
            tricks_menu.addAction(act)
        self.menu.addMenu(tricks_menu)

        breed_menu = QMenu("Bunny Coat Style", self.menu)
        for bname in BREEDS:
            act = QAction(bname, breed_menu)
            act.triggered.connect(lambda checked=False, bn=bname: self.set_breed(bn))
            breed_menu.addAction(act)
        self.menu.addMenu(breed_menu)

        self.menu.addSeparator()
        quit_act = QAction("Exit Bunny", self.menu)
        quit_act.triggered.connect(self.quit_app)
        self.menu.addAction(quit_act)

        self.tray.setContextMenu(self.menu)
        self.tray.show()

    def set_breed(self, breed_name):
        self.breed = breed_name
        play_bunny_squeak()
        self.say(f"*{breed_name}!*", 2000)

    def trigger_trick(self, state_name, msg):
        self.state = state_name
        self.state_timer = 65 if state_name in ("binky", "zoomies") else 0
        if state_name == "binky":
            self.vy = -10.5
            play_binky()
            for _ in range(7):
                self._spawn_particle(110, 100, random.uniform(-2.5, 2.5), random.uniform(-3.5, -1.0), "heart", 26)
        elif state_name == "zoomies":
            play_binky()
        elif state_name == "loaf":
            play_loaf_nap()
        elif state_name == "hopping":
            self.carrots_eaten = 0
            play_bunny_squeak()
        self.say(msg, 2400)

    def plant_carrot_here(self):
        avail = QApplication.primaryScreen().availableGeometry()
        cx = max(50, min(avail.width() - 50, self.pos().x() + 110))
        patch = CarrotPatchWidget(cx, avail.bottom(), on_remove_cb=self._remove_patch)
        self.patches.append(patch)
        self.raise_()
        play_dig()
        self.say("*Planted carrot seeds! Click patch to water!*", 2600)

    def _remove_patch(self, p: CarrotPatchWidget):
        if p in self.patches:
            self.patches.remove(p)
        p.close()

    def water_all_patches(self):
        if not self.patches:
            return
        for p in self.patches:
            p.watered = True
            p.update()
        play_water()
        self.say("*Watered all carrots! Growing fast!*", 2200)

    def dig_burrow_here(self):
        avail = QApplication.primaryScreen().availableGeometry()
        cx = max(60, min(avail.width() - 60, self.pos().x() + 110))
        hole = BurrowHoleWidget(cx, avail.bottom(), on_remove_cb=self._remove_burrow)
        self.burrows.append(hole)
        self.raise_()
        play_dig()
        for _ in range(8):
            self._spawn_particle(110, 128, random.uniform(-3, 3), random.uniform(-4, -1), "dirt", 20)
        self.say("*Dug a burrow hole!*", 2200)

    def _remove_burrow(self, h: BurrowHoleWidget):
        if h in self.burrows:
            self.burrows.remove(h)
        h.close()

    def clear_garden(self):
        for p in list(self.patches):
            p.close()
        self.patches.clear()
        for h in list(self.burrows):
            h.close()
        self.burrows.clear()

    def launch_mini_game(self):
        self.hide()
        for p in self.patches:
            p.hide()
        for h in self.burrows:
            h.hide()
        play_golden_carrot()
        self.mini_game = CarrotMeadowGame(breed=self.breed, on_exit_cb=self._on_game_closed)
        self.mini_game.show()
        self.mini_game.activateWindow()

    def _on_game_closed(self, score):
        self.show()
        for p in self.patches:
            p.show()
        for h in self.burrows:
            h.show()
        self.state = "hopping"
        play_bunny_squeak()
        self.say(f"*Bunny scored {score} pts!*", 3200)

    def _spawn_particle(self, x, y, vx, vy, kind="heart", life=25):
        self.particles.append({"x": x, "y": y, "vx": vx, "vy": vy, "kind": kind, "life": life, "max": life})

    def autonomous_step(self):
        if self.dragging:
            return
        if self.state == "loaf":
            # Stay napping if carrots are still growing and tummy was full, otherwise wake up!
            if self.carrots_eaten >= 4 and self.patches:
                return
            if random.random() < 0.5:
                self.carrots_eaten = 0
                self.state = "hopping"
                play_bunny_squeak()
                self.say("*Big bunny stretch!*")
            return

        if self.state != "hopping":
            return

        ripe = [p for p in self.patches if p.stage() == 3]
        if ripe:
            return

        choice = random.choices(["hop", "binky", "zoomies", "loaf", "flip", "plant"], weights=[44, 15, 12, 12, 10, 7])[0]
        if choice == "flip":
            self.dir *= -1
            self.facing_right = (self.dir > 0)
        elif choice == "plant" and len(self.patches) < 4:
            self.plant_carrot_here()
        elif choice != "hop":
            msg = {"binky": "*Binky jump!*", "zoomies": "*Bunny zoomies!*", "loaf": "*Loaf nap... Zzz...*"}[choice]
            self.trigger_trick(choice, msg)

    def tick(self):
        self.frame += 1
        if self.pet_timer > 0:
            self.pet_timer -= 1
        if self.golden_timer > 0:
            self.golden_timer -= 1
        if self.burrow_cooldown > 0:
            self.burrow_cooldown -= 1
        if self.state_timer > 0:
            self.state_timer -= 1
            if self.state_timer == 0 and self.state in ("binky", "zoomies"):
                self.state = "hopping"

        avail = QApplication.primaryScreen().availableGeometry()
        floor = self.floor_y()
        x, y = self.pos().x(), self.pos().y()
        bunny_cx = x + 110

        for p in list(self.patches):
            if p.growth < 100.0:
                p.growth = min(100.0, p.growth + (0.36 if p.watered else 0.18))
                if self.frame % 15 == 0:
                    p.update()

        ripe_patches = [p for p in self.patches if p.stage() == 3]
        if ripe_patches and self.state not in ("loaf", "falling"):
            nearest_ripe = min(ripe_patches, key=lambda p: abs(p.center_x() - bunny_cx))
            if abs(nearest_ripe.center_x() - bunny_cx) < 28:
                is_gold = nearest_ripe.golden
                self._remove_patch(nearest_ripe)
                self.carrots_eaten += 1
                if is_gold:
                    self.golden_timer = 240
                    play_golden_carrot()
                    self.trigger_trick("binky", "*GOLDEN CARROT!! Super Binky!*")
                else:
                    play_crunch()
                    for _ in range(7):
                        self._spawn_particle(110, 105, random.uniform(-2, 2), random.uniform(-3, -1), "heart", 24)
                    if self.carrots_eaten >= 4:
                        self.state = "loaf"
                        play_loaf_nap()
                        self.say("*Full belly! Cozy bunny loaf nap... Zzz...*", 4000)
                    else:
                        self.say(f"*Crunch crunch!* ({self.carrots_eaten}/4 carrots!)", 2200)

        for pt in list(self.particles):
            pt["x"] += pt["vx"]
            pt["y"] += pt["vy"]
            if pt["kind"] == "dirt":
                pt["vy"] += 0.35
            pt["life"] -= 1
            if pt["life"] <= 0:
                self.particles.remove(pt)

        if not self.dragging:
            if self.state == "falling":
                self.vy = min(self.vy + 0.65, 12.0)
                ny = min(floor, int(round(y + self.vy)))
                self.move(x, ny)
                if ny >= floor:
                    self.vy = 0.0
                    self.state = "hopping"
            elif self.state == "binky":
                self.vy += 0.65
                ny = min(floor, int(round(y + self.vy)))
                nx = max(10, min(avail.width() - 210, int(round(x + self.dir * 2.4))))
                self.facing_right = (self.dir > 0)
                self.move(nx, ny)
                if ny >= floor and self.vy > 0:
                    self.vy = 0.0
                    self.state = "hopping"
            elif self.state == "loaf":
                if self.frame % 26 == 0:
                    self._spawn_particle(115, 92, 0.3, -0.8, "zzz", 36)
            elif self.state in ("hopping", "zoomies"):
                base_spd = 3.8 if self.state == "zoomies" else (2.4 if ripe_patches else 1.55)
                if ripe_patches:
                    target_p = min(ripe_patches, key=lambda p: abs(p.center_x() - bunny_cx))
                    dx = target_p.center_x() - bunny_cx
                    if abs(dx) > 6:
                        self.dir = 1 if dx > 0 else -1
                self.facing_right = (self.dir > 0)
                nx = int(round(x + self.dir * base_spd))
                if nx >= avail.width() - 200:
                    self.dir = -1
                    self.facing_right = False
                    nx = avail.width() - 200
                elif nx <= -20:
                    self.dir = 1
                    self.facing_right = True
                    nx = -20

                self.hop_phase += 0.32 if self.state == "zoomies" else 0.22
                hop_arc = abs(math.sin(self.hop_phase)) * (14.0 if self.state == "zoomies" else 10.0)
                self.move(nx, int(round(floor - hop_arc)))

                if len(self.burrows) >= 2 and self.burrow_cooldown == 0 and not ripe_patches:
                    entry = next((h for h in self.burrows if abs(h.center_x() - (nx + 110)) < 16), None)
                    if entry and random.random() < 0.06:
                        exit_hole = random.choice([h for h in self.burrows if h != entry])
                        self.burrow_cooldown = 160
                        play_dig()
                        for _ in range(8):
                            self._spawn_particle(110, 125, random.uniform(-3, 3), random.uniform(-3.5, -1), "dirt", 20)
                        self.move(exit_hole.center_x() - 110, floor)
                        self.say("*Popped out of burrow!*", 2000)

        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)

        for pt in self.particles:
            px, py = int(pt["x"]), int(pt["y"])
            if pt["kind"] == "heart":
                p.fillRect(px - 3, py - 3, 6, 6, QColor(255, 115, 160))
            elif pt["kind"] == "dirt":
                p.fillRect(px - 3, py - 3, 5, 5, QColor(138, 92, 58))
            elif pt["kind"] == "zzz":
                p.setPen(QColor(110, 85, 135))
                p.drawText(px, py, "Zzz")

        p.save()
        p.translate(110, 112)
        if not self.facing_right:
            p.scale(-1, 1)
        if self.state == "binky":
            p.rotate(math.sin(self.frame * 0.6) * 24.0)
        squash = math.sin(self.hop_phase) * 0.08 if self.state in ("hopping", "zoomies") else 0.0
        p.scale(1.0 - squash, 1.0 + squash)

        draw_pixel_bunny(
            p,
            px_size=3,
            breed=self.breed,
            loaf=(self.state == "loaf"),
            happy=(self.pet_timer > 0),
            nose_twitch=((self.frame // 8) % 2 == 0),
            golden=(self.golden_timer > 0)
        )
        p.restore()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
            self.trigger_trick("binky", "*Happy Binky!*")

    def mouseMoveEvent(self, event):
        pos = event.globalPosition().toPoint()
        if self.dragging:
            self.move(pos - self.drag_offset)
        else:
            if self.last_mouse is not None and 3 < (pos - self.last_mouse).manhattanLength() < 45:
                self.pet_rubs += 1
                self.pet_timer = 15
                if self.pet_rubs >= 15:
                    self.pet_rubs = 0
                    play_bunny_squeak()
                    for _ in range(5):
                        self._spawn_particle(110 + random.randint(-15, 15), 85, random.uniform(-1, 1), -1.8, "heart", 24)
                    self.say("*Happy bunny purr!*", 2200)
            self.last_mouse = pos

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.dragging:
            self.dragging = False
            if self.pos().y() < self.floor_y() - 8:
                self.state = "falling"
                self.vy = 0.0
            else:
                self.state = "hopping"

    def contextMenuEvent(self, event):
        self.menu.exec(event.globalPos())

    def quit_app(self):
        self.clear_garden()
        self.tray.hide()
        QApplication.instance().quit()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    server_name = "bunny_desktop_pet_single_instance"
    probe = QLocalSocket()
    probe.connectToServer(server_name)
    if probe.waitForConnected(150):
        sys.exit(0)

    QLocalServer.removeServer(server_name)
    lock_server = QLocalServer()
    lock_server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
    lock_server.listen(server_name)

    bunny = BunnyPet()
    if not os.path.exists("bunny_icon.png"):
        icon_img = QImage(128, 128, QImage.Format.Format_RGBA8888)
        icon_img.fill(Qt.GlobalColor.transparent)
        ip = QPainter(icon_img)
        ip.translate(64, 68)
        draw_pixel_bunny(ip, px_size=5, breed="Snowball White")
        ip.end()
        icon_img.save("bunny_icon.png", "PNG")

    bunny.show()
    play_bunny_squeak()
    bunny.say("*Twitch twitch!* (Right-click to plant carrots, dig burrows & play!)")
    sys.exit(app.exec())
