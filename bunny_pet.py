import os
import sys
import math
import random
from PyQt6.QtWidgets import (
    QApplication, QWidget, QMenu, QSystemTrayIcon
)
from PyQt6.QtCore import Qt, QTimer, QPoint
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QPixmap, QIcon, QAction, QImage, QCursor
)
from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from bunny_sound import (
    play_bunny_squeak, play_binky, play_crunch, play_dig,
    play_water, play_golden_carrot, play_loaf_nap, play_bunny_thump
)

BUNNY_POSES = {
    "idle": [
        "........OOO.OOO....",
        ".......OPPOOPPO....",
        ".......OPPOOPPO....",
        ".......OPPOOPPO....",
        "......OBBBBBBBBO...",
        "......OBBBEBBBEBO..",
        ".OOO..OBBBEBBBEBO..",
        "OBBBO.OBBBBBBEBBBO.",
        "OBBBOOBBBBBBBBBBO..",
        ".OOOBBBBBBBBBBBO...",
        "..OBBBBBBBBBBBBO...",
        "..OBBBO.OBBO.OBBO..",
        "...OOOOOOOOOOOOO...",
        "...................",
    ],
    "annoyed": [
        "........OOO.OOO....",
        ".......OPPOOPPO....",
        ".......OPPOOPPO....",
        ".......OPPOOPPO....",
        "......OBBBBBBBBO...",
        "......OBBBEBBBEBO..",
        ".OOO..OBBBEBBBEBO..",
        "OBBBO.OBBBBBBEBBBO.",
        "OBBBOOBBBBBBBBBBO..",
        ".OOOBBBBBBBBBBBO...",
        "..OBBBBBBBBBBBBO...",
        "..OBBBO.OBBO.OBBO..",
        "...OOOOOOOOOOOOO...",
        "...................",
    ],
    "hop": [
        "........OOO.OOO....",
        ".......OPPOOPPO....",
        ".......OPPOOPPO....",
        ".......OPPOOPPO....",
        "......OBBBBBBBBO...",
        "......OBBBEBBBEBO..",
        ".OOO..OBBBEBBBEBO..",
        "OBBBO.OBBBBBBEBBBO.",
        "OBBBOOBBBBBBBBBBO..",
        ".OOOBBBBBBBBBBBO...",
        "..OBBBBBBBBBBBBO...",
        ".OOBBO.OOBO.OOBBO..",
        "OOOO...OOO...OOOO..",
        "...................",
    ],
    "loaf": [
        "...................",
        "........OOO.OOO....",
        ".......OPPOOPPO....",
        ".......OPPOOPPO....",
        "......OBBBBBBBBO...",
        "......OBBEEBBBEEO..",
        ".OOO..OBBBBBBEBBBO.",
        "OBBBO.OBBBBBBBBBBO.",
        "OBBBOOBBBBBBBBBBO..",
        ".OOOBBBBBBBBBBBBO..",
        "..OOOOOOOOOOOOOO...",
        "...................",
        "...................",
        "...................",
    ],
    "upright": [
        "........OOO.OOO....",
        ".......OPPOOPPO....",
        ".......OPPOOPPO....",
        ".......OPPOOPPO....",
        "......OBBBBBBBBO...",
        "......OBBBEBBBEBO..",
        "......OBBBEBBBEBO..",
        "......OBBBBBBEBBBO.",
        ".......OBBBBBBBBO..",
        "......OBBBBBBBBBO..",
        ".OOO..OBBBBBOBBBO..",
        "OBBBO.OBBBBBOBBBO..",
        ".OOOBBBBBBBBBBOO...",
        "....OBBO...OBBO....",
        "....OOOO...OOOO....",
    ],
    "eat": [
        "........OOO.OOO....",
        ".......OPPOOPPO....",
        ".......OPPOOPPO....",
        ".......OPPOOPPO....",
        "......OBBBBBBBBO...",
        "......OBBBEBBBEBO..",
        "......OBBBEBBBEBO..",
        "......OBBBBBBEBBBO.",
        ".......OBBBBBBBBO..",
        "......OBBBCBBBBBO..",
        ".OOO..OBBOCCCOBBBO.",
        "OBBBO.OBBOCCCOBBBO.",
        ".OOOBBBBBBOCCOBBO..",
        "....OBBO...OBBO....",
        "....OOOO...OOOO....",
    ],
    "love": [
        "........OOO.OOO....",
        ".......OPPOOPPO....",
        ".......OPPOOPPO....",
        ".......OPPOOPPO....",
        "......OBBBBBBBBO...",
        "......OBBBEBBBEBO..",
        "......OBBBEBBBEBO..",
        "......OBPPBBBEPPBO.",
        ".......OBBBBBBBBO..",
        "......OBBHHBBHHBO..",
        ".OOO..OBBOHHHHHOBO.",
        "OBBBO.OBBBOBHHHOBO.",
        ".OOOBBBBBBBOBHOBO..",
        "....OBBO...OBBO....",
        "....OOOO...OOOO....",
    ],
}

BREEDS = {
    "Snowball White":  {"O": QColor(28, 34, 48), "B": QColor(250, 250, 255), "P": QColor(248, 165, 192), "E": QColor(24, 28, 40), "C": QColor(255, 138, 38), "H": QColor(242, 110, 172)},
    "Caramel Lop":     {"O": QColor(54, 34, 24), "B": QColor(222, 162, 102), "P": QColor(245, 165, 175), "E": QColor(28, 20, 16), "C": QColor(255, 138, 38), "H": QColor(242, 110, 172)},
    "Oreo Dutch":      {"O": QColor(24, 26, 36), "B": QColor(58, 62, 78),    "P": QColor(245, 165, 185), "E": QColor(18, 20, 28), "C": QColor(255, 138, 38), "H": QColor(242, 110, 172)},
    "Strawberry Cream":{"O": QColor(78, 42, 58), "B": QColor(255, 228, 238), "P": QColor(255, 135, 175), "E": QColor(46, 24, 36), "C": QColor(255, 138, 38), "H": QColor(242, 90, 155)},
}

def draw_pixel_bunny(painter: QPainter, px_size: int = 3, breed: str = "Snowball White", loaf: bool = False, happy: bool = False, golden: bool = False, pose: str = None):
    if pose is None:
        pose = "loaf" if loaf else ("love" if happy else "idle")
    grid = BUNNY_POSES.get(pose, BUNNY_POSES["idle"])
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
            if breed == "Oreo Dutch" and ch == "B" and (c <= 9 or r <= 7):
                col = QColor(248, 248, 254)
            painter.fillRect(ox + c * px_size, oy + r * px_size, px_size, px_size, col)
    if pose == "annoyed":
        painter.fillRect(ox + 9 * px_size, oy + 4 * px_size, px_size * 3, px_size, QColor(235, 45, 55))
        painter.fillRect(ox + 10 * px_size, oy + 3 * px_size, px_size, px_size * 3, QColor(235, 45, 55))
        painter.fillRect(ox + 10 * px_size, oy + 5 * px_size, px_size * 2, px_size, pal["O"])
        painter.fillRect(ox + 14 * px_size, oy + 5 * px_size, px_size * 2, px_size, pal["O"])

