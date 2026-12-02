from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
import math

OUT = Path("profile")
OUT.mkdir(exist_ok=True)
BG = (7, 17, 31)
CYAN = (0, 212, 255)
WHITE = (235, 245, 255)
MUTED = (135, 160, 180)

def font(size, bold=False):
    path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(path, size)

def glow_text(base, xy, text, fnt, color=CYAN):
    glow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.text(xy, text, font=fnt, fill=(*color, 170))
    glow = glow.filter(ImageFilter.GaussianBlur(10))
    base.alpha_composite(glow)
    ImageDraw.Draw(base).text(xy, text, font=fnt, fill=(*color, 255))

# Animated hero: orbiting particles, scanning light and neon wordmark.
frames = []
for frame in range(36):
    im = Image.new("RGBA", (900, 190), (*BG, 255))
    d = ImageDraw.Draw(im)
    # Subtle grid
    for x in range(0, 900, 45):
        d.line((x, 0, x, 190), fill=(14, 35, 54, 100), width=1)
    for y in range(0, 190, 30):
        d.line((0, y, 900, y), fill=(14, 35, 54, 100), width=1)
    # Animated orbit ring
    cx, cy = 790, 94
    d.ellipse((cx-52, cy-52, cx+52, cy+52), outline=(0, 100, 135, 190), width=2)
    angle = frame * (2 * math.pi / 36)
    px = cx + 52 * math.cos(angle)
    py = cy + 52 * math.sin(angle)
    d.ellipse((px-7, py-7, px+7, py+7), fill=(*CYAN, 255))
    d.ellipse((px-14, py-14, px+14, py+14), outline=(0, 212, 255, 90), width=2)
    # Small drifting particles
    for i in range(18):
        x = (i * 61 + frame * (2 + i % 3)) % 900
        y = 18 + (i * 37) % 150
        r = 1 + (i % 3 == 0)
        d.ellipse((x-r, y-r, x+r, y+r), fill=(0, 150 + (i % 4) * 25, 210, 180))
    # Moving scan bar
    sx = (frame * 28) % 1000 - 80
    d.line((sx, 18, sx + 75, 18), fill=(0, 212, 255, 170), width=3)
    glow_text(im, (42, 42), "PRINCE RANA", font(43, True), CYAN)
    ImageDraw.Draw(im).text((45, 105), "AI / ML  •  PYTHON  •  BUILDING WHAT'S NEXT", font=font(17, True), fill=(*WHITE, 255))
    ImageDraw.Draw(im).text((45, 145), "LEARN  /  BUILD  /  ITERATE", font=font(11, True), fill=(*MUTED, 255))
    frames.append(im.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
frames[0].save(OUT / "animated-banner.gif", save_all=True, append_images=frames[1:], duration=85, loop=0, optimize=True, disposal=2)

# Animated terminal: progressive typing and blinking cursor.
lines = [
    "$ whoami",
    "prince-rana  |  AI/ML developer",
    "$ current_focus",
    "computer vision + intelligent apps",
    "$ status",
    "learning • building • shipping  ✓",
]
frames = []
for frame in range(42):
    im = Image.new("RGBA", (900, 205), (*BG, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, 898, 203), radius=13, fill=(10, 22, 38, 255), outline=(0, 120, 155, 255), width=2)
    d.rounded_rectangle((3, 3, 897, 35), radius=12, fill=(15, 34, 53, 255))
    for i, col in enumerate(((105, 125, 145), (125, 148, 166), (0, 170, 205))):
        x = 22 + i * 19
        d.ellipse((x-5, 14, x+5, 24), fill=col)
    d.text((90, 10), "prince@developer-workshop  —  terminal", font=font(12), fill=(*MUTED, 255))
    char_budget = frame * 4
    y = 52
    for line in lines:
        visible = min(len(line), char_budget)
        if visible > 0:
            color = CYAN if line.startswith("$") else WHITE
            d.text((28, y), line[:visible], font=font(16, line.startswith("$")), fill=(*color, 255))
        char_budget -= len(line) + 5
        y += 25
    # Blinking cursor follows last visible text
    if frame % 2 == 0:
        d.rectangle((28 + (frame * 7) % 820, 184, 38 + (frame * 7) % 820, 187), fill=(*CYAN, 255))
    frames.append(im.convert("RGB"))
# Use one shared palette across every frame to prevent colour flicker and palette corruption.
palette_source = Image.new("RGB", (900, 205 * len(frames)))
for index, frame_image in enumerate(frames):
    palette_source.paste(frame_image, (0, index * 205))
shared_palette = palette_source.quantize(colors=128, method=Image.Quantize.MEDIANCUT)
terminal_frames = [frame_image.quantize(palette=shared_palette, dither=Image.Dither.NONE) for frame_image in frames]
terminal_frames[0].save(OUT / "terminal-animation.gif", save_all=True, append_images=terminal_frames[1:], duration=110, loop=0, optimize=True, disposal=2)
print("Generated animated-banner.gif and terminal-animation.gif")
