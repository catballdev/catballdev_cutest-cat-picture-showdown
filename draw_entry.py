from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter


def _hex_to_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def draw_picture(path):
    # Draw at 2x and downscale for smooth edges
    scale = 2
    out_w = 1024
    W = out_w * scale
    H = W

    # Colors
    top_col = _hex_to_rgb('#fff3e0')
    bot_col = _hex_to_rgb('#ffd9b3')
    bokeh_col = _hex_to_rgb('#ffe6ec')
    head_col = _hex_to_rgb('#fff8f0')
    inner_ear = _hex_to_rgb('#ffb6c1')
    eye_col = _hex_to_rgb('#4a2c1a')
    nose_col = _hex_to_rgb('#ff8fa3')
    blush_col = _hex_to_rgb('#ffc2d1')
    bow_col = _hex_to_rgb('#e63946')
    tail_col = _hex_to_rgb('#f4a259')
    shadow_col = _hex_to_rgb('#d9bfa8')

    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Background gradient (vertical)
    for y in range(H):
        t = y / (H - 1)
        r = int(top_col[0] * (1 - t) + bot_col[0] * t)
        g = int(top_col[1] * (1 - t) + bot_col[1] * t)
        b = int(top_col[2] * (1 - t) + bot_col[2] * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b))

    # Bokeh circles in corners (soft)
    bokeh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bokeh)
    def _bokeh(x, y, r, a):
        bd.ellipse([x - r, y - r, x + r, y + r], fill=(bokeh_col[0], bokeh_col[1], bokeh_col[2], a))

    margin = int(120 * scale)
    _bokeh(margin, margin, int(80 * scale), 60)
    _bokeh(W - margin, margin * 1.3, int(60 * scale), 48)
    _bokeh(W - margin * 1.2, H - margin, int(90 * scale), 50)
    _bokeh(margin * 1.1, H - margin * 1.2, int(70 * scale), 40)
    bokeh = bokeh.filter(ImageFilter.GaussianBlur(radius=14))
    img = Image.alpha_composite(img, bokeh)
    draw = ImageDraw.Draw(img)

    # Positions and sizes (scaled)
    cx = W // 2
    cy = H // 2 - int(60 * scale)
    head_w = int(560 * scale)
    head_h = int(560 * scale)

    # Ground shadow (under body area)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([cx - int(360 * scale), cy + int(240 * scale), cx + int(360 * scale), cy + int(360 * scale)], fill=(shadow_col[0], shadow_col[1], shadow_col[2], 220))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=50))
    img = Image.alpha_composite(img, sh)
    draw = ImageDraw.Draw(img)

    # Body (rounded) below head
    body = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    bd.ellipse([cx - int(300 * scale), cy + int(160 * scale), cx + int(300 * scale), cy + int(600 * scale)], fill=head_col + (255,))
    # front paws
    bd.ellipse([cx - int(180 * scale), cy + int(430 * scale), cx - int(100 * scale), cy + int(520 * scale)], fill=head_col + (255,))
    bd.ellipse([cx + int(100 * scale), cy + int(430 * scale), cx + int(180 * scale), cy + int(520 * scale)], fill=head_col + (255,))
    img = Image.alpha_composite(img, body)
    draw = ImageDraw.Draw(img)

    # Tail: thick arc curling from right
    td = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(td)
    tail_box = [cx + int(220 * scale), cy + int(140 * scale), cx + int(740 * scale), cy + int(640 * scale)]
    tdr.arc(tail_box, start=200, end=320, fill=tail_col + (255,), width=int(56 * scale))
    # cream stripe along the tail (smaller arc)
    tdr.arc([tail_box[0] + int(36 * scale), tail_box[1] + int(24 * scale), tail_box[2] - int(36 * scale), tail_box[3] - int(24 * scale)], start=200, end=320, fill=head_col + (255,), width=int(28 * scale))
    td = td.filter(ImageFilter.GaussianBlur(radius=2))
    img = Image.alpha_composite(img, td)
    draw = ImageDraw.Draw(img)

    # Head
    head_box = [cx - head_w // 2, cy - head_h // 2, cx + head_w // 2, cy + head_h // 2]
    draw.ellipse(head_box, fill=head_col)

    # Ears (triangles with inner pink)
    ear_w = int(170 * scale)
    ear_h = int(200 * scale)
    left_ear = [(cx - int(220 * scale), cy - int(260 * scale)), (cx - int(120 * scale), cy - int(460 * scale)), (cx - int(40 * scale), cy - int(260 * scale))]
    right_ear = [(cx + int(220 * scale), cy - int(260 * scale)), (cx + int(120 * scale), cy - int(460 * scale)), (cx + int(40 * scale), cy - int(260 * scale))]
    draw.polygon(left_ear, fill=head_col)
    draw.polygon(right_ear, fill=head_col)
    # inner ears
    draw.polygon([(p[0] + int(18 * scale), p[1] - int(8 * scale)) for p in left_ear], fill=inner_ear)
    draw.polygon([(p[0] - int(18 * scale), p[1] - int(8 * scale)) for p in right_ear], fill=inner_ear)

    # Tiny red bow on right ear
    bow_cx = cx + int(140 * scale)
    bow_cy = cy - int(370 * scale)
    bl = [(bow_cx - int(36 * scale), bow_cy), (bow_cx - int(8 * scale), bow_cy - int(28 * scale)), (bow_cx + int(8 * scale), bow_cy + int(12 * scale))]
    br = [(bow_cx + int(36 * scale), bow_cy), (bow_cx + int(8 * scale), bow_cy - int(28 * scale)), (bow_cx - int(8 * scale), bow_cy + int(12 * scale))]
    draw.polygon(bl, fill=bow_col)
    draw.polygon(br, fill=bow_col)
    draw.ellipse([bow_cx - int(14 * scale), bow_cy - int(12 * scale), bow_cx + int(14 * scale), bow_cy + int(12 * scale)], fill=bow_col)

    # Tuft of fur
    tuft_x = cx
    tuft_y = cy - int(520 * scale)
    for i, off in enumerate((-36, 0, 36)):
        draw.arc([tuft_x + int(off * scale) - int(26 * scale), tuft_y - int(12 * scale), tuft_x + int(off * scale) + int(26 * scale), tuft_y + int(36 * scale)], start=200, end=340, fill=(120, 110, 100), width=int(6 * scale))

    # Eyes: big ovals
    eye_w = int(160 * scale)
    eye_h = int(220 * scale)
    eye_dx = int(140 * scale)
    eye_y = cy - int(80 * scale)
    left_eye = [cx - eye_dx - eye_w // 2, eye_y - eye_h // 2, cx - eye_dx + eye_w // 2, eye_y + eye_h // 2]
    right_eye = [cx + eye_dx - eye_w // 2, eye_y - eye_h // 2, cx + eye_dx + eye_w // 2, eye_y + eye_h // 2]
    draw.ellipse(left_eye, fill=eye_col)
    draw.ellipse(right_eye, fill=eye_col)
    # Highlights and subtle iris gradient to make eyes sparkly
    hl_r = int(72 * scale)
    # Main big highlight
    draw.ellipse([left_eye[0] + int(16 * scale), left_eye[1] + int(18 * scale), left_eye[0] + int(16 * scale) + hl_r, left_eye[1] + int(18 * scale) + hl_r], fill=(255, 255, 255))
    draw.ellipse([right_eye[0] + int(16 * scale), right_eye[1] + int(18 * scale), right_eye[0] + int(16 * scale) + hl_r, right_eye[1] + int(18 * scale) + hl_r], fill=(255, 255, 255))
    # Secondary small highlights
    draw.ellipse([left_eye[2] - int(64 * scale), left_eye[1] + int(36 * scale), left_eye[2] - int(64 * scale) + int(24 * scale), left_eye[1] + int(36 * scale) + int(24 * scale)], fill=(255, 255, 255))
    draw.ellipse([right_eye[2] - int(64 * scale), right_eye[1] + int(36 * scale), right_eye[2] - int(64 * scale) + int(24 * scale), right_eye[1] + int(36 * scale) + int(24 * scale)], fill=(255, 255, 255))

    # Iris subtle radial lighter rim: draw concentric ellipses with increasing transparency
    iris = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(iris)
    for i, a in enumerate((80, 40, 20)):
        pad = int(i * 8 * scale)
        idraw.ellipse([left_eye[0] + pad, left_eye[1] + pad, left_eye[2] - pad, left_eye[3] - pad], outline=(230, 190, 150, a), width=int(6 * scale))
        idraw.ellipse([right_eye[0] + pad, right_eye[1] + pad, right_eye[2] - pad, right_eye[3] - pad], outline=(230, 190, 150, a), width=int(6 * scale))
    iris = iris.filter(ImageFilter.GaussianBlur(radius=6))
    img = Image.alpha_composite(img, iris)
    draw = ImageDraw.Draw(img)

    # Nose
    nose_w = int(36 * scale)
    nose_h = int(28 * scale)
    nose_cx = cx
    nose_cy = cy - int(10 * scale)
    nose = [(nose_cx - nose_w // 2, nose_cy), (nose_cx + nose_w // 2, nose_cy), (nose_cx, nose_cy + nose_h)]
    draw.polygon(nose, fill=nose_col)

    # Mouth: small omega using arcs
    mouth_y = nose_cy + int(36 * scale)
    draw.arc([nose_cx - int(30 * scale), mouth_y - int(8 * scale), nose_cx, mouth_y + int(28 * scale)], start=200, end=320, fill=(80, 60, 50), width=int(6 * scale))
    draw.arc([nose_cx, mouth_y - int(8 * scale), nose_cx + int(30 * scale), mouth_y + int(28 * scale)], start=220, end=340, fill=(80, 60, 50), width=int(6 * scale))

    # Whiskers
    # Whiskers: draw thinner main strokes and a faint blurred layer for softness
    whisk = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    wdraw = ImageDraw.Draw(whisk)
    for i, oy in enumerate((-6, 6, 18)):
        wdraw.line([(nose_cx - int(12 * scale), nose_cy + int(6 * scale) + int(oy * scale)), (nose_cx - int(180 * scale), nose_cy + int(6 * scale) + int(oy * scale))], fill=(160, 160, 160, 255), width=int(4 * scale))
        wdraw.line([(nose_cx + int(12 * scale), nose_cy + int(6 * scale) + int(oy * scale)), (nose_cx + int(180 * scale), nose_cy + int(6 * scale) + int(oy * scale))], fill=(160, 160, 160, 255), width=int(4 * scale))
    # soft halo
    whisk = whisk.filter(ImageFilter.GaussianBlur(radius=3))
    img = Image.alpha_composite(img, whisk)
    draw = ImageDraw.Draw(img)

    # subtle head shading for roundness
    shade = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse([head_box[0] + int(40 * scale), head_box[1] + int(40 * scale), head_box[2] - int(40 * scale), head_box[3] - int(20 * scale)], fill=(230, 210, 200, 28))
    shade = shade.filter(ImageFilter.GaussianBlur(radius=28))
    img = Image.alpha_composite(img, shade)
    draw = ImageDraw.Draw(img)

    # Blush
    draw.ellipse([cx - int(260 * scale), cy + int(20 * scale), cx - int(160 * scale), cy + int(100 * scale)], fill=blush_col)
    draw.ellipse([cx + int(160 * scale), cy + int(20 * scale), cx + int(260 * scale), cy + int(100 * scale)], fill=blush_col)

    # Floating hearts
    def draw_heart(cxh, cyh, s):
        # two circles + triangle
        r = int(12 * scale * s)
        h = Image.new('RGBA', (W, H), (0,0,0,0))
        hd = ImageDraw.Draw(h)
        hd.ellipse([cxh - r, cyh - r, cxh, cyh], fill=bow_col + (255,))
        hd.ellipse([cxh, cyh - r, cxh + r, cyh], fill=bow_col + (255,))
        hd.polygon([(cxh - r, cyh), (cxh + r, cyh), (cxh, cyh + int(16 * scale * s))], fill=bow_col + (255,))
        return h

    hearts = [draw_heart(cx - int(300 * scale), cy - int(200 * scale), 1.1),
              draw_heart(cx + int(260 * scale), cy - int(260 * scale), 0.9),
              draw_heart(cx + int(120 * scale), cy - int(320 * scale), 0.8)]
    for h in hearts:
        img = Image.alpha_composite(img, h)

    # Composite finished; downscale to target size
    out = img.convert('RGBA').resize((out_w, out_w), resample=Image.LANCZOS).convert('RGB')

    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    # Save with optimization
    out.save(p, 'PNG', optimize=True, compress_level=9)


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    draw_picture(here / 'entry.png')
