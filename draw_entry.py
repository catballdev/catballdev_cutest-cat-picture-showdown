"""
Pure-Python entry picture renderer and PNG writer.

This module implements draw_picture(path) using only the Python
standard library (zlib, struct, math) so it runs in minimal sandboxes
without Pillow. It rasterizes shapes into a supersampled RGB buffer and
encodes a PNG with zlib-compressed IDAT.
"""

from pathlib import Path
import struct
import zlib
import math


def _hex(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


class Canvas:
    def __init__(self, w, h, bg=(255, 255, 255)):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        r, g, b = bg
        row = bytes([r, g, b]) * w
        for y in range(h):
            off = y * w * 3
            self.buf[off:off + w * 3] = row

    def blend_pixel(self, x, y, color, alpha):
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * 3
        br = self.buf[i]
        bg = self.buf[i + 1]
        bb = self.buf[i + 2]
        a = alpha / 255.0
        nr = int(br * (1 - a) + color[0] * a)
        ng = int(bg * (1 - a) + color[1] * a)
        nb = int(bb * (1 - a) + color[2] * a)
        self.buf[i] = nr
        self.buf[i + 1] = ng
        self.buf[i + 2] = nb

    def set_pixel(self, x, y, color):
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * 3
        self.buf[i] = color[0]
        self.buf[i + 1] = color[1]
        self.buf[i + 2] = color[2]

    def write_png(self, path):
        raw = bytearray()
        for y in range(self.h):
            raw.append(0)
            off = y * self.w * 3
            raw.extend(self.buf[off:off + self.w * 3])
        comp = zlib.compress(bytes(raw), level=9)

        def chunk(tag, data):
            return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

        with open(path, 'wb') as f:
            f.write(b'\x89PNG\r\n\x1a\n')
            ihdr = struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)
            f.write(chunk(b'IHDR', ihdr))
            f.write(chunk(b'IDAT', comp))
            f.write(chunk(b'IEND', b''))