def snap_to_screen_edge(gx: int, gy: int):
    avail = QApplication.primaryScreen().availableGeometry()
    d_bot = abs(avail.bottom() - gy)
    d_top = abs(gy - avail.top())
    d_left = abs(gx - avail.left())
    d_right = abs(avail.right() - gx)
    m = min(d_bot, d_top, d_left, d_right)
    if m == d_bot:
        return "bottom", max(45, min(avail.width() - 45, gx)), avail.bottom()
    elif m == d_right:
        return "right", avail.right(), max(55, min(avail.bottom() - 55, gy))
    elif m == d_top:
        return "top", max(45, min(avail.width() - 45, gx)), avail.top()
    else:
        return "left", avail.left(), max(55, min(avail.bottom() - 55, gy))

class CarrotPatchWidget(QWidget):
    def __init__(self, edge: str, sx: int, sy: int, on_remove_cb):
        super().__init__()
        self.edge = edge
        self.on_remove_cb = on_remove_cb
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(44, 44)
        offsets = {"bottom": (-22, -42), "top": (-22, 0), "right": (-42, -22), "left": (0, -22)}
        ox, oy = offsets[edge]
        self.move(sx + ox, sy + oy)
        self.growth = 0.0
        self.spoil_life = 850
        self.max_spoil = 850
        self.watered = False
        self.golden = (random.random() < 0.22)
        self.show()

    def center_pos(self):
        return self.pos().x() + 22, self.pos().y() + 22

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
            self.on_remove_cb(self, annoyed=True)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        st = self.stage()
        if st == 3:
            ratio = max(0.0, self.spoil_life / float(self.max_spoil))
            p.setPen(QPen(QColor(125, 235, 95) if ratio > 0.35 else QColor(255, 85, 65), 2))
            p.drawArc(3, 3, 38, 38, 90 * 16, int(-ratio * 360 * 16))

        p.save()
        p.translate(22, 22)
        rot = {"bottom": 0.0, "right": -90.0, "top": 180.0, "left": 90.0}[self.edge]
        p.rotate(rot)
        p.translate(-21, -22)
        p.setPen(Qt.PenStyle.NoPen)

        soil_c = QColor(92, 58, 36) if self.watered else QColor(138, 92, 58)
        p.fillRect(5, 32, 32, 10, QColor(58, 36, 22))
        p.fillRect(7, 30, 28, 10, soil_c)

        if st == 0:
            p.fillRect(14, 28, 3, 3, QColor(235, 205, 135))
            p.fillRect(24, 28, 3, 3, QColor(235, 205, 135))
        elif st == 1:
            p.fillRect(15, 22, 3, 8, QColor(85, 195, 85))
            p.fillRect(23, 21, 3, 9, QColor(85, 195, 85))
        elif st == 2:
            p.fillRect(16, 14, 10, 16, QColor(65, 185, 75))
            p.fillRect(12, 16, 6, 8, QColor(95, 215, 95))
            p.fillRect(24, 16, 6, 8, QColor(95, 215, 95))
        else:
            body_c = QColor(255, 215, 55) if self.golden else QColor(255, 132, 36)
            hi_c = QColor(255, 248, 175) if self.golden else QColor(255, 178, 85)
            p.fillRect(15, 6, 12, 12, QColor(58, 185, 72))
            p.fillRect(12, 8, 5, 7, QColor(88, 215, 95))
            p.fillRect(25, 8, 5, 7, QColor(88, 215, 95))
            p.fillRect(15, 17, 12, 14, body_c)
            p.fillRect(17, 20, 4, 9, hi_c)
        p.restore()

class BurrowHoleWidget(QWidget):
    def __init__(self, edge: str, sx: int, sy: int, on_remove_cb):
        super().__init__()
        self.edge = edge
        self.on_remove_cb = on_remove_cb
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(52, 52)
        offsets = {"bottom": (-26, -36), "top": (-26, -16), "right": (-36, -26), "left": (-16, -26)}
        ox, oy = offsets[edge]
        self.move(sx + ox, sy + oy)
        self.show()

    def center_pos(self):
        return self.pos().x() + 26, self.pos().y() + 26

    def mousePressEvent(self, event):
        if event.button() in (Qt.MouseButton.LeftButton, Qt.MouseButton.RightButton):
            self.on_remove_cb(self)

    def paintEvent(self, event):
        p = QPainter(self)
        p.translate(26, 26)
        rot = {"bottom": 0.0, "right": -90.0, "top": 180.0, "left": 90.0}[self.edge]
        p.rotate(rot)
        p.translate(-26, -12)
        p.fillRect(4, 10, 44, 12, QColor(128, 84, 52))
        p.fillRect(10, 6, 32, 12, QColor(36, 22, 16))
        p.fillRect(2, 14, 10, 8, QColor(156, 108, 72))
        p.fillRect(40, 14, 10, 8, QColor(156, 108, 72))

class GardenPlacer(QWidget):
    def __init__(self, on_place_cb):
        super().__init__()
        self.on_place_cb = on_place_cb
        self.mode = "carrot"
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setGeometry(QApplication.primaryScreen().availableGeometry())
        self.setCursor(Qt.CursorShape.CrossCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def start(self, mode: str):
        self.mode = mode
        self.show()
        self.raise_()
        self.activateWindow()
        self.setFocus()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.hide()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.globalPosition().toPoint()
            self.on_place_cb(self.mode, pos.x(), pos.y())
        elif event.button() == Qt.MouseButton.RightButton:
            self.hide()

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(0, 0, 0, 1))

