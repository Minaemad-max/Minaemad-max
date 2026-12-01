from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
from pathlib import Path

W, H = 1200, 420
FRAMES = 30
OUT = Path("profile-banner.gif")

def font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()

F_SMALL = font(16, True)
F_NAME = font(62, True)
F_ROLE = font(21)
F_TAG = font(17)
F_PILL = font(13, True)
F_CODE = font(15)
F_TINY = font(11)

def lerp(a, b, t):
    return int(a + (b - a) * t)

def make_background(frame):
    left = (9, 15, 29)
    right = (23, 17, 45)
    base = Image.new("RGB", (W, H))
    px = base.load()
    for x in range(W):
        t = x / (W - 1)
        col = tuple(lerp(left[i], right[i], t) for i in range(3))
        for y in range(H):
            shade = 1.0 - 0.10 * (y / H)
            px[x, y] = tuple(int(c * shade) for c in col)

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gx = int(850 + 90 * math.sin(frame * 2 * math.pi / FRAMES))
    gy = int(170 + 36 * math.cos(frame * 2 * math.pi / FRAMES))
    gd.ellipse((gx - 270, gy - 190, gx + 270, gy + 190), fill=(88, 101, 242, 58))
    gd.ellipse((gx - 150, gy - 120, gx + 150, gy + 120), fill=(83, 216, 251, 25))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    base = Image.alpha_composite(base.convert("RGBA"), glow)

    d = ImageDraw.Draw(base)
    for x in range(0, W, 32):
        d.line((x, 0, x, H), fill=(155, 183, 255, 13), width=1)
    for y in range(0, H, 32):
        d.line((0, y, W, y), fill=(155, 183, 255, 13), width=1)
    d.rounded_rectangle((0, 0, W - 1, H - 1), radius=28, outline=(90, 113, 160, 90), width=2)
    d.line((0, 340, 220, 282, 390, 370, 560, 326, 760, 300, 1200, 320),
           fill=(111, 139, 255, 45), width=2)
    return base

