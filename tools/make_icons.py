"""畫「木吉他音孔＋2027」圖示：先畫 1024 再縮小。用法：python make_icons.py <輸出資料夾>"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 1024
ABALONE = [(56, 189, 248), (52, 211, 153), (167, 139, 250), (243, 227, 179)]


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def wood():
    """雲杉面板：左上亮、右下深，加幾百條細木紋"""
    img = Image.new("RGB", (S, S))
    px = img.load()
    for y in range(S):
        for x in range(S):
            t = (x * 0.55 + y) / (S * 1.55)
            px[x, y] = lerp((214, 164, 92), (110, 67, 26), t)
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(2027)
    for _ in range(260):
        x = rnd.randrange(S)
        d.line((x, 0, x + rnd.randint(-14, 14), S), fill=(60, 30, 5, rnd.randint(10, 34)), width=rnd.choice((1, 1, 2, 3)))
    return img.filter(ImageFilter.GaussianBlur(0.8))


def font(size):
    for name in ("timesbd.ttf", "georgiab.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def scene(scale=1.0):
    """scale < 1：內容縮在中間（maskable 用，四周留安全邊）"""
    img = wood().convert("RGBA")
    cx = cy = S // 2
    R = round(330 * scale)

    # 音孔的陰影
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((cx - R - 40, cy - R - 20, cx + R + 40, cy + R + 60), fill=(20, 8, 0, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)))

    d = ImageDraw.Draw(img)
    # 鮑魚貝鑲邊：一小格一小格換顏色
    n = 48
    for i in range(n):
        a0 = 360 / n * i
        d.pieslice((cx - R, cy - R, cx + R, cy + R), a0, a0 + 360 / n - 1.6, fill=lerp(ABALONE[i % 4], ABALONE[(i + 1) % 4], 0.35))
    r = R - round(46 * scale)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(247, 227, 161))          # 黃銅細線
    r -= round(10 * scale)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(42, 23, 7))
    r -= round(14 * scale)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(245, 197, 66))           # 相思木金線
    r -= round(8 * scale)
    hole = r
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(13, 9, 6))               # 音孔
    # 音孔裡的微光
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((cx - r * 0.7, cy - r * 0.2, cx + r * 0.7, cy + r * 1.1), fill=(245, 160, 60, 60))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    img.paste(Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(50))), (0, 0), mask)

    d = ImageDraw.Draw(img)
    # 六條弦：粗到細
    gap = round(58 * scale)
    for i, w in enumerate((17, 14, 12, 9, 7, 6)):
        x = cx + round((i - 2.5) * gap)
        w = max(3, round(w * scale))
        d.line((x + 5, 0, x + 5, S), fill=(30, 14, 4), width=w)               # 影子
        d.line((x, 0, x, S), fill=(232, 190, 118) if i < 3 else (240, 244, 249), width=w)
        d.line((x - w // 3, 0, x - w // 3, S), fill=(255, 250, 235), width=max(1, w // 4))

    # 2027 黃銅銘牌
    f = font(round(150 * scale))
    text = "2027"
    box = d.textbbox((0, 0), text, font=f)
    tw, th = box[2] - box[0], box[3] - box[1]
    py = cy + round(hole * 0.34)
    pad = round(30 * scale)
    d.rounded_rectangle((cx - tw / 2 - pad, py - pad * 0.7, cx + tw / 2 + pad, py + th + pad), radius=round(26 * scale), fill=(13, 10, 9), outline=(245, 197, 66), width=max(3, round(6 * scale)))
    d.text((cx - tw / 2 - box[0], py - box[1]), text, font=f, fill=(255, 233, 168))
    return img.convert("RGB")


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
        rounded(full, 220).resize((size, size), Image.LANCZOS).save(out / name)
    full.resize((180, 180), Image.LANCZOS).save(out / "apple-touch-icon.png")      # iOS 自己會切圓角
    scene(0.72).resize((512, 512), Image.LANCZOS).save(out / "icon-maskable-512.png")
    print("ok", sorted(p.name for p in out.glob("*.png")))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "icons")