class CarrotMeadowGame(QWidget):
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
        self.resize(160, 140)

        self.frame = 0
        self.breed = "Snowball White"
        self.state = "hopping"
        self.surface_edge = "bottom"
        self.state_timer = 0
        self.dir = 1
        self.facing_right = True
        self.hop_phase = 0.0
        self.vy = 0.0
        self.dragging = False
        self.press_pos = QPoint()
        self.drag_offset = QPoint()

        self.pet_timer = 0
        self.pet_rubs = 0
        self.last_mouse = None
        self.carrots_eaten = 0
        self.golden_timer = 0
        self.burrow_cooldown = 0
        self.target_pos = None
        self.pause_timer = 35
        self.eat_timer = 0

        self.patches = []
        self.burrows = []
        self.particles = []
        self.mini_game = None
        self.placer = GardenPlacer(on_place_cb=self._place_garden_item)

        self._setup_tray()
        avail = QApplication.primaryScreen().availableGeometry()
        self.move(avail.width() // 2 - 80, self.floor_y())

        self.tick_timer = QTimer(self)
        self.tick_timer.timeout.connect(self.tick)
        self.tick_timer.start(30)

        self.ai_timer = QTimer(self)
        self.ai_timer.timeout.connect(self.autonomous_step)
        self.ai_timer.start(6500)

    def floor_y(self):
        return QApplication.primaryScreen().availableGeometry().bottom() - 102

    def _move_and_orient(self, nx: int, ny: int):
        dx = nx - self.pos().x()
        dy = ny - self.pos().y()
        if abs(dx) > 0 or abs(dy) > 0:
            if self.surface_edge == "bottom" and dx != 0:
                self.facing_right = (dx > 0)
            elif self.surface_edge == "top" and dx != 0:
                self.facing_right = (dx < 0)
            elif self.surface_edge == "right" and dy != 0:
                self.facing_right = (dy < 0)
            elif self.surface_edge == "left" and dy != 0:
                self.facing_right = (dy > 0)
        self.move(nx, ny)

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

        follow_act = QAction("Toggle Follow Cursor (Or Single-Click Bunny)", self.menu)
        follow_act.triggered.connect(self.toggle_follow_cursor)
        self.menu.addAction(follow_act)

        drop_act = QAction("Hop Down to Taskbar (Gravity On)", self.menu)
        drop_act.triggered.connect(self.drop_to_taskbar)
        self.menu.addAction(drop_act)
        self.menu.addSeparator()

        plant_act = QAction("Plant Carrots (Click Edges / ESC to Exit)", self.menu)
        plant_act.triggered.connect(lambda: self.placer.start("carrot"))
        self.menu.addAction(plant_act)

        water_all_act = QAction("Water All Carrot Patches (2x Growth)", self.menu)
        water_all_act.triggered.connect(self.water_all_patches)
        self.menu.addAction(water_all_act)

        burrow_act = QAction("Dig Burrows (Click Edges / ESC to Exit)", self.menu)
        burrow_act.triggered.connect(lambda: self.placer.start("burrow"))
        self.menu.addAction(burrow_act)

        clear_farm_act = QAction("Clear All Carrots & Burrows", self.menu)
        clear_farm_act.triggered.connect(self.clear_garden)
        self.menu.addAction(clear_farm_act)
        self.menu.addSeparator()

        tricks_menu = QMenu("Bunny Tricks", self.menu)
        for label, st in [
            ("Joyful Binky Jump!", "binky"),
            ("360 Backflip Spin!", "backflip"),
            ("Bunny Zoomies!", "zoomies"),
            ("Happy Ear Dance!", "dance"),
            ("Play Dead / Side Flop!", "flop"),
            ("Cozy Bunny Loaf (Nap)", "loaf"),
            ("Wake Up & Hop", "hopping"),
        ]:
            act = QAction(label, tricks_menu)
            act.triggered.connect(lambda checked=False, s=st: self.trigger_trick(s))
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

    def _place_garden_item(self, mode: str, gx: int, gy: int):
        edge, sx, sy = snap_to_screen_edge(gx, gy)
        if mode == "carrot":
            patch = CarrotPatchWidget(edge, sx, sy, on_remove_cb=self._remove_patch)
            self.patches.append(patch)
            play_dig()
        else:
            hole = BurrowHoleWidget(edge, sx, sy, on_remove_cb=self._remove_burrow)
            self.burrows.append(hole)
            play_dig()
        self.placer.raise_()
        self.placer.setFocus()
        self.raise_()

    def toggle_follow_cursor(self):
        if self.state == "follow_cursor":
            self.drop_to_taskbar()
        else:
            self.surface_edge = "bottom"
            self.state = "follow_cursor"
            self.pause_timer = 0
            play_bunny_squeak()
            for _ in range(5):
                self._spawn_particle(80, 60, random.uniform(-2, 2), random.uniform(-2.5, -0.5), "star", 22)

    def drop_to_taskbar(self):
        self.surface_edge = "bottom"
        self.state = "falling"
        self.vy = 0.0
        self.carrots_eaten = 0
        play_bunny_squeak()

    def set_breed(self, breed_name):
        self.breed = breed_name
        play_bunny_squeak()

    def trigger_trick(self, state_name):
        self.state = state_name
        self.pause_timer = 0
        if state_name in ("binky", "zoomies", "backflip", "dance", "annoyed"):
            self.state_timer = 65
        elif state_name == "flop":
            self.state_timer = 110
        elif state_name == "loaf":
            self.state_timer = 260
        else:
            self.state_timer = 0

        if state_name in ("binky", "backflip"):
            self.surface_edge = "bottom"
            self.vy = -11.0
            play_binky()
            kind = "star" if state_name == "backflip" else "heart"
            for _ in range(8):
                self._spawn_particle(80, 65, random.uniform(-2.8, 2.8), random.uniform(-3.8, -1.0), kind, 26)
        elif state_name == "zoomies":
            play_binky()
        elif state_name == "dance":
            play_bunny_squeak()
            for _ in range(6):
                self._spawn_particle(80, 55, random.uniform(-2.2, 2.2), random.uniform(-3.0, -1.0), "note", 28)
        elif state_name in ("flop", "loaf"):
            play_loaf_nap()
        elif state_name == "annoyed":
            play_bunny_thump()
        elif state_name == "hopping":
            self.carrots_eaten = 0
            play_bunny_squeak()

    def _remove_patch(self, p: CarrotPatchWidget, annoyed=False):
        if p in self.patches:
            self.patches.remove(p)
        p.close()
        if annoyed:
            self.trigger_trick("annoyed")

    def water_all_patches(self):
        if not self.patches:
            return
        for p in self.patches:
            p.watered = True
            p.update()
        play_water()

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
        self.placer.hide()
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
        self.surface_edge = "bottom"
        self.state = "hopping"
        play_bunny_squeak()

    def _spawn_particle(self, x, y, vx, vy, kind="heart", life=25):
        self.particles.append({"x": x, "y": y, "vx": vx, "vy": vy, "kind": kind, "life": life, "max": life})

    def autonomous_step(self):
        if self.dragging or self.state in ("follow_cursor", "loaf", "flop", "annoyed"):
            return
        if self.state != "hopping" or self.patches:
            return
        if self.surface_edge != "bottom":
            if random.random() < 0.14:
                self.drop_to_taskbar()
            return

        choice = random.choices(
            ["hop", "binky", "backflip", "zoomies", "dance", "flop", "loaf"],
            weights=[45, 13, 8, 10, 8, 6, 10]
        )[0]
        if choice != "hop":
            self.trigger_trick(choice)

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
            if self.state_timer == 0 and self.state in ("binky", "zoomies", "backflip", "flop", "dance", "loaf", "annoyed"):
                if self.state == "loaf":
                    self.carrots_eaten = 0
                self.state = "hopping"

        avail = QApplication.primaryScreen().availableGeometry()
        floor = self.floor_y()
        x, y = self.pos().x(), self.pos().y()
        bunny_cx, bunny_cy = x + 80, y + 78

        for p in list(self.patches):
            if p.growth < 100.0:
                p.growth = min(100.0, p.growth + (0.40 if p.watered else 0.20))
                if self.frame % 12 == 0:
                    p.update()
            else:
                p.spoil_life -= 1
                if self.frame % 10 == 0:
                    p.update()
                if p.spoil_life <= 0:
                    self._remove_patch(p, annoyed=True)

        ripe_patches = [p for p in self.patches if p.stage() == 3]
        target_carrot = None
        if ripe_patches and self.state not in ("loaf", "flop", "falling", "follow_cursor"):
            def _carrot_cost(p):
                px, py = p.center_pos()
                return math.hypot(px - bunny_cx, py - bunny_cy) + (p.spoil_life / 33.3) * 16.0
            target_carrot = min(ripe_patches, key=_carrot_cost)
            tx, ty = target_carrot.center_pos()
            if math.hypot(tx - bunny_cx, ty - bunny_cy) < 42:
                is_gold = target_carrot.golden
                self._remove_patch(target_carrot, annoyed=False)
                target_carrot = None
                self.carrots_eaten += 1
                self.eat_timer = 40
                self.pause_timer = 40
                if is_gold:
                    self.golden_timer = 240
                    play_golden_carrot()
                    self.trigger_trick("binky")
                else:
                    play_crunch()
                    for _ in range(7):
                        self._spawn_particle(80, 68, random.uniform(-2, 2), random.uniform(-3, -1), "heart", 24)
                    if self.carrots_eaten >= 4:
                        self.trigger_trick("loaf")

        for pt in list(self.particles):
            pt["x"] += pt["vx"]
            pt["y"] += pt["vy"]
            if pt["kind"] == "dirt":
                pt["vy"] += 0.35
            pt["life"] -= 1
            if pt["life"] <= 0:
                self.particles.remove(pt)

BREEDS = {
    "Snowball White":  {"O": QColor(28, 34, 48), "B": QColor(250, 250, 255), "P": QColor(248, 165, 192), "E": QColor(24, 28, 40), "C": QColor(255, 138, 38), "H": QColor(242, 110, 172)},
    "Caramel Lop":     {"O": QColor(54, 34, 24), "B": QColor(222, 162, 102), "P": QColor(245, 165, 175), "E": QColor(28, 20, 16), "C": QColor(255, 138, 38), "H": QColor(242, 110, 172)},
    "Oreo Dutch":      {"O": QColor(24, 26, 36), "B": QColor(58, 62, 78),    "P": QColor(245, 165, 185), "E": QColor(18, 20, 28), "C": QColor(255, 138, 38), "H": QColor(242, 110, 172)},
    "Strawberry Cream":{"O": QColor(78, 42, 58), "B": QColor(255, 228, 238), "P": QColor(255, 135, 175), "E": QColor(46, 24, 36), "C": QColor(255, 138, 38), "H": QColor(242, 90, 155)},
}

def draw_pixel_bunny(painter: QPainter, px_size: int = 3, breed: str = "Snowball White", loaf: bool = False, happy: bool = False, golden: bool = False, pose: str = None):
    if pose is None:
        pose = "loaf" if loaf else ("love" if happy else "idle")
    grid = BUNNY_POSES.get(pose, BUNNY_POSES["idle"])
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
            if breed == "Oreo Dutch" and ch == "B" and (c <= 9 or r <= 7):
                col = QColor(248, 248, 254)
            painter.fillRect(ox + c * px_size, oy + r * px_size, px_size, px_size, col)
    if pose == "annoyed":
        painter.fillRect(ox + 9 * px_size, oy + 4 * px_size, px_size * 3, px_size, QColor(235, 45, 55))
        painter.fillRect(ox + 10 * px_size, oy + 3 * px_size, px_size, px_size * 3, QColor(235, 45, 55))
        painter.fillRect(ox + 10 * px_size, oy + 5 * px_size, px_size * 2, px_size, pal["O"])
        painter.fillRect(ox + 14 * px_size, oy + 5 * px_size, px_size * 2, px_size, pal["O"])

def snap_to_screen_edge(gx: int, gy: int):
    avail = QApplication.primaryScreen().availableGeometry()
    d_bot = abs(avail.bottom() - gy)
    d_top = abs(gy - avail.top())
    d_left = abs(gx - avail.left())
    d_right = abs(avail.right() - gx)
    m = min(d_bot, d_top, d_left, d_right)
    if m == d_bot:
        return "bottom", max(45, min(avail.width() - 45, gx)), avail.bottom()
    elif m == d_right:
        return "right", avail.right(), max(55, min(avail.bottom() - 55, gy))
    elif m == d_top:
        return "top", max(45, min(avail.width() - 45, gx)), avail.top()
    else:
        return "left", avail.left(), max(55, min(avail.bottom() - 55, gy))

class CarrotPatchWidget(QWidget):
    def __init__(self, edge: str, sx: int, sy: int, on_remove_cb):
        super().__init__()
        self.edge = edge
        self.on_remove_cb = on_remove_cb
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(44, 44)
        offsets = {"bottom": (-22, -42), "top": (-22, 0), "right": (-42, -22), "left": (0, -22)}
        ox, oy = offsets[edge]
        self.move(sx + ox, sy + oy)
        self.growth = 0.0
        self.spoil_life = 850
        self.max_spoil = 850
        self.watered = False
        self.golden = (random.random() < 0.22)
        self.show()

    def center_pos(self):
        return self.pos().x() + 22, self.pos().y() + 22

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
            self.on_remove_cb(self, annoyed=True)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        st = self.stage()
        if st == 3:
            ratio = max(0.0, self.spoil_life / float(self.max_spoil))
            p.setPen(QPen(QColor(125, 235, 95) if ratio > 0.35 else QColor(255, 85, 65), 2))
            p.drawArc(3, 3, 38, 38, 90 * 16, int(-ratio * 360 * 16))

        p.save()
        p.translate(22, 22)
        rot = {"bottom": 0.0, "right": -90.0, "top": 180.0, "left": 90.0}[self.edge]
        p.rotate(rot)
        p.translate(-21, -22)
        p.setPen(Qt.PenStyle.NoPen)

        soil_c = QColor(92, 58, 36) if self.watered else QColor(138, 92, 58)
        p.fillRect(5, 32, 32, 10, QColor(58, 36, 22))
        p.fillRect(7, 30, 28, 10, soil_c)

        if st == 0:
            p.fillRect(14, 28, 3, 3, QColor(235, 205, 135))
            p.fillRect(24, 28, 3, 3, QColor(235, 205, 135))
        elif st == 1:
            p.fillRect(15, 22, 3, 8, QColor(85, 195, 85))
            p.fillRect(23, 21, 3, 9, QColor(85, 195, 85))
        elif st == 2:
            p.fillRect(16, 14, 10, 16, QColor(65, 185, 75))
            p.fillRect(12, 16, 6, 8, QColor(95, 215, 95))
            p.fillRect(24, 16, 6, 8, QColor(95, 215, 95))
        else:
            body_c = QColor(255, 215, 55) if self.golden else QColor(255, 132, 36)
            hi_c = QColor(255, 248, 175) if self.golden else QColor(255, 178, 85)
            p.fillRect(15, 6, 12, 12, QColor(58, 185, 72))
            p.fillRect(12, 8, 5, 7, QColor(88, 215, 95))
            p.fillRect(25, 8, 5, 7, QColor(88, 215, 95))
            p.fillRect(15, 17, 12, 14, body_c)
            p.fillRect(17, 20, 4, 9, hi_c)
        p.restore()

class BurrowHoleWidget(QWidget):
    def __init__(self, edge: str, sx: int, sy: int, on_remove_cb):
        super().__init__()
        self.edge = edge
        self.on_remove_cb = on_remove_cb
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(52, 52)
        offsets = {"bottom": (-26, -36), "top": (-26, -16), "right": (-36, -26), "left": (-16, -26)}
        ox, oy = offsets[edge]
        self.move(sx + ox, sy + oy)
        self.show()

    def center_pos(self):
        return self.pos().x() + 26, self.pos().y() + 26

    def mousePressEvent(self, event):
        if event.button() in (Qt.MouseButton.LeftButton, Qt.MouseButton.RightButton):
            self.on_remove_cb(self)

    def paintEvent(self, event):
        p = QPainter(self)
        p.translate(26, 26)
        rot = {"bottom": 0.0, "right": -90.0, "top": 180.0, "left": 90.0}[self.edge]
        p.rotate(rot)
        p.translate(-26, -12)
        p.fillRect(4, 10, 44, 12, QColor(128, 84, 52))
        p.fillRect(10, 6, 32, 12, QColor(36, 22, 16))
        p.fillRect(2, 14, 10, 8, QColor(156, 108, 72))
        p.fillRect(40, 14, 10, 8, QColor(156, 108, 72))

class GardenPlacer(QWidget):
    def __init__(self, on_place_cb):
        super().__init__()
        self.on_place_cb = on_place_cb
        self.mode = "carrot"
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setGeometry(QApplication.primaryScreen().availableGeometry())
        self.setCursor(Qt.CursorShape.CrossCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def start(self, mode: str):
        self.mode = mode
        self.show()
        self.raise_()
        self.activateWindow()
        self.setFocus()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.hide()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.globalPosition().toPoint()
            self.on_place_cb(self.mode, pos.x(), pos.y())
        elif event.button() == Qt.MouseButton.RightButton:
            self.hide()

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(0, 0, 0, 1))

class CarrotMeadowGame(QWidget):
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
        self.resize(160, 140)

        self.frame = 0
        self.breed = "Snowball White"
        self.state = "hopping"
        self.surface_edge = "bottom"
        self.state_timer = 0
        self.dir = 1
        self.facing_right = True
        self.hop_phase = 0.0
        self.vy = 0.0
        self.dragging = False
        self.press_pos = QPoint()
        self.drag_offset = QPoint()

        self.pet_timer = 0
        self.pet_rubs = 0
        self.last_mouse = None
        self.carrots_eaten = 0
        self.golden_timer = 0
        self.burrow_cooldown = 0
        self.target_pos = None
        self.pause_timer = 35
        self.eat_timer = 0

        self.patches = []
        self.burrows = []
        self.particles = []
        self.mini_game = None
        self.placer = GardenPlacer(on_place_cb=self._place_garden_item)

        self._setup_tray()
        avail = QApplication.primaryScreen().availableGeometry()
        self.move(avail.width() // 2 - 80, self.floor_y())

        self.tick_timer = QTimer(self)
        self.tick_timer.timeout.connect(self.tick)
        self.tick_timer.start(30)

        self.ai_timer = QTimer(self)
        self.ai_timer.timeout.connect(self.autonomous_step)
        self.ai_timer.start(6500)

    def floor_y(self):
        return QApplication.primaryScreen().availableGeometry().bottom() - 102

    def _move_and_orient(self, nx: int, ny: int):
        dx = nx - self.pos().x()
        dy = ny - self.pos().y()
        if abs(dx) > 0 or abs(dy) > 0:
            if self.surface_edge == "bottom" and dx != 0:
                self.facing_right = (dx > 0)
            elif self.surface_edge == "top" and dx != 0:
                self.facing_right = (dx < 0)
            elif self.surface_edge == "right" and dy != 0:
                self.facing_right = (dy < 0)
            elif self.surface_edge == "left" and dy != 0:
                self.facing_right = (dy > 0)
        self.move(nx, ny)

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

        follow_act = QAction("Toggle Follow Cursor (Or Single-Click Bunny)", self.menu)
        follow_act.triggered.connect(self.toggle_follow_cursor)
        self.menu.addAction(follow_act)

        drop_act = QAction("Hop Down to Taskbar (Gravity On)", self.menu)
        drop_act.triggered.connect(self.drop_to_taskbar)
        self.menu.addAction(drop_act)
        self.menu.addSeparator()

        plant_act = QAction("Plant Carrots (Click Edges / ESC to Exit)", self.menu)
        plant_act.triggered.connect(lambda: self.placer.start("carrot"))
        self.menu.addAction(plant_act)

        water_all_act = QAction("Water All Carrot Patches (2x Growth)", self.menu)
        water_all_act.triggered.connect(self.water_all_patches)
        self.menu.addAction(water_all_act)

        burrow_act = QAction("Dig Burrows (Click Edges / ESC to Exit)", self.menu)
        burrow_act.triggered.connect(lambda: self.placer.start("burrow"))
        self.menu.addAction(burrow_act)

        clear_farm_act = QAction("Clear All Carrots & Burrows", self.menu)
        clear_farm_act.triggered.connect(self.clear_garden)
        self.menu.addAction(clear_farm_act)
        self.menu.addSeparator()

        tricks_menu = QMenu("Bunny Tricks", self.menu)
        for label, st in [
            ("Joyful Binky Jump!", "binky"),
            ("360 Backflip Spin!", "backflip"),
            ("Bunny Zoomies!", "zoomies"),
            ("Happy Ear Dance!", "dance"),
            ("Play Dead / Side Flop!", "flop"),
            ("Cozy Bunny Loaf (Nap)", "loaf"),
            ("Wake Up & Hop", "hopping"),
        ]:
            act = QAction(label, tricks_menu)
            act.triggered.connect(lambda checked=False, s=st: self.trigger_trick(s))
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

    def _place_garden_item(self, mode: str, gx: int, gy: int):
        edge, sx, sy = snap_to_screen_edge(gx, gy)
        if mode == "carrot":
            patch = CarrotPatchWidget(edge, sx, sy, on_remove_cb=self._remove_patch)
            self.patches.append(patch)
            play_dig()
        else:
            hole = BurrowHoleWidget(edge, sx, sy, on_remove_cb=self._remove_burrow)
            self.burrows.append(hole)
            play_dig()
        self.placer.raise_()
        self.placer.setFocus()
        self.raise_()

    def toggle_follow_cursor(self):
        if self.state == "follow_cursor":
            self.drop_to_taskbar()
        else:
            self.surface_edge = "bottom"
            self.state = "follow_cursor"
            self.pause_timer = 0
            play_bunny_squeak()
            for _ in range(5):
                self._spawn_particle(80, 60, random.uniform(-2, 2), random.uniform(-2.5, -0.5), "star", 22)

    def drop_to_taskbar(self):
        self.surface_edge = "bottom"
        self.state = "falling"
        self.vy = 0.0
        self.carrots_eaten = 0
        play_bunny_squeak()

    def set_breed(self, breed_name):
        self.breed = breed_name
        play_bunny_squeak()

    def trigger_trick(self, state_name):
        self.state = state_name
        self.pause_timer = 0
        if state_name in ("binky", "zoomies", "backflip", "dance", "annoyed"):
            self.state_timer = 65
        elif state_name == "flop":
            self.state_timer = 110
        elif state_name == "loaf":
            self.state_timer = 260
        else:
            self.state_timer = 0

        if state_name in ("binky", "backflip"):
            self.surface_edge = "bottom"
            self.vy = -11.0
            play_binky()
            kind = "star" if state_name == "backflip" else "heart"
            for _ in range(8):
                self._spawn_particle(80, 65, random.uniform(-2.8, 2.8), random.uniform(-3.8, -1.0), kind, 26)
        elif state_name == "zoomies":
            play_binky()
        elif state_name == "dance":
            play_bunny_squeak()
            for _ in range(6):
                self._spawn_particle(80, 55, random.uniform(-2.2, 2.2), random.uniform(-3.0, -1.0), "note", 28)
        elif state_name in ("flop", "loaf"):
            play_loaf_nap()
        elif state_name == "annoyed":
            play_bunny_thump()
        elif state_name == "hopping":
            self.carrots_eaten = 0
            play_bunny_squeak()

    def _remove_patch(self, p: CarrotPatchWidget, annoyed=False):
        if p in self.patches:
            self.patches.remove(p)
        p.close()
        if annoyed:
            self.trigger_trick("annoyed")

    def water_all_patches(self):
        if not self.patches:
            return
        for p in self.patches:
            p.watered = True
            p.update()
        play_water()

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
        self.placer.hide()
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
        self.surface_edge = "bottom"
        self.state = "hopping"
        play_bunny_squeak()

    def _spawn_particle(self, x, y, vx, vy, kind="heart", life=25):
        self.particles.append({"x": x, "y": y, "vx": vx, "vy": vy, "kind": kind, "life": life, "max": life})

    def autonomous_step(self):
        if self.dragging or self.state in ("follow_cursor", "loaf", "flop", "annoyed"):
            return
        if self.state != "hopping" or self.patches:
            return
        if self.surface_edge != "bottom":
            if random.random() < 0.14:
                self.drop_to_taskbar()
            return

        choice = random.choices(
            ["hop", "binky", "backflip", "zoomies", "dance", "flop", "loaf"],
            weights=[45, 13, 8, 10, 8, 6, 10]
        )[0]
        if choice != "hop":
            self.trigger_trick(choice)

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
            if self.state_timer == 0 and self.state in ("binky", "zoomies", "backflip", "flop", "dance", "loaf", "annoyed"):
                if self.state == "loaf":
                    self.carrots_eaten = 0
                self.state = "hopping"

        avail = QApplication.primaryScreen().availableGeometry()
        floor = self.floor_y()
        x, y = self.pos().x(), self.pos().y()
        bunny_cx, bunny_cy = x + 80, y + 78

        for p in list(self.patches):
            if p.growth < 100.0:
                p.growth = min(100.0, p.growth + (0.40 if p.watered else 0.20))
                if self.frame % 12 == 0:
                    p.update()
            else:
                p.spoil_life -= 1
                if self.frame % 10 == 0:
                    p.update()
                if p.spoil_life <= 0:
                    self._remove_patch(p, annoyed=True)

        ripe_patches = [p for p in self.patches if p.stage() == 3]
        target_carrot = None
        if ripe_patches and self.state not in ("loaf", "flop", "falling", "follow_cursor"):
            def _carrot_cost(p):
                px, py = p.center_pos()
                return math.hypot(px - bunny_cx, py - bunny_cy) + (p.spoil_life / 33.3) * 16.0
            target_carrot = min(ripe_patches, key=_carrot_cost)
            tx, ty = target_carrot.center_pos()
            if math.hypot(tx - bunny_cx, ty - bunny_cy) < 42:
                is_gold = target_carrot.golden
                self._remove_patch(target_carrot, annoyed=False)
                target_carrot = None
                self.carrots_eaten += 1
                self.eat_timer = 40
                self.pause_timer = 40
                if is_gold:
                    self.golden_timer = 240
                    play_golden_carrot()
                    self.trigger_trick("binky")
                else:
                    play_crunch()
                    for _ in range(7):
                        self._spawn_particle(80, 68, random.uniform(-2, 2), random.uniform(-3, -1), "heart", 24)
                    if self.carrots_eaten >= 4:
                        self.trigger_trick("loaf")

        for pt in list(self.particles):
            pt["x"] += pt["vx"]
            pt["y"] += pt["vy"]
            if pt["kind"] == "dirt":
                pt["vy"] += 0.35
            pt["life"] -= 1
            if pt["life"] <= 0:
                self.particles.remove(pt)

        if not self.dragging:
            if self.state == "follow_cursor":
                cpos = QCursor.pos()
                tx, ty = cpos.x() - 80, cpos.y() - 78
                dx, dy = tx - x, ty - y
                dist = math.hypot(dx, dy)
                if dist > 6:
                    self.facing_right = (dx > 0)
                    spd = min(6.5, max(1.8, dist * 0.12))
                    bob = math.sin(self.frame * 0.25) * 2.5
                    self.move(int(round(x + (dx / dist) * spd)), int(round(y + (dy / dist) * spd + bob)))
                    if self.frame % 6 == 0:
                        self._spawn_particle(80, 82, random.uniform(-1, 1), random.uniform(0.5, 1.8), "star", 16)
            elif self.state == "falling":
                self.vy = min(self.vy + 0.65, 12.0)
                ny = min(floor, int(round(y + self.vy)))
                self.move(x, ny)
                if ny >= floor:
                    self.vy = 0.0
                    self.state = "hopping"
            elif self.state in ("binky", "backflip"):
                self.vy += 0.65
                ny = min(floor, int(round(y + self.vy)))
                nx = max(-10, min(avail.width() - 150, int(round(x + self.dir * 2.4))))
                self.facing_right = (self.dir > 0)
                self.move(nx, ny)
                if ny >= floor and self.vy > 0:
                    self.vy = 0.0
                    self.state = "hopping"
            elif self.state == "loaf":
                if self.frame % 26 == 0:
                    self._spawn_particle(85, 62, 0.3, -0.8, "zzz", 36)
            elif self.state in ("flop", "dance", "annoyed"):
                if self.state == "dance" and self.frame % 14 == 0:
                    self._spawn_particle(80, 50, random.uniform(-1.5, 1.5), -1.5, "note", 22)
            elif self.state in ("hopping", "zoomies"):
                if self.eat_timer > 0:
                    self.eat_timer -= 1
                elif self.pause_timer > 0 and not target_carrot and self.state == "hopping" and self.surface_edge == "bottom":
                    self.pause_timer -= 1
                else:
                    spd = 3.8 if self.state == "zoomies" else (2.6 if target_carrot else 1.85)
                    self.hop_phase += 0.34 if self.state == "zoomies" else 0.24
                    hop_arc = abs(math.sin(self.hop_phase)) * (11.0 if self.state == "zoomies" else 6.5)

                    if target_carrot:
                        t_edge = target_carrot.edge
                        cx, cy = target_carrot.center_pos()
                        if self.surface_edge == t_edge:
                            if t_edge == "bottom":
                                dx = (cx - 80) - x
                                self._move_and_orient(int(round(x + (spd if dx > 0 else -spd))), int(round(floor - hop_arc)))
                            elif t_edge == "top":
                                dx = (cx - 80) - x
                                self._move_and_orient(int(round(x + (spd if dx > 0 else -spd))), int(round(-22 + hop_arc)))
                            elif t_edge == "right":
                                dy = (cy - 78) - y
                                self._move_and_orient(int(round(avail.width() - 122 - hop_arc)), int(round(y + (spd if dy > 0 else -spd))))
                            elif t_edge == "left":
                                dy = (cy - 78) - y
                                self._move_and_orient(int(round(-38 + hop_arc)), int(round(y + (spd if dy > 0 else -spd))))

                        else:
                            if self.surface_edge == "bottom":
                                go_right = (t_edge == "right") or (t_edge == "top" and cx >= avail.width() // 2)
                                if go_right:
                                    nx = int(round(x + spd))
                                    self._move_and_orient(min(avail.width() - 122, nx), int(round(floor - hop_arc)))
                                    if nx >= avail.width() - 122:
                                        self.surface_edge = "right"
                                        self._move_and_orient(avail.width() - 122, floor - 4)
                                else:
                                    nx = int(round(x - spd))
                                    self._move_and_orient(max(-38, nx), int(round(floor - hop_arc)))
                                    if nx <= -38:
                                        self.surface_edge = "left"
                                        self._move_and_orient(-38, floor - 4)
                            elif self.surface_edge == "right":
                                go_up = (t_edge in ("top", "left"))
                                ny = int(round(y + (-spd if go_up else spd)))
                                self._move_and_orient(int(round(avail.width() - 122 - hop_arc)), ny)
                                if ny <= -22:
                                    self.surface_edge = "top"
                                    self._move_and_orient(avail.width() - 126, -22)
                                elif ny >= floor:
                                    self.surface_edge = "bottom"
                            elif self.surface_edge == "top":
                                go_left = (t_edge in ("left", "bottom"))
                                nx = int(round(x + (-spd if go_left else spd)))
                                self._move_and_orient(nx, int(round(-22 + hop_arc)))
                                if nx <= -38:
                                    self.surface_edge = "left"
                                    self._move_and_orient(-38, -18)
                                elif nx >= avail.width() - 122:
                                    self.surface_edge = "right"
                                    self._move_and_orient(avail.width() - 122, -18)
                            elif self.surface_edge == "left":
                                go_up = (t_edge in ("top", "right"))
                                ny = int(round(y + (-spd if go_up else spd)))
                                self._move_and_orient(int(round(-38 + hop_arc)), ny)
                                if ny <= -22:
                                    self.surface_edge = "top"
                                    self._move_and_orient(-34, -22)
                                elif ny >= floor:
                                    self.surface_edge = "bottom"

                    else:
                        if self.surface_edge == "bottom":
                            if self.target_pos is None or abs(x - self.target_pos) < 10:
                                if not self.patches and random.random() < 0.35 and self.state == "hopping":
                                    self.target_pos = avail.width() - 122 if random.random() < 0.5 else -38
                                else:
                                    step = random.randint(-240, 240)
                                    if abs(step) < 60:
                                        step = 105 if random.random() < 0.5 else -105
                                    self.target_pos = max(10, min(avail.width() - 170, x + step))
                                    self.pause_timer = random.randint(40, 95)

                            dx = self.target_pos - x
                            if abs(dx) > 4:
                                self.dir = 1 if dx > 0 else -1
                                nx = int(round(x + self.dir * spd))
                                self._move_and_orient(nx, int(round(floor - hop_arc)))
                                if nx >= avail.width() - 122:
                                    self.surface_edge = "right"
                                    self.target_pos = None
                                    self._move_and_orient(avail.width() - 122, floor - 4)
                                elif nx <= -38:
                                    self.surface_edge = "left"
                                    self.target_pos = None
                                    self._move_and_orient(-38, floor - 4)
                        elif self.surface_edge == "right":
                            ny = int(round(y - spd))
                            self._move_and_orient(int(round(avail.width() - 122 - hop_arc)), ny)
                            if ny <= -22:
                                self.surface_edge = "top"
                                self._move_and_orient(avail.width() - 126, -22)
                        elif self.surface_edge == "top":
                            nx = int(round(x - spd))
                            self._move_and_orient(nx, int(round(-22 + hop_arc)))
                            if nx <= -38:
                                self.surface_edge = "left"
                                self._move_and_orient(-38, -18)
                        elif self.surface_edge == "left":
                            ny = int(round(y + spd))
                            self._move_and_orient(int(round(-38 + hop_arc)), ny)
                            if ny >= floor:
                                self.surface_edge = "bottom"
                                self.target_pos = random.randint(80, max(160, avail.width() - 220))
                                self.pause_timer = 40
                                self._move_and_orient(-34, floor)

                    if self.burrows and self.burrow_cooldown == 0 and not target_carrot:
                        bx_now, by_now = self.pos().x() + 80, self.pos().y() + 78
                        entry = next((h for h in self.burrows if math.hypot(h.center_pos()[0] - bx_now, h.center_pos()[1] - by_now) < 34), None)
                        if entry and random.random() < 0.05:
                            self.burrow_cooldown = 180
                            self.target_pos = None
                            if len(self.burrows) >= 2 and random.random() < 0.65:
                                exit_hole = random.choice([h for h in self.burrows if h != entry])
                                ex, ey = exit_hole.center_pos()
                                self.surface_edge = exit_hole.edge
                                snap_offsets = {
                                    "bottom": (-80, floor - (ey - 26)),
                                    "top": (-80, -22 - (ey - 26)),
                                    "right": (avail.width() - 122 - (ex - 26), -78),
                                    "left": (-38 - (ex - 26), -78),
                                }
                                dox, doy = snap_offsets[exit_hole.edge]
                                play_dig()
                                self.move(ex - 26 + dox, ey - 26 + doy)
                                self.pause_timer = 30
                            else:
                                self.trigger_trick("loaf")

        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)

        for pt in self.particles:
            px, py = int(pt["x"]), int(pt["y"])
            if pt["kind"] == "heart":
                p.fillRect(px - 3, py - 3, 6, 6, QColor(255, 115, 160))
            elif pt["kind"] == "star":
                p.fillRect(px - 2, py - 4, 4, 8, QColor(255, 225, 75))
                p.fillRect(px - 4, py - 2, 8, 4, QColor(255, 225, 75))
            elif pt["kind"] == "note":
                p.fillRect(px - 2, py - 4, 3, 7, QColor(125, 185, 255))
                p.fillRect(px - 4, py + 1, 5, 4, QColor(125, 185, 255))
            elif pt["kind"] == "dirt":
                p.fillRect(px - 3, py - 3, 5, 5, QColor(138, 92, 58))
            elif pt["kind"] == "zzz":
                p.setPen(QColor(110, 85, 135))
                p.drawText(px, py, "Zzz")

        p.save()
        p.translate(80, 78)
        rot_deg = {"bottom": 0.0, "right": -90.0, "top": 180.0, "left": 90.0}[self.surface_edge]
        p.rotate(rot_deg)

        if self.state == "backflip":
            p.rotate((self.frame * 18.0) * (1 if self.facing_right else -1))
        elif self.state == "flop":
            p.translate(0, 12)
            p.rotate(90.0 if self.facing_right else -90.0)
        elif self.state == "dance":
            p.rotate(math.sin(self.frame * 0.5) * 14.0)

        if not self.facing_right:
            p.scale(-1, 1)
        squash = math.sin(self.hop_phase) * 0.07 if self.state in ("hopping", "zoomies") else 0.0
        p.scale(1.0 - squash, 1.0 + squash)

        if self.state == "annoyed":
            cur_pose = "annoyed"
        elif self.state in ("loaf", "flop"):
            cur_pose = "loaf"
        elif self.eat_timer > 0:
            cur_pose = "eat"
        elif self.pet_timer > 0:
            cur_pose = "love"
        elif self.state in ("binky", "dance", "follow_cursor") or (10 < self.pause_timer < 40 and self.surface_edge == "bottom"):
            cur_pose = "upright"
        elif self.pause_timer > 0 and self.state == "hopping" and self.surface_edge == "bottom":
            cur_pose = "idle"
        else:
            cur_pose = "hop"

        draw_pixel_bunny(
            p,
            px_size=3,
            breed=self.breed,
            golden=(self.golden_timer > 0),
            pose=cur_pose
        )
        p.restore()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.press_pos = event.globalPosition().toPoint()
            self.drag_offset = self.press_pos - self.frameGeometry().topLeft()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
            self.trigger_trick(random.choice(["binky", "backflip", "dance", "flop"]))

    def mouseMoveEvent(self, event):
        pos = event.globalPosition().toPoint()
        if self.dragging:
            if (pos - self.press_pos).manhattanLength() > 5:
                self.surface_edge = "bottom"
                self.move(pos - self.drag_offset)
        else:
            if self.last_mouse is not None and 3 < (pos - self.last_mouse).manhattanLength() < 45:
                self.pet_rubs += 1
                self.pet_timer = 15
                if self.pet_rubs >= 15:
                    self.pet_rubs = 0
                    play_bunny_squeak()
                    for _ in range(5):
                        self._spawn_particle(80 + random.randint(-15, 15), 55, random.uniform(-1, 1), -1.8, "heart", 24)
            self.last_mouse = pos

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.dragging:
            self.dragging = False
            moved_dist = (event.globalPosition().toPoint() - self.press_pos).manhattanLength()
            if moved_dist <= 5:
                self.toggle_follow_cursor()
                return
            if self.pos().y() < self.floor_y() - 8:
                self.state = "falling"
                self.vy = 0.0
            else:
                self.state = "hopping"

    def contextMenuEvent(self, event):
        self.menu.exec(event.globalPos())

    def quit_app(self):
        self.placer.close()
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
    icon_img = QImage(128, 128, QImage.Format.Format_RGBA8888)
    icon_img.fill(Qt.GlobalColor.transparent)
    ip = QPainter(icon_img)
    ip.translate(64, 68)
    draw_pixel_bunny(ip, px_size=5, breed="Snowball White")
    ip.end()
    icon_img.save("bunny_icon.png", "PNG")

    bunny.show()
    play_bunny_squeak()
    sys.exit(app.exec())
