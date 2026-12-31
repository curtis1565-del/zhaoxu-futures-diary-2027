"""畫「旭日＋K 棒＋2027」圖示：先畫 2048 再縮小。用法：python make_icons.py <輸出資料夾>"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2048
C = S // 2


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical(stops):
    """由上到下的漸層底"""
    strip = Image.new("RGB", (1, S))
    for y in range(S):
        t = y / (S - 1)
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t <= t1:
                strip.putpixel((0, y), lerp(c0, c1, (t - t0) / (t1 - t0)))
                break
    return strip.resize((S, S))


def font(size):
    for name in ("seguibl.ttf", "ariblk.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def scene(scale=1.0):
    """scale < 1：內容縮在中間（maskable 用，四周留安全邊）"""
    img = vertical([(0.0, (255, 226, 160)), (0.42, (250, 176, 72)), (0.72, (232, 103, 58)), (1.0, (150, 52, 70))])
    horizon = C + 330 * scale
    # 放射線
    rays = Image.new("L", (S, S), 0)
    rd = ImageDraw.Draw(rays)
    for i in range(24):
        a = math.tau * i / 24
        b = a + math.tau / 48
        rd.polygon([(C, horizon), (C + 2 * S * math.cos(a), horizon + 2 * S * math.sin(a)), (C + 2 * S * math.cos(b), horizon + 2 * S * math.sin(b))], fill=92)
    img.paste((255, 246, 222), (0, 0), rays)
    # 太陽
    glow = Image.new("L", (S, S), 0)
    r = 640 * scale
    ImageDraw.Draw(glow).ellipse((C - r * 1.16, horizon - r * 1.16, C + r * 1.16, horizon + r * 1.16), fill=190)
    img.paste((255, 240, 200), (0, 0), glow.filter(ImageFilter.GaussianBlur(60)))
    d = ImageDraw.Draw(img)
    d.ellipse((C - r, horizon - r, C + r, horizon + r), fill=(255, 253, 247))
    r2 = r - 46 * scale
    d.ellipse((C - r2, horizon - r2, C + r2, horizon + r2), fill=(255, 205, 92))
    # 三根往上的 K 棒
    for x, top, bot, hi, lo, col in ((-300, -120, 80, -210, 140, (0, 122, 77)), (0, -290, 60, -400, 150, (200, 30, 58)), (300, -470, -110, -560, -30, (200, 30, 58))):
        cx = C + x * scale
        y = horizon - 60 * scale
        d.rounded_rectangle((cx - 17 * scale, y + hi * scale, cx + 17 * scale, y + lo * scale), radius=17 * scale, fill=col)
        d.rounded_rectangle((cx - 92 * scale, y + top * scale, cx + 92 * scale, y + bot * scale), radius=34 * scale, fill=col)
    # 地平線以下：深莓紅，寫年份
    ground = Image.new("RGB", (S, S), (126, 42, 85))
    gm = Image.new("L", (S, S), 0)
    ImageDraw.Draw(gm).rectangle((0, horizon + 150 * scale, S, S), fill=255)
    img.paste(ground, (0, 0), gm)
    d = ImageDraw.Draw(img)
    d.rectangle((0, horizon + 150 * scale, S, horizon + 186 * scale), fill=(255, 210, 122))
    ft = font(round(400 * scale))
    box = d.textbbox((0, 0), "2027", font=ft)
    mid = horizon + 186 * scale + (880 - 330 - 186) * scale * 0.62
    d.text((C - (box[2] - box[0]) / 2 - box[0], mid - (box[3] - box[1]) / 2 - box[1]), "2027", font=ft, fill=(255, 246, 227))
    return img


def rounded(img, radius):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.size[0] - 1, img.size[1] - 1), radius=radius, fill=255)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    full = scene()
    for name, size in (("icon-512.png", 512), ("icon-192.png", 192), ("favicon-64.png", 64)):
        rounded(full, 440).resize((size, size), Image.LANCZOS).save(out / name)
    full.resize((180, 180), Image.LANCZOS).save(out / "apple-touch-icon.png")      # iOS 自己會切圓角
    scene(0.74).resize((512, 512), Image.LANCZOS).save(out / "icon-maskable-512.png")
    print("ok", sorted(p.name for p in out.glob("*.png")))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "icons")
