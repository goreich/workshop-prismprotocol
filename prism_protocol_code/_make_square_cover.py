# -*- coding: utf-8 -*-
"""从封面底图裁 1:1 并排版，产出 512x512 创意工坊缩略封面（同时保留 1536 主图）。"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance

BASE = r"C:/Users/zhaoc/3D Objects/thumb/cover_art/prism_cover_base.png"
OUT_MASTER = r"C:/Users/zhaoc/3D Objects/thumb/cover_art/PRISM_PROTOCOL_square_master.png"
OUT_512 = r"C:/Users/zhaoc/3D Objects/thumb/cover_art/PRISM_PROTOCOL_square_512.png"
OUT_JPG = r"C:/Users/zhaoc/3D Objects/thumb/cover_art/PRISM_PROTOCOL_square_512.jpg"

S = 1536          # 工作尺寸（裁切自底图原生 1536 高）
K = S / 512.0     # 512 设计坐标 → 工作尺寸

F_GEO_B = r"C:/Windows/Fonts/georgiab.ttf"
F_ZH_DISPLAY = r"C:/Windows/Fonts/STZHONGS.TTF"

GOLD = (206, 168, 96)
GOLD_HI = (238, 214, 160)
DARK = (9, 8, 7)
SPECTRUM = [(170, 52, 44), (208, 120, 42), (216, 180, 60),
            (92, 150, 80), (58, 140, 160), (64, 96, 168), (122, 76, 150)]


def fnt(path, px512):
    return ImageFont.truetype(path, max(8, int(round(px512 * K))))


def tw(d, text, font, tr):
    tr = tr * K
    return sum(d.textlength(c, font=font) for c in text) + tr * max(0, len(text) - 1)


def draw_centered(mask, cx, y, text, font, tr, fill=255):
    d = ImageDraw.Draw(mask)
    w = tw(d, text, font, tr)
    x = cx - w / 2.0
    trp = tr * K
    for c in text:
        d.text((x, y), c, font=font, fill=fill)
        x += d.textlength(c, font=font) + trp


def paste_grad(canvas, mask, top, bottom, blur=9, off=(0, 5), sa=235):
    bbox = mask.getbbox()
    if not bbox:
        return
    sm = Image.new("L", canvas.size, 0)
    sm.paste(mask, off)
    sm = sm.filter(ImageFilter.GaussianBlur(blur * K))
    sm = sm.point(lambda v: int(v * sa / 255))
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sh.putalpha(sm)
    canvas.alpha_composite(sh)

    x0, y0, x1, y1 = bbox
    grad = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    gp = grad.load()
    span = max(1, y1 - y0)
    for y in range(y0, min(y1, canvas.height)):
        t = (y - y0) / span
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(x0, min(x1, canvas.width)):
            gp[x, y] = (c[0], c[1], c[2], 255)
    grad.putalpha(mask)
    canvas.alpha_composite(grad)


def main():
    base = Image.open(BASE).convert("RGB")
    # 正方形裁切：prism 偏左上，光束向右，贝伦塔与四名情报员在下方
    x0 = 1080
    im = base.crop((x0, 0, x0 + base.height, base.height)).resize((S, S), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.04)

    # 底部压暗渐变（给标题让位）
    scrim = Image.new("L", (S, S), 0)
    sp = scrim.load()
    y_start, y_end = int(0.56 * S), int(0.985 * S)
    a_max = 236
    for y in range(y_start, S):
        t = min(1.0, (y - y_start) / (y_end - y_start))
        a = int(a_max * (t * t * (3 - 2 * t)))  # smoothstep
        for x in range(S):
            sp[x, y] = a
    black = Image.new("RGB", (S, S), DARK)
    im = Image.composite(black, im, scrim)

    # 四周暗角
    vig = Image.new("L", (S, S), 0)
    vp = vig.load()
    cx = cy = S / 2.0
    for y in range(0, S, 3):
        for x in range(0, S, 3):
            dx = (x - cx) / cx
            dy = (y - cy) / cy
            d = min(1.0, (dx * dx + dy * dy) ** 0.5 / 1.35)
            v = int(140 * (d ** 2.6))
            for yy in (y, y + 1, y + 2):
                for xx in (x, x + 1, x + 2):
                    if yy < S and xx < S:
                        vp[xx, yy] = v
    im = Image.composite(black, im, vig)

    # 轻微颗粒
    noise = Image.effect_noise((S // 2, S // 2), 48).resize((S, S), Image.BILINEAR)
    noise = noise.point(lambda v: int(128 + (v - 128) * 5 / 48))
    im = ImageChops.overlay(im, Image.merge("RGB", (noise, noise, noise)))

    canvas = im.convert("RGBA")

    # 细框 + 四角
    frame = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    ins = int(14 * K)
    fd.rectangle([ins, ins, S - ins - 1, S - ins - 1], outline=(206, 168, 96, 80), width=max(2, int(1.2 * K)))
    L = int(16 * K)
    for (qx, qy, sx, sy) in [(ins, ins, 1, 1), (S - ins - 1, ins, -1, 1),
                             (ins, S - ins - 1, 1, -1), (S - ins - 1, S - ins - 1, -1, -1)]:
        fd.line([(qx + sx * 4 * K, qy + sy * 4 * K), (qx + sx * (4 * K + L), qy + sy * 4 * K)],
                fill=(226, 192, 126, 190), width=max(2, int(1.6 * K)))
        fd.line([(qx + sx * 4 * K, qy + sy * 4 * K), (qx + sx * 4 * K, qy + sy * (4 * K + L))],
                fill=(226, 192, 126, 190), width=max(2, int(1.6 * K)))
    canvas.alpha_composite(frame)

    CX = S / 2.0

    # 眉题
    m = Image.new("L", (S, S), 0)
    f_over = fnt(F_GEO_B, 13.5)
    draw_centered(m, CX, 349 * K, "HEARTS OF IRON IV  ·  PORTUGAL 1936", f_over, 2.2)
    paste_grad(canvas, m, GOLD_HI, GOLD, blur=4, off=(0, 2), sa=225)

    # 中文主标题
    m = Image.new("L", (S, S), 0)
    f_cn = fnt(F_ZH_DISPLAY, 62)
    draw_centered(m, CX, 371 * K, "棱镜协议", f_cn, 12)
    paste_grad(canvas, m, (248, 242, 226), (204, 172, 112), blur=7, off=(0, 4), sa=240)

    # 英文标题
    m = Image.new("L", (S, S), 0)
    f_en = fnt(F_GEO_B, 29)
    draw_centered(m, CX, 441 * K, "PRISM PROTOCOL", f_en, 3.0)
    paste_grad(canvas, m, (242, 232, 210), (190, 156, 96), blur=5, off=(0, 3), sa=235)

    # 七色细条
    rule = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rule)
    seg_w, gap, seg_h = 26 * K, 3.2 * K, 3.0 * K
    total = 7 * seg_w + 6 * gap
    sx = CX - total / 2.0
    ry = 481 * K
    for i, c in enumerate(SPECTRUM):
        x = sx + i * (seg_w + gap)
        rd.rectangle([x, ry, x + seg_w, ry + seg_h], fill=c + (235,))
    canvas.alpha_composite(rule)

    master = canvas.convert("RGB")
    master.save(OUT_MASTER, optimize=True)
    small = master.resize((512, 512), Image.LANCZOS)
    small.save(OUT_512, optimize=True)
    small.save(OUT_JPG, "JPEG", quality=95, subsampling=0, optimize=True)
    # 预览用 128px（模拟工坊搜索结果里的小图）
    small.resize((128, 128), Image.LANCZOS).save(OUT_JPG.replace(".jpg", "_preview128.png"))
    print("ok", small.size)


if __name__ == "__main__":
    main()