def draw_frame(frame):
    im = make_background(frame)
    d = ImageDraw.Draw(im)

    # Left identity panel
    d.rounded_rectangle((76, 80, 84, 308), radius=4, fill=(105, 161, 255, 255))
    d.text((110, 94), "FULL-STACK DEVELOPER", font=F_SMALL, fill=(145, 168, 255, 255), stroke_width=0)

    # Typing reveal for the name, followed by a long readable hold.
    name = "Mina Emad"
    typed = min(len(name), max(1, int(frame * len(name) / 10) + 1))
    d.text((106, 140), name[:typed], font=F_NAME, fill=(245, 247, 255, 255))
    if frame % 6 < 3:
        cursor_x = 108 + d.textlength(name[:typed], font=F_NAME) + 5
        d.rounded_rectangle((int(cursor_x), 151, int(cursor_x + 4), 207), radius=2, fill=(139, 233, 253, 255))

    d.text((110, 225), "React  ·  Node.js  ·  TypeScript  ·  Cloud",
           font=F_ROLE, fill=(199, 210, 232, 255))
    d.text((110, 270), "Engineering secure, scalable products from UI to infrastructure.",
           font=F_TAG, fill=(145, 160, 188, 255))

    # Skill pills
    pills = [
        (110, 315, 236, "REACT", (22, 41, 68, 255), (61, 107, 154, 255)),
        (248, 315, 390, "NODE.JS", (32, 35, 74, 255), (102, 107, 210, 255)),
        (402, 315, 514, "DOCKER", (40, 32, 68, 255), (138, 105, 201, 255)),
    ]
    for x, y, right, label, fill, outline in pills:
        d.rounded_rectangle((x, y, right, y + 35), radius=17, fill=fill, outline=outline, width=2)
        box = d.textbbox((0, 0), label, font=F_PILL)
        tw = box[2] - box[0]
        d.text((x + (right - x - tw) / 2, y + 10), label, font=F_PILL, fill=(220, 231, 255, 255))

    # Orbit decoration
    cx, cy = 1090, 48
    d.ellipse((cx - 170, cy - 170, cx + 170, cy + 170), outline=(138, 155, 255, 45), width=2)
    d.ellipse((cx - 126, cy - 126, cx + 126, cy + 126), outline=(138, 155, 255, 35), width=2)
    angle = frame * 2 * math.pi / FRAMES
    ox = cx + 126 * math.cos(angle)
    oy = cy + 126 * math.sin(angle)
    d.ellipse((ox - 7, oy - 7, ox + 7, oy + 7), fill=(110, 216, 255, 255))
    d.ellipse((ox - 14, oy - 14, ox + 14, oy + 14), outline=(110, 216, 255, 90), width=2)

    # Code editor card
    x0, y0, x1, y1 = 710, 78, 1124, 342
    d.rounded_rectangle((x0, y0, x1, y1), radius=18, fill=(10, 16, 32, 255),
                        outline=(64, 81, 120, 255), width=2)
    d.rounded_rectangle((x0, y0, x1, y0 + 43), radius=18, fill=(24, 36, 59, 255))
    d.rectangle((x0, y0 + 22, x1, y0 + 43), fill=(24, 36, 59, 255))
    for idx, color in enumerate(((255, 107, 117, 255), (247, 198, 106, 255), (93, 214, 160, 255))):
        xx = x0 + 24 + idx * 19
        d.ellipse((xx - 5, y0 + 16, xx + 5, y0 + 26), fill=color)
    title = "platform.ts"
    tb = d.textbbox((0, 0), title, font=F_TINY)
    d.text(((x0 + x1 - (tb[2] - tb[0])) / 2, y0 + 14), title, font=F_TINY, fill=(135, 152, 184, 255))

    code = [
        (82, [("01", (142, 157, 187, 255)), ("async ", (199, 146, 234, 255)), ("function ", (199, 146, 234, 255)), ("buildPlatform", (130, 170, 255, 255)), ("() {", (214, 222, 235, 255))]),
        (116, [("02", (142, 157, 187, 255)), ("  const api = ", (214, 222, 235, 255)), ("NestJS", (248, 199, 126, 255)), ("();", (214, 222, 235, 255))]),
        (150, [("03", (142, 157, 187, 255)), ("  return ", (199, 146, 234, 255)), ("<App ", (139, 233, 253, 255)), ("stack=", (248, 199, 126, 255)), ("Full-Stack", (126, 231, 135, 255)), (" />", (139, 233, 253, 255))]),
        (184, [("04", (142, 157, 187, 255)), ("  deployWithDocker();", (139, 233, 253, 255))]),
        (218, [("05", (142, 157, 187, 255)), ("}", (214, 222, 235, 255))]),
    ]
    for yy, segments in code:
        xx = x0 + 26
        for text, color in segments:
            d.text((xx, yy), text, font=F_CODE, fill=color)
            xx += d.textlength(text, font=F_CODE)

    # Scanning light and blinking terminal cursor
    scan_y = int(y0 + 52 + (y1 - y0 - 78) * ((frame % 20) / 20))
    d.line((x0 + 16, scan_y, x1 - 16, scan_y), fill=(83, 216, 251, 75), width=2)
    if frame % 6 < 3:
        d.rounded_rectangle((x0 + 88, y0 + 235, x0 + 92, y0 + 253), radius=2,
                            fill=(139, 233, 253, 255))

    # Animated progress line
    progress = 90 + int(240 * (0.5 + 0.5 * math.sin(frame * 2 * math.pi / FRAMES)))
    d.rounded_rectangle((x0 + 28, y0 + 238, x0 + 358, y0 + 244), radius=3,
                        fill=(28, 39, 63, 255))
    d.rounded_rectangle((x0 + 28, y0 + 238, x0 + 28 + progress, y0 + 244), radius=3,
                        fill=(111, 139, 255, 255))
    d.text((x1 - 92, y0 + 226), "FULL-STACK DELIVERY", font=F_TINY, fill=(100, 118, 148, 255))

    # Small footer
    d.text((900, 384), "MINAEMAD-MAX  ·  GITHUB", font=F_TINY, fill=(113, 130, 163, 255))
    return im.convert("RGB")

raw_frames = [draw_frame(i) for i in range(FRAMES)][::4]
small_frames = [frame.resize((900, 315), Image.Resampling.LANCZOS) for frame in raw_frames]
palette = small_frames[0].convert("P", palette=Image.Palette.ADAPTIVE, colors=32)
frames = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in small_frames]
frames[0].save(
    OUT,
    save_all=True,
    append_images=frames[1:],
    duration=180,
    loop=0,
    optimize=True,
    disposal=1,
)
print(f"Created {OUT} ({OUT.stat().st_size} bytes)")
