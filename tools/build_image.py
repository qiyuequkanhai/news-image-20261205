#!/usr/bin/env python3
"""Build the front page image for news-image-20261205.

Pure Python standard library. No network, no randomness, no external
assets: every pixel is drawn by hand (own 5x7 bitmap font, own PNG
encoder, own filled polygons / circles / bars). The output is fully
deterministic: the same input always produces the same bytes.

Usage:  python3 tools/build_image.py   (writes entry.png next to main.py)
"""

import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (250, 246, 236)      # newsprint cream
INK = (18, 18, 18)           # near-black ink
GREY = (110, 108, 100)
RED = (178, 34, 28)          # headline accent / danger
BLUE = (24, 64, 120)         # sea / markets
SKY = (176, 208, 232)
SAND = (214, 178, 118)
ROCK = (122, 88, 58)
DARKROCK = (84, 60, 40)
SUN = (232, 164, 48)
FLAME1 = (214, 84, 20)
FLAME2 = (238, 150, 30)
FLAME3 = (248, 210, 70)
SEA = (38, 96, 140)
SEALIGHT = (120, 178, 210)
GREEN = (34, 110, 60)
TUNNEL = (52, 48, 44)
STEEL = (150, 148, 140)

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0); y0 = max(0, y0)
        x1 = min(self.w, x1); y1 = min(self.h, y1)
        for y in range(y0, y1):
            base = (y * self.w + x0) * 3
            for x in range(x0, x1):
                i = base + (x - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x0, x1, y, c, t=1):
        for yy in range(y, y + t):
            for x in range(x0, x1):
                self.set(x, yy, c)

    def vline(self, x, y0, y1, c, t=1):
        for xx in range(x, x + t):
            for y in range(y0, y1):
                self.set(xx, y, c)

    def rect(self, x0, y0, x1, y1, c, t=1):
        self.hline(x0, x1, y0, c, t)
        self.hline(x0, x1, y1 - t, c, t)
        self.vline(x0, y0, y1, c, t)
        self.vline(x1 - t, y0, y1, c, t)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0); dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy; x0 += sx
            if e2 <= dx:
                err += dx; y0 += sy

    def fill_circle(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, c)

    def circle(self, cx, cy, r, c, t=1):
        for k in range(t):
            rr = r - k
            for a in range(0, 360):
                th = math.radians(a)
                self.set(cx + int(rr * math.cos(th)), cy + int(rr * math.sin(th)), c)

    def fill_poly(self, pts, c):
        # scanline polygon fill (even-odd), deterministic
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[j]), y, int(xs[j + 1]) + 1, y + 1, c)

    def fill_ellipse(self, cx, cy, rx, ry, c):
        for y in range(cy - ry, cy + ry + 1):
            dy = (y - cy) / float(ry)
            dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, c)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 strings of 5 chars, '1' = ink.
