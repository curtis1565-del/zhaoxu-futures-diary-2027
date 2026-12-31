"""畫「黑金鑽石徽章＋2027」圖示：先畫 2048 再縮小。用法：python make_icons.py <輸出資料夾>"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

S = 2048
C = S // 2
GOLD = [(0.0, (150, 104, 22)), (0.28, (255, 241, 194)), (0.55, (229, 193, 88)), (0.8, (176, 127, 30)), (1.0, (245, 215, 130))]


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ramp(t):
    for (t0, c0), (t1, c1) in zip(GOLD, GOLD[1:]):
        if t <= t1:
            return lerp(c0, c1, (t - t0) / (t1 - t0))
    return GOLD[-1][1]


def gold_plate():
    """斜向拉絲金：左下到右上的漸層"""
    n = 512
    img = Image.new("RGB", (n, n))
    px = img.load()
    for y in range(n):
        for x in range(n):
            px[x, y] = ramp((x + (n - y) * 0.6) / (n * 1.6))
    return img.resize((S, S), Image.BICUBIC)


def octagon(r, cut=0.42):
    k = r * (1 - cut * 0.98)
    pts = [(-k, -r), (k, -r), (r, -k), (r, k), (k, r), (-k, r), (-r, k), (-r, -k)]
    return [(C + x, C + y) for x, y in pts]


def diamond(r, dy=0):
    return [(C, C - r + dy), (C + r, C + dy), (C, C + r + dy), (C - r, C + dy)]


def font(size):
    for name in ("timesbd.ttf", "georgiab.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def scene(scale=1.0):
    """scale < 1：內容縮在中間（maskable 用，四周留安全邊）"""
    gold = gold_plate()
    img = Image.new("RGB", (S, S), (9, 10, 15))
    # 底光：正中央一圈暖金
    glow = Image.new("RGB", (S, S), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse((C - 700, C - 700, C + 700, C + 700), fill=(66, 50, 16))
    img = ImageChops.add(img, glow.filter(ImageFilter.GaussianBlur(260)))

    # 裝飾藝術放射線
    rays = Image.new("L", (S, S), 0)
    rd = ImageDraw.Draw(rays)
    for i in range(48):
        a = math.tau * i / 48
        b = a + math.tau / 96
        rd.polygon([(C, C), (C + S * math.cos(a), C + S * math.sin(a)), (C + S * math.cos(b), C + S * math.sin(b))], fill=22)
    img.paste(gold, (0, 0), rays)

    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    R = 860 * scale
    # 八角框：外粗內細
    d.polygon(octagon(R), fill=255)
    d.polygon(octagon(R - 52 * scale), fill=0)
    d.polygon(octagon(R - 84 * scale), fill=150)
    d.polygon(octagon(R - 96 * scale), fill=0)
    # 菱形線框
    dy = -120 * scale
    r = 560 * scale
    d.polygon(diamond(r, dy), fill=230)
    d.polygon(diamond(r - 26 * scale, dy), fill=0)
    img.paste(gold, (0, 0), m)

    # 鑽石：四個切面明暗不同
    r = 390 * scale
    top, right, bottom, left = diamond(r, dy)
    mid = (C, C + dy)
    img = img.convert("RGB")
    f = ImageDraw.Draw(img)
    f.polygon([top, right, mid], fill=(229, 193, 88))
    f.polygon([top, left, mid], fill=(255, 241, 194))
    f.polygon([bottom, right, mid], fill=(150, 104, 22))
    f.polygon([bottom, left, mid], fill=(201, 154, 46))
    inner = diamond(r * 0.46, dy)
    f.polygon(inner, fill=(255, 247, 220))
    f.line([*diamond(r, dy), top], fill=(255, 250, 232), width=max(4, round(10 * scale)), joint="curve")

    # 2027
    ft = font(round(300 * scale))
    text = "2027"
    box = f.textbbox((0, 0), text, font=ft)
    tm = Image.new("L", (S, S), 0)
    ImageDraw.Draw(tm).text((C - (box[2] - box[0]) / 2 - box[0], C + 500 * scale - box[1]), text, font=ft, fill=255)
    shadow = tm.filter(ImageFilter.GaussianBlur(26)).point(lambda v: min(255, v * 2))
    img.paste((9, 10, 15), (0, 0), shadow)
    img.paste(gold, (0, 0), tm)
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