def draw_picture(path):
    out_w = 1024
    scale = 2
    W = out_w * scale
    H = W

    top = _hex('#fff3e0')
    bot = _hex('#ffd9b3')
    bokeh_col = _hex('#ffe6ec')
    head_col = _hex('#fff8f0')
    inner_ear = _hex('#ffb6c1')
    eye_col = _hex('#4a2c1a')
    nose_col = _hex('#ff8fa3')
    blush_col = _hex('#ffc2d1')
    bow_col = _hex('#e63946')
    tail_col = _hex('#f4a259')
    shadow_col = _hex('#d9bfa8')

    c = Canvas(W, H, bg=(0, 0, 0))
    for y in range(H):
        t = y / (H - 1)
        r = int(top[0] * (1 - t) + bot[0] * t)
        g = int(top[1] * (1 - t) + bot[1] * t)
        b = int(top[2] * (1 - t) + bot[2] * t)
        off = y * W * 3
        c.buf[off:off + W * 3] = bytes([r, g, b]) * W

    def draw_filled_ellipse(cx, cy, rx, ry, color, alpha=255):
        y0 = max(0, int(math.floor(cy - ry)))
        y1 = min(H - 1, int(math.ceil(cy + ry)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / ry
            v = 1 - dy * dy
            if v <= 0:
                continue
            dx = rx * math.sqrt(v)
            x0 = max(0, int(math.floor(cx - dx)))
            x1 = min(W - 1, int(math.ceil(cx + dx)))
            for x in range(x0, x1 + 1):
                c.blend_pixel(x, y, color, alpha)

    def draw_circle_soft(cx, cy, r, color, a_max=120):
        y0 = max(0, int(math.floor(cy - r)))
        y1 = min(H - 1, int(math.ceil(cy + r)))
        for y in range(y0, y1 + 1):
            dy = y - cy
            for x in range(max(0, int(math.floor(cx - r))), min(W - 1, int(math.ceil(cx + r))) + 1):
                dx = x - cx
                d = math.hypot(dx, dy)
                if d <= r:
                    a = int(a_max * (1 - (d / r)))
                    if a > 0:
                        c.blend_pixel(x, y, color, a)

    def draw_line_thick(x0, y0, x1, y1, thickness, color, alpha=255):
        xmin = max(0, int(min(x0, x1) - thickness))
        xmax = min(W - 1, int(max(x0, x1) + thickness))
        ymin = max(0, int(min(y0, y1) - thickness))
        ymax = min(H - 1, int(max(y0, y1) + thickness))
        dx = x1 - x0
        dy = y1 - y0
        denom = dx * dx + dy * dy
        for y in range(ymin, ymax + 1):
            for x in range(xmin, xmax + 1):
                t = 0.0
                if denom != 0:
                    t = ((x - x0) * dx + (y - y0) * dy) / denom
                    t = max(0.0, min(1.0, t))
                px = x0 + t * dx
                py = y0 + t * dy
                dist = math.hypot(x - px, y - py)
                if dist <= thickness:
                    c.blend_pixel(x, y, color, alpha)

    cx = W // 2
    cy = H // 2 - int(60 * scale)

    margin = int(120 * scale)
    draw_circle_soft(margin, margin, int(80 * scale), bokeh_col, a_max=60)
    draw_circle_soft(W - margin, int(margin * 1.3), int(60 * scale), bokeh_col, a_max=48)
    draw_circle_soft(W - int(margin * 1.2), H - margin, int(90 * scale), bokeh_col, a_max=50)
    draw_circle_soft(int(margin * 1.1), H - int(margin * 1.2), int(70 * scale), bokeh_col, a_max=40)

    draw_filled_ellipse(cx, cy + int(300 * scale), int(360 * scale), int(80 * scale), shadow_col, alpha=140)

    draw_filled_ellipse(cx, cy + int(340 * scale), int(300 * scale), int(220 * scale), head_col)
    draw_filled_ellipse(cx - int(140 * scale), cy + int(490 * scale), int(40 * scale), int(30 * scale), head_col)
    draw_filled_ellipse(cx + int(140 * scale), cy + int(490 * scale), int(40 * scale), int(30 * scale), head_col)

    for ang in range(200, 321, 6):
        a = math.radians(ang)
        tx = cx + int(420 * scale * math.cos(a))
        ty = cy + int(320 * scale * math.sin(a))
        draw_filled_ellipse(tx, ty, int(28 * scale), int(28 * scale), tail_col)
        draw_filled_ellipse(tx + int(12 * scale), ty - int(6 * scale), int(12 * scale), int(12 * scale), head_col)

    draw_filled_ellipse(cx, cy, int(280 * scale), int(280 * scale), head_col)

    draw_filled_ellipse(cx - int(180 * scale), cy - int(300 * scale), int(100 * scale), int(120 * scale), head_col)
    draw_filled_ellipse(cx - int(170 * scale), cy - int(310 * scale), int(64 * scale), int(80 * scale), inner_ear,)
    draw_filled_ellipse(cx + int(180 * scale), cy - int(300 * scale), int(100 * scale), int(120 * scale), head_col)
    draw_filled_ellipse(cx + int(170 * scale), cy - int(310 * scale), int(64 * scale), int(80 * scale), inner_ear)

    bx = cx + int(140 * scale)
    by = cy - int(370 * scale)
    draw_filled_ellipse(bx - int(18 * scale), by, int(36 * scale), int(24 * scale), bow_col)
    draw_filled_ellipse(bx + int(18 * scale), by, int(36 * scale), int(24 * scale), bow_col)
    draw_filled_ellipse(bx, by, int(14 * scale), int(12 * scale), bow_col)

    for off in (-36, 0, 36):
        draw_filled_ellipse(cx + int(off * scale), cy - int(520 * scale) + int(12 * scale), int(26 * scale), int(14 * scale), (120, 110, 100), alpha=200)

    eye_w = int(160 * scale)
    eye_h = int(220 * scale)
    eye_dx = int(140 * scale)
    eye_y = cy - int(80 * scale)
    draw_filled_ellipse(cx - eye_dx, eye_y, eye_w // 2, eye_h // 2, eye_col)
    draw_filled_ellipse(cx + eye_dx, eye_y, eye_w // 2, eye_h // 2, eye_col)
    draw_filled_ellipse(cx - eye_dx + int(16 * scale), eye_y - int(18 * scale), int(72 * scale) // 2, int(72 * scale) // 2, (255, 255, 255))
    draw_filled_ellipse(cx + eye_dx + int(16 * scale), eye_y - int(18 * scale), int(72 * scale) // 2, int(72 * scale) // 2, (255, 255, 255))
    draw_filled_ellipse(cx - eye_dx + int(60 * scale), eye_y + int(36 * scale), int(24 * scale) // 2, int(24 * scale) // 2, (255, 255, 255))
    draw_filled_ellipse(cx + eye_dx + int(60 * scale), eye_y + int(36 * scale), int(24 * scale) // 2, int(24 * scale) // 2, (255, 255, 255))

    nose_cx = cx
    nose_cy = cy - int(10 * scale)
    draw_filled_ellipse(nose_cx, nose_cy + int(8 * scale), int(18 * scale), int(14 * scale), nose_col)

    draw_line_thick(nose_cx - int(30 * scale), nose_cy + int(36 * scale), nose_cx, nose_cy + int(60 * scale), int(6 * scale), (80, 60, 50))
    draw_line_thick(nose_cx, nose_cy + int(60 * scale), nose_cx + int(30 * scale), nose_cy + int(36 * scale), int(6 * scale), (80, 60, 50))

    for oy in (-6, 6, 18):
        draw_line_thick(nose_cx - int(12 * scale), nose_cy + int(6 * scale) + int(oy * scale), nose_cx - int(180 * scale), nose_cy + int(6 * scale) + int(oy * scale), int(4 * scale), (160, 160, 160), alpha=220)
        draw_line_thick(nose_cx + int(12 * scale), nose_cy + int(6 * scale) + int(oy * scale), nose_cx + int(180 * scale), nose_cy + int(6 * scale) + int(oy * scale), int(4 * scale), (160, 160, 160), alpha=220)

    draw_filled_ellipse(cx - int(210 * scale), cy + int(60 * scale), int(60 * scale), int(36 * scale), blush_col, alpha=200)
    draw_filled_ellipse(cx + int(210 * scale), cy + int(60 * scale), int(60 * scale), int(36 * scale), blush_col, alpha=200)

    def draw_heart(cxh, cyh, s=1.0):
        r = int(12 * scale * s)
        draw_filled_ellipse(cxh - r // 2, cyh - r // 2, r, r, bow_col)
        draw_filled_ellipse(cxh + r // 2, cyh - r // 2, r, r, bow_col)
        ymin = cyh
        for y in range(ymin, ymin + int(16 * scale * s) + 1):
            t = (y - ymin) / (16 * scale * s)
            halfw = int((1 - t) * r * 1.0)
            for x in range(cxh - halfw, cxh + halfw + 1):
                c.blend_pixel(x, y, bow_col, 255)

    draw_heart(cx - int(300 * scale), cy - int(200 * scale), 1.1)
    draw_heart(cx + int(260 * scale), cy - int(260 * scale), 0.9)
    draw_heart(cx + int(120 * scale), cy - int(320 * scale), 0.8)

    out = Canvas(out_w, out_w, bg=(0, 0, 0))
    for y in range(out.h):
        for x in range(out.w):
            sx = x * scale
            sy = y * scale
            r = g = b = 0
            for yy in (0, 1):
                for xx in (0, 1):
                    i = ((sy + yy) * W + (sx + xx)) * 3
                    r += c.buf[i]
                    g += c.buf[i + 1]
                    b += c.buf[i + 2]
            out.set_pixel(x, y, (r // 4, g // 4, b // 4))

    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    out.write_png(str(p))


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    draw_picture(here / 'entry.png')
