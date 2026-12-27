# -*- coding: utf-8 -*-
"""把 AI 底图裁成 1920x1080 并叠加标题，产出创意工坊封面。"""
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops

BASE = r"C:/Users/zhaoc/3D Objects/thumb/cover_art/prism_cover_base.png"
OUT = r"C:/Users/zhaoc/3D Objects/thumb/cover_art/PRISM_PROTOCOL_workshop_1920x1080_v2.png"
W, H = 1920, 1080

F_GEO_B = r"C:/Windows/Fonts/georgiab.ttf"
F_GEO = r"C:/Windows/Fonts/georgia.ttf"
F_ZH_DISPLAY = r"C:/Windows/Fonts/STZHONGS.TTF"
F_ZH = r"C:/Windows/Fonts/msyh.ttc"
F_ZH_B = r"C:/Windows/Fonts/msyhbd.ttc"

GOLD = (206, 168, 96)
GOLD_HI = (238, 214, 160)
IVORY = (240, 232, 212)
MUTED = (176, 164, 140)
DARK = (10, 9, 8)

SPECTRUM = [(170, 52, 44), (208, 120, 42), (216, 180, 60),
            (92, 150, 80), (58, 140, 160), (64, 96, 168), (122, 76, 150)]


# ---------- 基础处理 ----------
def load_base():
    im = Image.open(BASE).convert("RGB")
    # 等比缩放到宽 1920，再垂直居中偏下裁切（尽量保住前景人物）
    nh = round(im.height * W / im.width)
    im = im.resize((W, nh), Image.LANCZOS)
    top = (nh - H) // 2 + 4
    top = max(0, min(top, nh - H))
    im = im.crop((0, top, W, top + H))
    # 压一点对比、略提饱和，让油画质感更稳
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.05)
    return im


def left_scrim(im):
    """左侧压暗渐变，保证文字对比度；再叠一层整体暗角。"""
    w, h = im.size
    scrim = Image.new("L", (w, h), 0)
    px = scrim.load()
    x_end = 1060
    for x in range(x_end):
        t = 1 - x / x_end
        a = int(228 * (t ** 1.55))
        for y in range(h):
            px[x, y] = a
    black = Image.new("RGB", (w, h), DARK)
    im = Image.composite(black, im, scrim.point(lambda v: int(v * 0.92)))

    # 暗角
    vig = Image.new("L", (w, h), 0)
    vp = vig.load()
    cx, cy = w / 2, h / 2
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            dx = (x - cx) / cx
            dy = (y - cy) / cy
            d = min(1.0, (dx * dx + dy * dy) ** 0.5 / 1.35)
            v = int(150 * (d ** 2.6))
            for yy in (y, y + 1):
                for xx in (x, x + 1):
                    if yy < h and xx < w:
                        vp[xx, yy] = v
    return Image.composite(black, im, vig)