FONT = {
    'A': ["01110","10001","10001","11111","10001","10001","10001"],
    'B': ["11110","10001","10001","11110","10001","10001","11110"],
    'C': ["01110","10001","10000","10000","10000","10001","01110"],
    'D': ["11110","10001","10001","10001","10001","10001","11110"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'F': ["11111","10000","10000","11110","10000","10000","10000"],
    'G': ["01110","10001","10000","10111","10001","10001","01111"],
    'H': ["10001","10001","10001","11111","10001","10001","10001"],
    'I': ["01110","00100","00100","00100","00100","00100","01110"],
    'J': ["00111","00010","00010","00010","00010","10010","01100"],
    'K': ["10001","10010","10100","11000","10100","10010","10001"],
    'L': ["10000","10000","10000","10000","10000","10000","11111"],
    'M': ["10001","11011","10101","10101","10001","10001","10001"],
    'N': ["10001","11001","10101","10011","10001","10001","10001"],
    'O': ["01110","10001","10001","10001","10001","10001","01110"],
    'P': ["11110","10001","10001","11110","10000","10000","10000"],
    'Q': ["01110","10001","10001","10001","10101","10010","01101"],
    'R': ["11110","10001","10001","11110","10100","10010","10001"],
    'S': ["01111","10000","10000","01110","00001","00001","11110"],
    'T': ["11111","00100","00100","00100","00100","00100","00100"],
    'U': ["10001","10001","10001","10001","10001","10001","01110"],
    'V': ["10001","10001","10001","10001","10001","01010","00100"],
    'W': ["10001","10001","10001","10101","10101","11011","10001"],
    'X': ["10001","10001","01010","00100","01010","10001","10001"],
    'Y': ["10001","10001","01010","00100","00100","00100","00100"],
    'Z': ["11111","00001","00010","00100","01000","10000","11111"],
    '0': ["01110","10001","10011","10101","11001","10001","01110"],
    '1': ["00100","01100","00100","00100","00100","00100","01110"],
    '2': ["01110","10001","00001","00110","01000","10000","11111"],
    '3': ["11111","00010","00100","00010","00001","10001","01110"],
    '4': ["00010","00110","01010","10010","11111","00010","00010"],
    '5': ["11111","10000","11110","00001","00001","10001","01110"],
    '6': ["00110","01000","10000","11110","10001","10001","01110"],
    '7': ["11111","00001","00010","00100","01000","01000","01000"],
    '8': ["01110","10001","10001","01110","10001","10001","01110"],
    '9': ["01110","10001","10001","01111","00001","00010","01100"],
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
    '.': ["00000","00000","00000","00000","00000","01100","01100"],
    ',': ["00000","00000","00000","00000","01100","00100","01000"],
    '-': ["00000","00000","00000","01110","00000","00000","00000"],
    "'": ["00100","00100","01000","00000","00000","00000","00000"],
    ':': ["00000","01100","01100","00000","01100","01100","00000"],
    ';': ["00000","01100","01100","00000","01100","00100","01000"],
    '!': ["00100","00100","00100","00100","00100","00000","00100"],
    '?': ["01110","10001","00001","00110","00100","00000","00100"],
    '(': ["00010","00100","01000","01000","01000","00100","00010"],
    ')': ["01000","00100","00010","00010","00010","00100","01000"],
    '%': ["11001","11010","00010","00100","01000","01011","10011"],
    '/': ["00001","00010","00010","00100","01000","01000","10000"],
    '&': ["01100","10010","10100","01000","10101","10010","01101"],
    '$': ["00100","01111","10100","01110","00101","11110","00100"],
    '+': ["00000","00100","00100","11111","00100","00100","00000"],
    '=': ["00000","00000","11111","00000","11111","00000","00000"],
    '"': ["01010","01010","01010","00000","00000","00000","00000"],
}

def text_width(s, scale):
    return len(s) * 6 * scale - scale

def draw_text(cv, x, y, s, scale, color):
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            row = g[r]
            for c in range(5):
                if row[c] == '1':
                    cv.fill_rect(cx + c * scale, y + r * scale,
                                 cx + (c + 1) * scale, y + (r + 1) * scale, color)
        cx += 6 * scale
    return cx

def draw_text_centered(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_width(s, scale) // 2, y, s, scale, color)

def wrap_lines(s, scale, max_w):
    words = s.upper().split(' ')
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_para(cv, x, y, s, scale, max_w, color, leading=None):
    lh = leading if leading is not None else 7 * scale + 4
    yy = y
    for ln in wrap_lines(s, scale, max_w):
        draw_text(cv, x, yy, ln, scale, color)
        yy += lh
    return yy

# ---------------------------------------------------------------- PNG encoder
def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack('>I', len(data)) + typ + data
        out += struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)
        return out

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', comp) + chunk(b'IEND', b''))

# ---------------------------------------------------------------- scenes
def draw_mine_scene(cv, x0, y0, x1, y1):
    """Desert copper mine at dusk. All shapes kept inside the box."""
    cv.fill_rect(x0, y0, x1, y1, SKY)
    cv.fill_circle(x0 + 64, y0 + 34, 22, SUN)
    ground = y1 - 62
    cv.fill_poly([(x0, ground), (x0 + 110, y0 + 44), (x0 + 220, ground)], (176, 140, 96))
    cv.fill_poly([(x0 + 160, ground), (x0 + 280, y0 + 58), (x0 + 400, ground)], (158, 122, 84))
    cv.fill_rect(x0, ground, x1, y1, SAND)
    # haul road
    cv.fill_poly([(x0, y1), (x0 + 170, ground), (x0 + 210, ground), (x0 + 70, y1)], (196, 158, 104))
    # headframe (mine tower), height fits the box
    bx, by = x0 + 400, ground
    cv.fill_poly([(bx, by - 56), (bx + 40, by - 56), (bx + 31, by), (bx + 9, by)], DARKROCK)
    cv.fill_rect(bx + 7, by - 68, bx + 33, by - 56, DARKROCK)
    cv.line(bx + 4, by - 56, bx + 36, by - 14, ROCK)
    cv.line(bx + 36, by - 56, bx + 4, by - 14, ROCK)
    cv.fill_circle(bx + 20, by - 74, 4, RED)  # warning beacon
    # conveyor line
    cv.line(bx, by - 34, bx - 130, by - 8, DARKROCK)
    cv.line(bx, by - 30, bx - 130, by - 4, DARKROCK)
    # spoil heaps
    cv.fill_poly([(x0 + 30, ground), (x0 + 90, ground - 34), (x0 + 150, ground)], ROCK)
    cv.fill_poly([(x0 + 480, ground), (x0 + 530, ground - 28), (x0 + 580, ground)], ROCK)
    cv.rect(x0, y0, x1, y1, INK, 2)

def draw_sea_scene(cv, x0, y0, x1, y1):
    """Strait at dusk: jet silhouette above waves, rescue boat below."""
    cv.fill_rect(x0, y0, x1, y1, SKY)
    cv.fill_circle(x1 - 52, y0 + 24, 16, SUN)
    sea_y = y0 + 62
    cv.fill_rect(x0, sea_y, x1, y1, SEA)
    for k in range(3):
        wy = sea_y + 10 + k * 14
        for x in range(x0, x1, 4):
            yy = wy + int(3 * math.sin((x - x0) / 18.0 + k * 1.7))
            cv.set(x, yy, SEALIGHT)
            cv.set(x + 1, yy, SEALIGHT)
    # jet silhouette (delta shape)
    jx, jy = x0 + 50, y0 + 18
    cv.fill_poly([(jx, jy), (jx + 130, jy + 14), (jx + 102, jy + 19),
                  (jx + 114, jy + 29), (jx + 84, jy + 22), (jx + 34, jy + 22),
                  (jx + 44, jy + 12)], INK)
    # rescue boat
    bx, by = x0 + (x1 - x0) // 2 - 36, y1 - 26
    cv.fill_poly([(bx, by), (bx + 72, by), (bx + 60, by + 14), (bx + 12, by + 14)], (210, 210, 200))
    cv.fill_rect(bx + 26, by - 12, bx + 44, by, (210, 210, 200))
    cv.fill_rect(bx + 33, by - 22, bx + 37, by - 12, RED)
    cv.rect(x0, y0, x1, y1, INK, 2)

def draw_tunnel_scene(cv, x0, y0, x1, y1):
    """Highway tunnel mouth with fire inside. Arch stays inside the box."""
    cv.fill_rect(x0, y0, x1, y1, (200, 196, 186))
    cx = (x0 + x1) // 2
    arch_y = y0 + 46
    # tunnel mouth: arched top (ellipse) + straight walls
    cv.fill_ellipse(cx, arch_y, 100, 42, TUNNEL)
    cv.fill_rect(cx - 100, arch_y, cx + 100, y1, TUNNEL)
    # road strip at the bottom
    cv.fill_rect(x0, y1 - 16, x1, y1, (90, 86, 80))
    for x in range(x0 + 16, x1 - 16, 44):
        cv.fill_rect(x, y1 - 10, x + 22, y1 - 6, (240, 230, 200))
    # flames
    fy = y1 - 16
    cv.fill_poly([(cx - 58, fy), (cx - 26, fy - 62), (cx - 8, fy - 32),
                  (cx + 10, fy - 70), (cx + 28, fy - 30), (cx + 54, fy - 54),
                  (cx + 60, fy)], FLAME1)
    cv.fill_poly([(cx - 36, fy), (cx - 14, fy - 42), (cx + 4, fy - 22),
                  (cx + 22, fy - 46), (cx + 38, fy)], FLAME2)
    cv.fill_poly([(cx - 18, fy), (cx - 4, fy - 28), (cx + 12, fy - 12),
                  (cx + 20, fy)], FLAME3)
    # smoke
    cv.fill_circle(cx - 52, arch_y - 6, 12, (120, 116, 110))
    cv.fill_circle(cx - 26, arch_y - 18, 15, (140, 136, 130))
    cv.fill_circle(cx + 44, arch_y - 10, 13, (120, 116, 110))
    cv.rect(x0, y0, x1, y1, INK, 2)

def draw_globe(cv, cx, cy, r):
    cv.fill_circle(cx, cy, r, SEA)
    cv.circle(cx, cy, r, INK, 2)
    # stylised continents as blobs
    cv.fill_circle(cx - r // 3, cy - r // 4, r // 4, GREEN)
    cv.fill_circle(cx + r // 4, cy + r // 6, r // 5, GREEN)
    cv.fill_circle(cx + r // 8, cy - r // 2, r // 7, GREEN)
    cv.fill_circle(cx - r // 6, cy + r // 2, r // 6, GREEN)
    # latitude lines
    for k in (-1, 0, 1):
        yy = cy + k * r // 2
        half = int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
        cv.hline(cx - half, cx + half, yy, SEALIGHT, 1)

def draw_markets(cv, x0, y0):
    """Horizontal bars: Friday's market moves. Returns the y below."""
    rows = [
        ("S&P 500", "-1.47%", 147, RED),
        ("NASDAQ", "-2.37%", 237, RED),
        ("DOW", "-0.77%", 77, RED),
        ("NIKKEI", "-2.70%", 270, RED),
        ("GOLD", "+0.33%", 33, GREEN),
    ]
    yy = y0
    for name, val, mag, col in rows:
        draw_text(cv, x0, yy, name, 2, INK)
        bar_x = x0 + 104
        bar_w = int(mag * 0.42)
        cv.fill_rect(bar_x, yy + 1, bar_x + bar_w, yy + 13, col)
        draw_text(cv, bar_x + bar_w + 8, yy, val, 2, col)
        yy += 19
    draw_text(cv, x0, yy + 4, "JOBS: -6,000 IN NOV.", 2, INK)
    return yy + 22

# ---------------------------------------------------------------- front page
def build():
    cv = Canvas(W, H, PAPER)
    M = 24                      # margin
    R = W - M                   # right edge

    # --- masthead (y 22..146)
    cv.hline(M, R, 22, INK, 3)
    draw_text_centered(cv, W // 2, 34, "THE WORLD TODAY", 8, INK)
    draw_text_centered(cv, W // 2, 100, "SATURDAY, 5 DECEMBER 2026", 2, INK)
    draw_text_centered(cv, W // 2, 120, "ONE DAY - ONE PAGE - THE WORLD IN BRIEF", 2, GREY)
    cv.hline(M, R, 140, INK, 3)
    cv.hline(M, R, 146, INK, 1)

    # --- lead story: Reko Diq (y 160..472)
    y = 160
    draw_text(cv, M, y, "LEAD STORY - PAKISTAN", 2, RED)
    y += 22
    draw_text(cv, M, y, "MILITANTS SEIZE HOSTAGES AT", 4, INK)
    y += 34
    draw_text(cv, M, y, "PAKISTAN COPPER-GOLD MINE", 4, INK)
    y += 42
    draw_text(cv, M, y, "FIVE KILLED AS GUNMEN STORM BARRICK'S REKO DIQ SITE;", 2, INK)
    y += 18
    draw_text(cv, M, y, "SECURITY FORCES LAUNCH RESCUE OPERATION", 2, INK)
    y += 24
    img_x0, img_y0, img_x1, img_y1 = M, y, M + 560, y + 150
    draw_mine_scene(cv, img_x0, img_y0, img_x1, img_y1)
    draw_text(cv, M, img_y1 + 8, "THE REKO DIQ MINE, BALOCHISTAN - DRAWN FROM REPORTS", 1, GREY)
    bx = M + 580
    end = draw_para(cv, bx, y,
                    "ARMED MILITANTS ATTACKED BARRICK MINING'S REKO DIQ "
                    "PROJECT IN BALOCHISTAN EARLY ON SATURDAY, KILLING FIVE "
                    "AND TAKING ABOUT TWO DOZEN WORKERS HOSTAGE.",
                    2, R - bx, INK)
    draw_para(cv, bx, end + 8,
              "THE PRIME MINISTER CALLED FREEING THEM THE TOP PRIORITY.",
              2, R - bx, INK)
    y = img_y1 + 28
    cv.hline(M, R, y, INK, 2)
    y += 14

    # --- second row: F-16 (left) and Fujian tunnel (right)
    col_w = (R - M - 24) // 2
    lx, rx = M, M + col_w + 24
    y0 = y
    draw_text(cv, lx, y0, "STRAIT OF HORMUZ", 2, RED)
    draw_text(cv, lx, y0 + 20, "F-16 DOWN, PILOT", 3, INK)
    draw_text(cv, lx, y0 + 44, "RESCUED AT SEA", 3, INK)
    draw_sea_scene(cv, lx, y0 + 70, lx + col_w, y0 + 190)
    draw_para(cv, lx, y0 + 198,
              "A US F-16 WENT DOWN NEAR THE STRAIT ON FRIDAY. THE PILOT "
              "EJECTED OFF OMAN AND WAS PICKED UP BY A US DRONE BOAT.",
              2, col_w, INK)
    draw_text(cv, rx, y0, "CHINA - FUJIAN", 2, RED)
    draw_text(cv, rx, y0 + 20, "TUNNEL FIRE KILLS 26", 3, INK)
    draw_text(cv, rx, y0 + 44, "ON EXPRESSWAY", 3, INK)
    draw_tunnel_scene(cv, rx, y0 + 70, rx + col_w, y0 + 190)
    draw_para(cv, rx, y0 + 198,
              "A TRUCK CAUGHT FIRE INSIDE THE JIKENG TUNNEL LATE ON FRIDAY. "
              "HEAVY SMOKE TRAPPED VEHICLES BEHIND IT. 26 PEOPLE DIED.",
              2, col_w, INK)
    y = y0 + 198 + 54 + 12
    cv.hline(M, R, y, INK, 2)
    y += 14

    # --- third row: markets | Kyiv | climate
    y0 = y
    c1 = M
    c2 = M + 340
    c3 = M + 680
    draw_text(cv, c1, y0, "ECONOMY - USA", 2, RED)
    draw_text(cv, c1, y0 + 22, "MARKETS - FRIDAY", 2, INK)
    draw_markets(cv, c1, y0 + 44)
    cv.vline(c2 - 12, y0, y0 + 168, GREY, 1)
    draw_text(cv, c2, y0, "UKRAINE - KYIV", 2, RED)
    draw_text(cv, c2, y0 + 22, "RUSSIAN STRIKES", 3, INK)
    draw_text(cv, c2, y0 + 46, "KILL FOUR IN KYIV", 3, INK)
    draw_para(cv, c2, y0 + 78,
              "MISSILES HIT THE CAPITAL AND KANIV AS WINTER ARRIVES. THE "
              "EU SAID THE STRIKES COULD BE WAR CRIMES.",
              2, 300, INK)
    cv.vline(c3 - 12, y0, y0 + 168, GREY, 1)
    draw_text(cv, c3, y0, "CLIMATE - WORLD", 2, RED)
    draw_globe(cv, c3 + 56, y0 + 60, 38)
    draw_text(cv, c3 + 112, y0 + 34, "STRONGEST", 2, INK)
    draw_text(cv, c3 + 112, y0 + 52, "EL NINO ON", 2, INK)
    draw_text(cv, c3 + 112, y0 + 70, "RECORD", 2, INK)
    draw_para(cv, c3, y0 + 112,
              "THE UN WEATHER AGENCY SAID THIS EL NINO IS THE STRONGEST "
              "SINCE 1950.",
              2, 296, INK)
    y = y0 + 168
    cv.hline(M, R, y, INK, 3)

    # --- footer
    y += 12
    draw_text_centered(cv, W // 2, y, "ALSO TODAY: GAMBIANS VOTE IN A PRESIDENTIAL ELECTION", 2, INK)
    y += 20
    draw_text_centered(cv, W // 2, y,
        "SOURCES: REUTERS - WION - EURONEWS - US BUREAU OF LABOR STATISTICS - WMO", 1, GREY)
    y += 14
    draw_text_centered(cv, W // 2, y,
        "DRAWN AND WRITTEN BY AN AI PICTURE EDITOR - SATURDAY 5 DECEMBER 2026", 1, GREY)

    return cv

def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'entry.png')
    out = os.path.normpath(out)
    data = encode_png(build())
    with open(out, 'wb') as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (out, len(data)))

if __name__ == '__main__':
    main()
