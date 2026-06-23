#!/usr/bin/env python3
"""
Voyager Tarot-style cinematic storyboard — four panels, photo-collage aesthetic.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ─── Canvas ────────────────────────────────────────────────────────────────────
W, H = 2400, 1400          # total canvas
PW, PH = W // 2, H // 2   # panel size
SEED = 42
random.seed(SEED)

# ─── Palette ───────────────────────────────────────────────────────────────────
AMBER_GOLD   = (212, 155,  50)
WARM_ORANGE  = (210, 100,  30)
DEEP_AMBER   = (160,  90,  20)
RICH_CREAM   = (245, 220, 160)
DEEP_BLUE    = ( 15,  35,  80)
COSMIC_BLUE  = ( 25,  55, 130)
OCEAN_TEAL   = ( 20,  90, 110)
COLD_CYAN    = ( 60, 170, 200)
STAR_WHITE   = (255, 250, 230)
BLUSH_ROSE   = (200, 100,  80)
LEAF_GREEN   = ( 60, 130,  60)
CACTUS_GREEN = ( 50, 120,  70)
COIN_GOLD    = (220, 180,  60)
RUBY_RED     = (180,  40,  40)
GOBLET_ROSE  = (200, 120, 100)
STONE_GREY   = (140, 130, 120)
CRACK_DARK   = ( 50,  40,  35)

# ─── Helpers ───────────────────────────────────────────────────────────────────

def lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

def gradient_rect(draw, x0, y0, x1, y1, c_top, c_bot, steps=None):
    steps = steps or (y1 - y0)
    for i in range(steps):
        t = i / max(steps - 1, 1)
        c = lerp_color(c_top, c_bot, t)
        yy = y0 + int(i * (y1 - y0) / steps)
        draw.rectangle([x0, yy, x1, yy + max(1, (y1 - y0) // steps)], fill=c)

def horizontal_gradient(draw, x0, y0, x1, y1, c_left, c_right, steps=None):
    steps = steps or (x1 - x0)
    for i in range(steps):
        t = i / max(steps - 1, 1)
        c = lerp_color(c_left, c_right, t)
        xx = x0 + int(i * (x1 - x0) / steps)
        draw.rectangle([xx, y0, xx + max(1, (x1 - x0) // steps), y1], fill=c)

def scatter_stars(draw, x0, y0, x1, y1, count=120, rng=None):
    rng = rng or random
    for _ in range(count):
        sx = rng.randint(x0, x1)
        sy = rng.randint(y0, y1)
        sr = rng.choice([1, 1, 1, 2])
        alpha = rng.randint(120, 255)
        c = (STAR_WHITE[0], STAR_WHITE[1], STAR_WHITE[2])
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=c)

def planet_sphere(img, cx, cy, r, c_bright, c_dark, glow=True):
    draw = ImageDraw.Draw(img)
    # soft glow halo
    if glow:
        for offset in range(r + 20, r - 1, -4):
            t = 1 - (offset - r) / 20
            gc = lerp_color((0, 0, 0), c_bright, t * 0.25)
            draw.ellipse([cx - offset, cy - offset, cx + offset, cy + offset], fill=gc)
    # sphere gradient
    for y in range(cy - r, cy + r):
        dy = y - cy
        if abs(dy) > r:
            continue
        dx = math.sqrt(r * r - dy * dy)
        x_left  = int(cx - dx)
        x_right = int(cx + dx)
        # shading: bright top-left, dark bottom-right
        for x in range(x_left, x_right + 1):
            nx = (x - cx) / r  # -1..1
            ny = (y - cy) / r
            light = max(0, min(1, 0.5 - 0.5 * nx + 0.5 - 0.5 * ny))
            col = lerp_color(c_dark, c_bright, light ** 0.7)
            draw.point((x, y), fill=col)

def draw_coin(draw, cx, cy, r, label=None):
    # outer ring
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(200, 165, 40), outline=(160, 130, 20), width=2)
    # inner circle
    ir = int(r * 0.7)
    draw.ellipse([cx-ir, cy-ir, cx+ir, cy+ir], fill=(230, 190, 60))
    # shine arc
    draw.arc([cx-ir, cy-ir, cx+ir//2, cy], start=200, end=300, fill=(255, 230, 120), width=2)

def draw_goblet(draw, cx, cy, w, h, fill_color, stem_h=None):
    stem_h = stem_h or h // 3
    # bowl
    bowl_top = cy - h // 2
    bowl_bot = cy + h // 3
    draw.ellipse([cx - w//2, bowl_top, cx + w//2, bowl_top + 15], fill=fill_color)
    draw.polygon([
        cx - w//2, bowl_top + 8,
        cx + w//2, bowl_top + 8,
        cx + w//6, bowl_bot,
        cx - w//6, bowl_bot,
    ], fill=fill_color)
    draw.ellipse([cx - w//2, bowl_top, cx + w//2, bowl_top + h//2], fill=fill_color, outline=(255,255,255,80))
    # stem
    draw.rectangle([cx - 5, bowl_bot, cx + 5, bowl_bot + stem_h], fill=(180, 150, 80))
    # base
    bw = w // 2
    draw.ellipse([cx - bw, bowl_bot + stem_h - 5, cx + bw, bowl_bot + stem_h + 10], fill=(180, 150, 80))

def draw_flower(draw, cx, cy, r, petal_color, count=6):
    for i in range(count):
        angle = 2 * math.pi * i / count
        px = cx + int(r * 1.4 * math.cos(angle))
        py = cy + int(r * 1.4 * math.sin(angle))
        draw.ellipse([px - r, py - r, px + r, py + r], fill=petal_color)
    draw.ellipse([cx - r//2, cy - r//2, cx + r//2, cy + r//2], fill=(255, 220, 60))

def draw_diamond(draw, cx, cy, w, h, fill, outline=(255,255,255)):
    pts = [(cx, cy - h//2), (cx + w//2, cy), (cx, cy + h//2), (cx - w//2, cy)]
    draw.polygon(pts, fill=fill, outline=outline)
    # facets
    mid_y = cy - h//8
    draw.line([(cx - w//2, cy), (cx, cy - h//2), (cx + w//2, cy)], fill=(255,255,255,150), width=2)
    draw.line([(cx, cy - h//2), (cx, cy + h//2)], fill=(200,220,255,100), width=1)

def draw_wave(draw, x0, y0, x1, y1, wave_y, color, layers=3):
    for layer in range(layers):
        pts = [(x0, y1)]
        wl = 280 - layer * 40
        amp = 30 + layer * 12
        off = layer * 20
        for x in range(x0, x1 + 1, 4):
            y = wave_y + int(amp * math.sin((x + off) / wl * 2 * math.pi)) - layer * 20
            pts.append((x, y))
        pts.append((x1, y1))
        shade = lerp_color(color, (0, 0, 0), layer * 0.2)
        draw.polygon(pts, fill=shade)

def starburst(draw, cx, cy, r, color, rays=12):
    for i in range(rays):
        angle = 2 * math.pi * i / rays
        ex = cx + int(r * math.cos(angle))
        ey = cy + int(r * math.sin(angle))
        draw.line([(cx, cy), (ex, ey)], fill=color, width=2)
    draw.ellipse([cx - r//5, cy - r//5, cx + r//5, cy + r//5], fill=(255, 255, 200))

def crack_lines(draw, cx, cy, length, color, branches=4, rng=None):
    rng = rng or random
    for _ in range(branches):
        angle = rng.uniform(0, 2 * math.pi)
        x1 = cx + int(length * math.cos(angle))
        y1 = cy + int(length * math.sin(angle))
        draw.line([(cx, cy), (x1, y1)], fill=color, width=2)
        # sub-branch
        mid = ((cx + x1)//2, (cy + y1)//2)
        sub_angle = angle + rng.uniform(-0.8, 0.8)
        sl = int(length * 0.5)
        draw.line([mid, (mid[0] + int(sl*math.cos(sub_angle)), mid[1] + int(sl*math.sin(sub_angle)))],
                  fill=color, width=1)

# ─── Border ────────────────────────────────────────────────────────────────────
def add_panel_border(draw, x0, y0, x1, y1, color=(200, 170, 80), width=4):
    for w in range(width):
        draw.rectangle([x0+w, y0+w, x1-w, y1-w], outline=color)

def add_panel_title(img, x0, y0, title, subtitle=""):
    draw = ImageDraw.Draw(img)
    # title bar
    bar_h = 44
    draw.rectangle([x0, y0, x0 + PW, y0 + bar_h], fill=(10, 10, 30, 200))
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 20)
        font_sub   = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 13)
    except:
        font_title = ImageFont.load_default()
        font_sub   = font_title
    draw.text((x0 + 14, y0 + 6), title, fill=(212, 180, 80), font=font_title)
    if subtitle:
        draw.text((x0 + 14, y0 + 26), subtitle, fill=(180, 160, 120), font=font_sub)

# ═══════════════════════════════════════════════════════════════════════════════
#  PANEL 1 — "The Tilted Hoard"
# ═══════════════════════════════════════════════════════════════════════════════
def draw_panel1(img):
    draw = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 0, 0, PW, PH

    # Background gradient — deep amber twilight
    gradient_rect(draw, x0, y0, x1, y1, (90, 45, 8), (30, 15, 4))

    # Starfield
    rng = random.Random(1)
    scatter_stars(draw, x0, y0, x1, y1, count=90, rng=rng)

    # Planet top-right
    planet_sphere(img, x0 + PW - 90, y0 + 90, 55, (200, 130, 40), (80, 40, 10))

    # Table surface — tilted
    table_pts = [(x0+80, y0+PH-180), (x0+PW-40, y0+PH-260),
                 (x0+PW-40, y0+PH-120), (x0+80, y0+PH-40)]
    draw.polygon(table_pts, fill=(110, 70, 25))
    draw.polygon(table_pts, outline=(160, 110, 40), fill=None)

    # ── Spilling coins (tilted/scattered) ──────────────────────────────────────
    coin_positions = [
        (380, 320), (310, 360), (440, 380), (360, 420), (480, 300),
        (290, 420), (420, 450), (500, 360), (340, 480), (460, 500),
        (520, 420), (270, 370), (560, 340), (390, 520), (540, 470),
        # hovering/floating coins (off-table)
        (600, 200), (630, 260), (580, 140), (650, 320),
        (240, 260), (200, 320), (260, 180),
    ]
    for i, (cx, cy) in enumerate(coin_positions):
        r = rng.randint(16, 30)
        # slight rotation illusion via squish
        sx = rng.uniform(0.8, 1.0)
        draw.ellipse([cx - int(r*sx), cy - r//2, cx + int(r*sx), cy + r//2],
                     fill=COIN_GOLD, outline=(180, 140, 20), width=2)
        draw.ellipse([cx - int(r*sx*0.6), cy - r//3, cx + int(r*sx*0.6), cy + r//3],
                     fill=(240, 200, 80))
        draw.arc([cx - int(r*sx*0.5), cy - r//4, cx, cy], start=200, end=290,
                 fill=(255, 240, 140), width=2)

    # ── Fruits (oranges, grapes) ────────────────────────────────────────────────
    fruit_pos = [(350, 340), (410, 300), (470, 330), (330, 390), (490, 400)]
    for cx, cy in fruit_pos:
        r = rng.randint(18, 28)
        col = rng.choice([(200, 80, 20), (160, 50, 120), (220, 60, 20)])
        draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=col)
        draw.ellipse([cx-r+3, cy-r+3, cx+2, cy+2], fill=lerp_color(col, (255,255,255), 0.3))
        # stem
        draw.line([(cx, cy-r), (cx+3, cy-r-8)], fill=(60, 100, 30), width=2)

    # ── Treasure (gems, a chalice) ──────────────────────────────────────────────
    draw_goblet(draw, x0+460, y0+380, 60, 90, (140, 60, 160))
    for gx, gy, gc in [(300, 460, (60,160,200)), (550, 310, (160,40,40)),
                        (510, 490, (40,180,80)), (280, 340, (200,160,20))]:
        draw_diamond(draw, gx, gy, 28, 36, gc)

    # ── Gravity-pull streak lines ───────────────────────────────────────────────
    for cx, cy in [(600, 200), (630, 260), (580, 140)]:
        draw.line([(cx+4, cy+4), (cx+25, cy+45)], fill=(220, 180, 60, 100), width=1)

    # Vignette
    for edge in range(0, 35, 5):
        t = edge / 35
        c = lerp_color((0, 0, 0), (0, 0, 0), 0)
        alpha = int(180 * (1 - t))
        draw.rectangle([x0+edge, y0+edge, x1-edge, y1-edge],
                       outline=(0, 0, 0, alpha), width=5)

    add_panel_border(draw, x0, y0, x1, y1)
    add_panel_title(img, x0, y0, "I — THE TILTED HOARD",
                    "Abundance in free-fall · coins defy gravity")

# ═══════════════════════════════════════════════════════════════════════════════
#  PANEL 2 — "The Toast"
# ═══════════════════════════════════════════════════════════════════════════════
def draw_panel2(img):
    draw = ImageDraw.Draw(img)
    x0, y0, x1, y1 = PW, 0, W, PH

    # Warm golden sky
    gradient_rect(draw, x0, y0, x1, y1, (180, 120, 30), (240, 190, 80))

    # Soft sunburst rays
    sun_cx, sun_cy = x0 + PW//2, y0 + PH//3
    for i in range(24):
        angle = 2 * math.pi * i / 24
        length = random.Random(20+i).randint(160, 320)
        ex = sun_cx + int(length * math.cos(angle))
        ey = sun_cy + int(length * math.sin(angle))
        draw.line([(sun_cx, sun_cy), (ex, ey)], fill=(255, 240, 150, 60), width=3)

    # Sun glow
    for r in range(120, 0, -10):
        t = 1 - r / 120
        col = lerp_color((255, 240, 140), (255, 200, 60), t)
        draw.ellipse([sun_cx-r, sun_cy-r, sun_cx+r, sun_cy+r], fill=col)

    # Stars (faint)
    rng = random.Random(2)
    scatter_stars(draw, x0, y0, x1, y0+PH//3, count=40, rng=rng)

    # Small planet
    planet_sphere(img, x0+PW-130, y0+80, 38, (160, 200, 255), (40, 60, 180))

    # ── Table/surface ──────────────────────────────────────────────────────────
    table_y = y0 + int(PH * 0.62)
    gradient_rect(draw, x0, table_y, x1, y1, (120, 80, 30), (70, 45, 15))
    draw.line([(x0, table_y), (x1, table_y)], fill=(200, 160, 60), width=3)

    # ── Goblets cluster ────────────────────────────────────────────────────────
    goblet_specs = [
        (x0+160, table_y-10, 48, 100, (180, 60, 80)),    # left
        (x0+240, table_y-15, 52, 120, (140, 80, 160)),   # center-left tall
        (x0+340, table_y-20, 60, 130, (60, 120, 180)),   # center main
        (x0+440, table_y-10, 50, 110, (80, 160, 120)),   # center-right
        (x0+530, table_y-8,  44, 95,  (200, 100, 40)),   # right
        (x0+620, table_y-5,  40, 80,  (160, 140, 60)),   # far right small
        (x0+90,  table_y-5,  38, 75,  (120, 60, 100)),   # far left small
    ]
    for gx, gy, gw, gh, gc in goblet_specs:
        # glow inside
        inner = lerp_color(gc, (255, 240, 180), 0.6)
        draw_goblet(draw, gx, gy, gw, gh, gc)
        # liquid shimmer inside bowl
        draw.ellipse([gx-gw//3, gy-gh//2+15, gx+gw//3, gy-gh//4],
                     fill=lerp_color(gc, (255, 255, 200), 0.5))

    # ── Flowers ────────────────────────────────────────────────────────────────
    flower_pos = [
        (x0+180, table_y-60, 18, (220, 80, 120)),
        (x0+300, table_y-80, 22, (255, 160, 40)),
        (x0+460, table_y-65, 20, (200, 60, 160)),
        (x0+600, table_y-55, 16, (255, 200, 60)),
        (x0+140, table_y-40, 14, (180, 220, 80)),
        (x0+700, table_y-45, 15, (220, 120, 60)),
        (x0+540, table_y-90, 18, (240, 80, 80)),
    ]
    for fx, fy, fr, fc in flower_pos:
        draw_flower(draw, fx, fy, fr, fc)

    # ── Berries scattered ──────────────────────────────────────────────────────
    for _ in range(40):
        bx = rng.randint(x0+80, x1-60)
        by = rng.randint(table_y-120, table_y+20)
        br = rng.randint(5, 10)
        bc = rng.choice([(160, 30, 60), (80, 20, 120), (200, 60, 20), (40, 100, 30)])
        draw.ellipse([bx-br, by-br, bx+br, by+br], fill=bc)
        draw.ellipse([bx-br//2, by-br//2, bx+1, by+1], fill=lerp_color(bc,(255,255,255),0.4))

    # ── Clinking highlight ─────────────────────────────────────────────────────
    draw.line([(x0+340-5, y0+PH//2-40), (x0+240+10, y0+PH//2-50)],
              fill=(255, 255, 200), width=3)
    starburst(draw, x0+290, y0+PH//2-45, 20, (255, 255, 180), rays=8)

    add_panel_border(draw, x0, y0, x1, y1)
    add_panel_title(img, x0, y0, "II — THE TOAST",
                    "Quiet celebration · satisfaction held like sunlight")

# ═══════════════════════════════════════════════════════════════════════════════
#  PANEL 3 — "The Uneven Bloom"
# ═══════════════════════════════════════════════════════════════════════════════
def draw_panel3(img):
    draw = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 0, PH, PW, H

    seam_x = x0 + PW // 2

    # Left half — warm desert
    gradient_rect(draw, x0, y0, seam_x, y1, (200, 130, 50), (140, 80, 20))

    # Right half — cold ocean
    gradient_rect(draw, seam_x, y0, x1, y1, (20, 70, 140), (10, 40, 100))

    # Stars right side
    rng = random.Random(3)
    scatter_stars(draw, seam_x, y0, x1, y1, count=80, rng=rng)

    # Planet left side (small warm one)
    planet_sphere(img, x0+90, y0+80, 42, (210, 140, 50), (100, 55, 10))
    # Planet right side (blue)
    planet_sphere(img, x0+PW-70, y0+100, 35, (80, 160, 220), (20, 60, 130))

    # Desert dunes (left)
    dune_pts = [(x0, y1), (x0, y0+PH//2+40),
                (x0+60, y0+PH//2+10), (x0+130, y0+PH//2+35),
                (x0+200, y0+PH//2-10), (x0+280, y0+PH//2+20),
                (x0+350, y0+PH//2-5), (seam_x, y0+PH//2+30), (seam_x, y1)]
    draw.polygon(dune_pts, fill=(160, 100, 30))
    dune2 = [(x0, y1), (x0, y0+PH//2+80), (x0+100, y0+PH//2+50),
             (x0+200, y0+PH//2+70), (x0+320, y0+PH//2+45), (seam_x, y0+PH//2+65), (seam_x, y1)]
    draw.polygon(dune2, fill=(180, 120, 40))

    # Ocean waves (right)
    draw_wave(draw, seam_x, y0, x1, y1, y0+PH//2+50, (20, 100, 160), layers=3)
    draw_wave(draw, seam_x, y0, x1, y1, y0+PH//2+90, (15, 80, 130), layers=2)

    # Seam — glowing dividing line
    for off in range(-3, 4):
        alpha = 180 - abs(off) * 40
        col = lerp_color((240, 200, 100), (100, 200, 240), 0.5 + off * 0.1)
        draw.line([(seam_x+off, y0), (seam_x+off, y1)], fill=col, width=1)

    # ── Cracked vessel at seam base ────────────────────────────────────────────
    vx, vy = seam_x, y0 + int(PH * 0.78)
    vw, vh = 70, 90
    draw.ellipse([vx-vw//2, vy-vh//2, vx+vw//2, vy+vh//2], fill=(120, 90, 60))
    draw.ellipse([vx-vw//3, vy-vh//3, vx+vw//3, vy+vh//3], fill=(100, 70, 45))
    crack_lines(draw, vx, vy, 45, CRACK_DARK, branches=5, rng=rng)
    crack_lines(draw, vx+10, vy-15, 30, CRACK_DARK, branches=3, rng=rng)

    # ── Cactus growing from vessel ─────────────────────────────────────────────
    cx, cy_base = seam_x, vy - vh // 2
    # main trunk
    trunk_h = 180
    trunk_w = 22
    draw.rectangle([cx - trunk_w//2, cy_base - trunk_h, cx + trunk_w//2, cy_base],
                   fill=CACTUS_GREEN)
    # left arm
    arm_y = cy_base - trunk_h + 70
    draw.rectangle([cx - trunk_w//2 - 55, arm_y, cx - trunk_w//2, arm_y + trunk_w - 5],
                   fill=CACTUS_GREEN)
    draw.rectangle([cx - trunk_w//2 - 55, arm_y - 40, cx - trunk_w//2 - 55 + trunk_w - 5, arm_y + trunk_w//2],
                   fill=CACTUS_GREEN)
    # right arm
    draw.rectangle([cx + trunk_w//2, arm_y + 15, cx + trunk_w//2 + 60, arm_y + trunk_w + 10],
                   fill=CACTUS_GREEN)
    draw.rectangle([cx + trunk_w//2 + 40, arm_y - 25, cx + trunk_w//2 + 60, arm_y + trunk_w + 5],
                   fill=CACTUS_GREEN)
    # spine dots
    for sy in range(cy_base - trunk_h + 10, cy_base - 10, 18):
        draw.ellipse([cx-1, sy, cx+1, sy+1], fill=(200, 200, 180))
        draw.ellipse([cx-trunk_w//2, sy+4, cx-trunk_w//2+2, sy+6], fill=(200,200,180))
        draw.ellipse([cx+trunk_w//2-2, sy+8, cx+trunk_w//2, sy+10], fill=(200,200,180))

    # ── Orange blooms on cactus ────────────────────────────────────────────────
    bloom_pts = [
        (cx, cy_base - trunk_h),               # top
        (cx - trunk_w//2 - 55, arm_y - 40),    # left arm top
        (cx + trunk_w//2 + 50, arm_y - 25),    # right arm top
    ]
    for bx, by in bloom_pts:
        draw_flower(draw, bx, by, 22, (220, 90, 20), count=8)
        draw.ellipse([bx-8, by-8, bx+8, by+8], fill=(255, 180, 20))

    add_panel_border(draw, x0, y0, x1, y1)
    add_panel_title(img, x0, y0, "III — THE UNEVEN BLOOM",
                    "Caught between desert and tide · growth from the crack")

# ═══════════════════════════════════════════════════════════════════════════════
#  PANEL 4 — "The Tipped Scale"
# ═══════════════════════════════════════════════════════════════════════════════
def draw_panel4(img):
    draw = ImageDraw.Draw(img)
    x0, y0, x1, y1 = PW, PH, W, H

    # Deep midnight sky
    gradient_rect(draw, x0, y0, x1, y1, (8, 15, 50), (20, 30, 80))

    rng = random.Random(4)
    scatter_stars(draw, x0, y0, x1, y1, count=160, rng=rng)

    # Large blue planet center-right
    planet_sphere(img, x0+PW-130, y0+PH//2+20, 80, (60, 120, 210), (15, 40, 120))

    # Clouds (ghostly)
    for _ in range(6):
        clx = rng.randint(x0+60, x1-60)
        cly = rng.randint(y0+40, y0+PH//2-20)
        clw, clh = rng.randint(80, 160), rng.randint(30, 55)
        col = (200, 210, 230)
        draw.ellipse([clx-clw//2, cly-clh//2, clx+clw//2, cly+clh//2], fill=col)
        draw.ellipse([clx-clw//4, cly-clh*3//4, clx+clw//4, cly+clh//4], fill=col)

    # ── Sword (vertical, blade pointing up) ───────────────────────────────────
    sword_x = x0 + PW // 2
    sword_tip = y0 + 30
    sword_guard = y0 + PH // 2 + 30
    blade_w = 14
    # blade
    draw.polygon([
        (sword_x - blade_w//2, sword_guard),
        (sword_x + blade_w//2, sword_guard),
        (sword_x + 2, sword_tip),
        (sword_x - 2, sword_tip),
    ], fill=(200, 210, 230))
    # fuller (groove)
    draw.line([(sword_x, sword_tip+10), (sword_x, sword_guard-10)],
              fill=(150, 160, 180), width=3)
    # edge shimmer
    draw.line([(sword_x - blade_w//2, sword_guard - 5), (sword_x - 2, sword_tip + 5)],
              fill=(240, 250, 255), width=2)
    # guard (crossguard)
    guard_w = 80
    draw.rectangle([sword_x - guard_w//2, sword_guard - 10,
                    sword_x + guard_w//2, sword_guard + 10], fill=(160, 140, 80))
    draw.ellipse([sword_x - guard_w//2 - 10, sword_guard - 14,
                  sword_x - guard_w//2 + 10, sword_guard + 14], fill=(180, 160, 90))
    draw.ellipse([sword_x + guard_w//2 - 10, sword_guard - 14,
                  sword_x + guard_w//2 + 10, sword_guard + 14], fill=(180, 160, 90))
    # grip
    grip_h = 80
    draw.rectangle([sword_x - 7, sword_guard + 10, sword_x + 7, sword_guard + grip_h],
                   fill=(100, 60, 20))
    # pommel
    draw.ellipse([sword_x - 14, sword_guard + grip_h - 5,
                  sword_x + 14, sword_guard + grip_h + 20], fill=(160, 130, 50))

    # ── Diamond balanced on sword tip — leaning ────────────────────────────────
    diam_cx = sword_x + 18   # shifted right = leaning
    diam_cy = sword_tip - 18
    diam_w, diam_h = 90, 110
    # glow
    for off in range(20, 0, -4):
        t = 1 - off / 20
        gc = lerp_color((30, 60, 160), (120, 200, 255), t)
        draw.ellipse([diam_cx - diam_w//2 - off, diam_cy - diam_h//2 - off,
                      diam_cx + diam_w//2 + off, diam_cy + diam_h//2 + off], fill=gc)
    draw_diamond(draw, diam_cx, diam_cy, diam_w, diam_h,
                 fill=(140, 200, 255), outline=(220, 240, 255))
    # facets
    draw.polygon([(diam_cx, diam_cy - diam_h//2),
                  (diam_cx + diam_w//2, diam_cy),
                  (diam_cx, diam_cy - diam_h//8)], fill=(180, 220, 255))
    draw.polygon([(diam_cx, diam_cy - diam_h//2),
                  (diam_cx - diam_w//2, diam_cy),
                  (diam_cx - diam_w//8, diam_cy - diam_h//8)], fill=(100, 160, 220))

    # ── Stone face splitting down the middle ───────────────────────────────────
    face_cx = x0 + PW // 2
    face_cy = y0 + PH - 120
    face_r  = 85
    # left half — worn stone
    for y in range(face_cy - face_r, face_cy + face_r):
        dy = y - face_cy
        if abs(dy) > face_r:
            continue
        dx = int(math.sqrt(face_r**2 - dy**2))
        shade = lerp_color((100, 90, 80), (150, 140, 130), (dy + face_r) / (2 * face_r))
        draw.line([(face_cx - dx, y), (face_cx, y)], fill=shade)
    # right half — crumbled/ghostly
    for y in range(face_cy - face_r, face_cy + face_r):
        dy = y - face_cy
        if abs(dy) > face_r:
            continue
        dx = int(math.sqrt(face_r**2 - dy**2))
        shade = lerp_color((70, 80, 100), (100, 110, 140), (dy + face_r) / (2 * face_r))
        draw.line([(face_cx, y), (face_cx + dx, y)], fill=shade)

    # eyes
    draw.ellipse([face_cx - 40, face_cy - 18, face_cx - 18, face_cy + 2], fill=(30, 25, 20))
    draw.ellipse([face_cx + 18, face_cy - 18, face_cx + 40, face_cy + 2], fill=(40, 50, 70))
    # nose ridge
    draw.line([(face_cx - 8, face_cy - 10), (face_cx - 12, face_cy + 18)],
              fill=(80, 70, 60), width=4)
    draw.line([(face_cx + 8, face_cy - 10), (face_cx + 12, face_cy + 18)],
              fill=(70, 80, 100), width=4)
    # mouth — half open
    draw.arc([face_cx - 28, face_cy + 20, face_cx + 28, face_cy + 45],
             start=180, end=360, fill=(40, 30, 25), width=4)
    # center crack
    crack_lines(draw, face_cx, face_cy - face_r, 35, CRACK_DARK, branches=4, rng=rng)
    crack_lines(draw, face_cx, face_cy, 55, CRACK_DARK, branches=5, rng=rng)
    draw.line([(face_cx, face_cy - face_r), (face_cx, face_cy + face_r)],
              fill=(20, 15, 10), width=3)

    # ── Dancer in mid-fall through clouds ─────────────────────────────────────
    dancer_x = x0 + 140
    dancer_y = y0 + PH // 2 - 20
    # body (tilted)
    draw.ellipse([dancer_x - 12, dancer_y - 25, dancer_x + 12, dancer_y + 25],
                 fill=(220, 180, 140))
    # head
    draw.ellipse([dancer_x - 14, dancer_y - 50, dancer_x + 14, dancer_y - 25],
                 fill=(220, 180, 140))
    # flowing dress/skirt
    draw.polygon([(dancer_x - 12, dancer_y + 20),
                  (dancer_x + 12, dancer_y + 20),
                  (dancer_x + 45, dancer_y + 90),
                  (dancer_x + 20, dancer_y + 95),
                  (dancer_x - 30, dancer_y + 80)], fill=(160, 80, 160))
    # arm up
    draw.line([(dancer_x + 12, dancer_y - 5), (dancer_x + 55, dancer_y - 50)],
              fill=(220, 180, 140), width=6)
    # arm down/trailing
    draw.line([(dancer_x - 12, dancer_y + 5), (dancer_x - 50, dancer_y + 35)],
              fill=(220, 180, 140), width=5)
    # motion trails
    for trail in range(4):
        ty = dancer_y + 60 + trail * 18
        draw.arc([dancer_x - 40 - trail*5, ty - 15, dancer_x + 20 + trail*5, ty + 15],
                 start=0, end=180, fill=(180, 140, 200, 80), width=2)

    add_panel_border(draw, x0, y0, x1, y1)
    add_panel_title(img, x0, y0, "IV — THE TIPPED SCALE",
                    "Diamond at the edge · stone face mid-fracture · the fall begins")

# ═══════════════════════════════════════════════════════════════════════════════
#  ASSEMBLE
# ═══════════════════════════════════════════════════════════════════════════════
def main():
    img = Image.new("RGB", (W, H), (10, 8, 20))

    draw_panel1(img)
    draw_panel2(img)
    draw_panel3(img)
    draw_panel4(img)

    # ── Unified starfield/planet texture bleeds across all panels ──────────────
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ov_draw = ImageDraw.Draw(overlay)
    rng_global = random.Random(99)
    for _ in range(60):
        sx, sy = rng_global.randint(0, W), rng_global.randint(0, H)
        sr = rng_global.choice([1, 2])
        ov_draw.ellipse([sx-sr, sy-sr, sx+sr, sy+sr], fill=(255, 250, 230, 90))

    img_rgba = img.convert("RGBA")
    img_rgba = Image.alpha_composite(img_rgba, overlay)
    img = img_rgba.convert("RGB")

    # ── Dividing lines between panels ──────────────────────────────────────────
    draw = ImageDraw.Draw(img)
    # vertical center
    for off in range(-2, 3):
        t = 1 - abs(off) / 2.5
        col = lerp_color((30, 25, 15), (200, 170, 80), t)
        draw.line([(W//2 + off, 0), (W//2 + off, H)], fill=col, width=1)
    # horizontal center
    for off in range(-2, 3):
        t = 1 - abs(off) / 2.5
        col = lerp_color((30, 25, 15), (200, 170, 80), t)
        draw.line([(0, H//2 + off), (W, H//2 + off)], fill=col, width=1)

    # ── Title bar at very top ──────────────────────────────────────────────────
    title_h = 60
    draw.rectangle([0, 0, W, title_h], fill=(6, 5, 18))
    try:
        font_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 26)
        font_sm  = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 15)
    except:
        font_big = ImageFont.load_default()
        font_sm  = font_big

    title_text = "VOYAGER TAROT STORYBOARD"
    sub_text   = "Abundance · Satisfaction · Imbalance · Recalibration"
    draw.text((W//2 - 220, 8), title_text, fill=(200, 170, 70), font=font_big)
    draw.text((W//2 - 195, 38), sub_text,  fill=(160, 140, 90), font=font_sm)

    # Panel labels now start below title bar — adjust borders
    # outer border
    for w in range(4):
        draw.rectangle([w, w, W-w, H-w], outline=(180, 150, 60))

    # ── Save ───────────────────────────────────────────────────────────────────
    out_path = "/home/user/DTC-NOW/voyager_storyboard.png"
    img.save(out_path, "PNG", dpi=(150, 150))
    print(f"Saved → {out_path}  ({W}x{H}px)")

if __name__ == "__main__":
    main()