def add_grain(im, strength=7):
    random.seed(1936)
    noise = Image.effect_noise((im.width // 2, im.height // 2), 48).resize(im.size, Image.BILINEAR)
    noise = noise.point(lambda v: int(128 + (v - 128) * strength / 48))
    return ImageChops.overlay(im, Image.merge("RGB", (noise, noise, noise))).convert("RGB")


# ---------- 文字工具 ----------
def text_layer(size, drawer):
    """返回 (mask L, 画布 RGB)，先画白字到 mask，再按渐变着色。"""
    pass


def draw_tracked(mask, xy, text, font, tracking=0, fill=255):
    d = ImageDraw.Draw(mask)
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + tracking
    return x


def tracked_width(dummy_draw, text, font, tracking=0):
    return sum(dummy_draw.textlength(ch, font=font) for ch in text) + tracking * max(0, len(text) - 1)


def paste_gradient_text(canvas, mask, top_color, bottom_color, shadow=True, shadow_blur=9, shadow_off=(0, 5), shadow_alpha=200):
    bbox = mask.getbbox()
    if not bbox:
        return
    if shadow:
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sm = Image.new("L", canvas.size, 0)
        sm.paste(mask, (shadow_off[0], shadow_off[1]))
        sm = sm.filter(ImageFilter.GaussianBlur(shadow_blur))
        sm = sm.point(lambda v: int(v * shadow_alpha / 255))
        sh.putalpha(sm)
        canvas.alpha_composite(sh)
    x0, y0, x1, y1 = bbox
    grad = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    gp = grad.load()
    span = max(1, y1 - y0)
    for y in range(y0, min(y1, canvas.height)):
        t = (y - y0) / span
        c = tuple(int(top_color[i] + (bottom_color[i] - top_color[i]) * t) for i in range(3))
        for x in range(x0, min(x1, canvas.width)):
            gp[x, y] = (c[0], c[1], c[2], 255)
    r, g, b, _ = grad.split()
    grad.putalpha(mask)
    canvas.alpha_composite(grad)


def fit_font(path, text, max_width, start_size, tracking_fn, dummy):
    size = start_size
    while size > 20:
        f = ImageFont.truetype(path, size)
        if tracked_width(dummy, text, f, tracking_fn(size)) <= max_width:
            return f, tracking_fn(size), size
        size -= 2
    return ImageFont.truetype(path, 20), 0, 20


def main():
    im = load_base()
    im = left_scrim(im)
    im = add_grain(im, strength=6)
    canvas = im.convert("RGBA")
    dummy = ImageDraw.Draw(Image.new("L", (10, 10)))

    X0 = 100

    # ---- 外框 ----
    frame = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    inset = 30
    fd.rectangle([inset, inset, W - inset - 1, H - inset - 1], outline=(206, 168, 96, 92), width=2)
    # 四角小装饰
    L = 46
    for (cx, cy, sx, sy) in [(inset, inset, 1, 1), (W - inset - 1, inset, -1, 1),
                             (inset, H - inset - 1, 1, -1), (W - inset - 1, H - inset - 1, -1, -1)]:
        fd.line([(cx + sx * 10, cy + sy * 10), (cx + sx * (10 + L), cy + sy * 10)], fill=(226, 192, 126, 200), width=3)
        fd.line([(cx + sx * 10, cy + sy * 10), (cx + sx * 10, cy + sy * (10 + L))], fill=(226, 192, 126, 200), width=3)
    canvas.alpha_composite(frame)

    # ---- 眉题 ----
    m = Image.new("L", canvas.size, 0)
    f_over = ImageFont.truetype(F_GEO_B, 25)
    f_over_zh = ImageFont.truetype(F_ZH_B, 25)
    x = X0
    x = draw_tracked(m, (x, 212), "HEARTS OF IRON IV", f_over, 6)
    d = ImageDraw.Draw(m)
    d.line([(x + 16, 222), (x + 16, 248)], fill=150, width=2)
    x += 34
    draw_tracked(m, (x, 210), "葡萄牙 · 1936", f_over_zh, 5)
    paste_gradient_text(canvas, m, GOLD_HI, GOLD, shadow_blur=6, shadow_off=(0, 3), shadow_alpha=220)

    # ---- 英文主标题 ----
    MAXW = 720
    f_big, tr_big, size_big = fit_font(F_GEO_B, "PROTOCOL", MAXW, 170, lambda s: 4, dummy)
    m = Image.new("L", canvas.size, 0)
    y1 = 258
    draw_tracked(m, (X0 - 4, y1), "PRISM", f_big, tr_big)
    y2 = y1 + int(size_big * 0.93)
    draw_tracked(m, (X0 - 4, y2), "PROTOCOL", f_big, tr_big)
    paste_gradient_text(canvas, m, (246, 236, 214), (186, 150, 88), shadow_blur=14, shadow_off=(0, 6), shadow_alpha=235)

    # 标题下细线
    line_y = y2 + int(size_big * 0.93) + 26
    deco = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    dd.line([(X0, line_y), (X0 + 700, line_y)], fill=(206, 168, 96, 150), width=2)
    dd.polygon([(X0 + 712, line_y - 7), (X0 + 719, line_y), (X0 + 712, line_y + 7), (X0 + 705, line_y)], fill=(226, 192, 126, 220))
    canvas.alpha_composite(deco)

    # ---- 中文主标题 ----
    y_zh = line_y + 28
    f_zh = ImageFont.truetype(F_ZH_DISPLAY, 116)
    m = Image.new("L", canvas.size, 0)
    draw_tracked(m, (X0 - 2, y_zh), "棱镜协议", f_zh, 20)
    paste_gradient_text(canvas, m, (248, 242, 226), (208, 190, 152), shadow_blur=14, shadow_off=(0, 6), shadow_alpha=235)

    # ---- 七色光分隔条 ----
    y_rule = y_zh + 168
    rule = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(rule)
    sx, sw, sg, sh = X0, 52, 7, 6
    for i, c in enumerate(SPECTRUM):
        x0 = sx + i * (sw + sg)
        rd.rectangle([x0, y_rule, x0 + sw, y_rule + sh], fill=c + (235,))
    rd.line([(sx + 7 * (sw + sg) + 8, y_rule + sh // 2), (X0 + 700, y_rule + sh // 2)], fill=(206, 168, 96, 120), width=1)
    canvas.alpha_composite(rule)

    # ---- 副标题两行 ----
    m = Image.new("L", canvas.size, 0)
    f_sub = ImageFont.truetype(F_ZH_B, 33)
    draw_tracked(m, (X0, y_rule + 30), "权力平衡双轴 · 装备分流 · 情报立国", f_sub, 4)
    paste_gradient_text(canvas, m, (236, 226, 204), (196, 180, 148), shadow_blur=7, shadow_off=(0, 3), shadow_alpha=220)

    m = Image.new("L", canvas.size, 0)
    f_sub2 = ImageFont.truetype(F_ZH, 26)
    draw_tracked(m, (X0, y_rule + 88), "中立小国为自己铸造的那把伞 —— 把信息变成第三种资源", f_sub2, 3)
    paste_gradient_text(canvas, m, (176, 166, 144), (150, 140, 120), shadow_blur=6, shadow_off=(0, 2), shadow_alpha=200)

    # ---- 页脚 ----
    foot_y = 986
    foot = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    fd = ImageDraw.Draw(foot)
    fd.line([(X0, foot_y - 20), (X0 + 720, foot_y - 20)], fill=(206, 168, 96, 90), width=1)
    canvas.alpha_composite(foot)

    m = Image.new("L", canvas.size, 0)
    f_foot = ImageFont.truetype(F_ZH, 21)
    txt = "前置：原版海军重置（VNR）"
    draw_tracked(m, (X0, foot_y), txt, f_foot, 2)
    paste_gradient_text(canvas, m, (170, 160, 138), (140, 130, 112), shadow_blur=5, shadow_off=(0, 2), shadow_alpha=200)

    # ---- 右上角小印章 ----
    stamp = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    f_st = ImageFont.truetype(F_GEO_B, 18)
    label = "PORTUGAL  ·  INTELLIGENCE  ·  BALANCE OF POWER"
    tw = tracked_width(dummy, label, f_st, 5)
    draw_tracked(Image.new("RGBA", (1, 1)), (0, 0), "", f_st)  # noop
    st_mask = Image.new("L", canvas.size, 0)
    draw_tracked(st_mask, (W - 84 - tw, 56), label, f_st, 5)
    paste_gradient_text(canvas, st_mask, (206, 180, 130), (150, 126, 84), shadow_blur=5, shadow_off=(0, 2), shadow_alpha=200)

    out = canvas.convert("RGB")
    out.save(OUT, optimize=True)
    # 另存 WebP（小体积备选）与 JPEG q97 4:4:4（<1MB 的高清上传版）
    out.save(OUT.replace(".png", ".webp"), quality=92, method=6)
    out.save(OUT.replace(".png", ".jpg"), "JPEG", quality=97, subsampling=0, optimize=True, progressive=True)
    print("saved", OUT, out.size)


if __name__ == "__main__":
    main()
