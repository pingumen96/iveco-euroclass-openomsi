"""Marks of the maker and of the operators, as vector drawings. Every function returns an RGBA picture cut to its content."""
import json, os
from math import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
WF = 'C:/Windows/Fonts/'; LG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loghi.json')))
def rs(im, w, h): return im.convert('RGBa').resize((max(1, int(round(w))), max(1, int(round(h)))), Image.LANCZOS).convert('RGBA')
def cut(im, pad=2): b = im.getchannel('A').getbbox(); return im.crop((max(0, b[0] - pad), max(0, b[1] - pad), min(im.width, b[2] + pad), min(im.height, b[3] + pad)))
def flat(m, c, a=255): im = Image.new('RGBA', m.size, tuple(c) + (0,)); im.putalpha(m if a == 255 else m.point(lambda v: v * a // 255)); return im
def outline(P, h, pad=0, sx=1.0):
    """even-odd fill of outlines given in units of their height"""
    w = int(max(x for p in P for x, y in p) * h * sx) + 2 * pad + 2; m = Image.new('1', (w * 2, (h + 2 * pad) * 2))
    for p in P: t = Image.new('1', m.size); ImageDraw.Draw(t).polygon([((x * h * sx + pad) * 2, (y * h + pad) * 2) for x, y in p], fill=1); m = ImageChops.logical_xor(m, t)
    return m.convert('L').resize((w, h + 2 * pad), Image.BOX)
def text(t, f, px, c=(255, 255, 255), stretch=1.0, shear=0.0, stroke=0, sc=None, var=None, track=0):
    ft = ImageFont.truetype(WF + f, int(px))
    if var: ft.set_variation_by_axes(var)
    w = int(sum(ft.getlength(ch) + track for ch in t)) if track else int(ft.getlength(t)); H = int(px * 1.7); g = int(px * .45) + stroke; im = Image.new('RGBA', (w + 2 * g, H), tuple(sc or c) + (0,)); d = ImageDraw.Draw(im)
    def put(**k):
        if not track: d.text((g, H * .68), t, font=ft, anchor='ls', **k); return
        x = g
        for ch in t: d.text((x, H * .68), ch, font=ft, anchor='ls', **k); x += ft.getlength(ch) + track
    if stroke: put(fill=tuple(sc), stroke_width=stroke, stroke_fill=tuple(sc))
    put(fill=tuple(c))
    if shear: im = im.convert('RGBa').transform(im.size, Image.AFFINE, (1, shear, -shear * H * .5, 0, 1, 0), Image.BICUBIC).convert('RGBA')
    if stretch != 1: im = rs(im, im.width * stretch, H)
    return cut(im)
def row(*a, gap=0, valign=.5):
    h = max(x.height for x in a); im = Image.new('RGBA', (sum(x.width for x in a) + gap * (len(a) - 1), h)); x = 0
    for q in a: im.alpha_composite(q, (x, int((h - q.height) * valign))); x += q.width + gap
    return im
def stack(*a, gap=0, align=.5):
    w = max(x.width for x in a); im = Image.new('RGBA', (w, sum(x.height for x in a) + gap * (len(a) - 1))); y = 0
    for q in a: im.alpha_composite(q, (int((w - q.width) * align), y)); y += q.height + gap
    return im
def shadow(im, dx, dy, c=(10, 10, 12), blur=0, a=255):
    p = max(abs(dx), abs(dy)) + blur * 3 + 2; o = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), tuple(c) + (0,)); m = Image.new('L', o.size); m.paste(im.getchannel('A'), (p + dx, p + dy)); m = m.filter(ImageFilter.GaussianBlur(blur)) if blur else m
    o = flat(m, c, a); o.alpha_composite(im, (p, p)); return o
# ---------------------------------------------------------------- maker
def wave(m, h, dark=None):
    """chromed plastic letters: bevelled edges, sky above and ground below, short shadow on the panel"""
    p = int(h * .16); M = Image.new('L', (m.width + 2 * p, m.height + 2 * p)); M.paste(m, (p, p)); a = np.asarray(M, float) / 255; r = h * .045
    hgt = np.asarray(M.filter(ImageFilter.GaussianBlur(r)), float) / 255; gy, gx = np.gradient(hgt); L = -(gy * .85 + gx * .5) * r * 2.2; y = np.linspace(-p / h, 1 + p / h, M.height)[:, None]
    c = np.interp(y, [0, .12, .46, .54, .80, 1], [236, 214, 188, 150, 172, 205]) * np.ones_like(a); c = np.clip(c + L * 150, 48, 255)[..., None] * [.985, 1.0, 1.02]
    if dark is not None: D = np.asarray(Image.fromarray(np.pad(np.asarray(dark), p)), float)[:a.shape[0], :a.shape[1], None] / 255; c = c * (1 - D) + (c * .55 + 10) * D
    rim = np.clip((hgt - .5) * 5, 0, 1)[..., None]; c = c * (.45 + .55 * rim); im = Image.fromarray(np.uint8(np.clip(c, 0, 255))).convert('RGBA'); im.putalpha(M)
    return cut(shadow(im, int(h * .045), int(h * .06), (14, 16, 20), int(h * .02) or 1, 165))
def iveco(h=300): return wave(outline(LG['IVECO'], h), h)
def iveco_flat(h=300, c=(255, 255, 255)): return flat(outline(LG['IVECO'], h), c)
# ---------------------------------------------------------------- operators
def arst(h=240, c=(250, 250, 250), sub=None, ink=None):
    """four signs joined by a line; the letters are cut out, so the colour of the body shows through"""
    k = 4; D = h * k; st = D * 1.49; w = int(3 * st + D); m = Image.new('L', (w, D)); d = ImageDraw.Draw(m); d.rectangle([D * .5, D * .44, w - D * .5, D * .56], fill=255)
    for i in (0, 1, 3): d.ellipse([i * st, 0, i * st + D, D], fill=255)
    x = 2 * st; d.polygon([(x - D * .03, D * .04), (x + D * .10, D * .075), (x + D * .99, D * .06), (x + D * .99, D * .97), (x + D * .03, D * .97), (x + D * .03, D * .20)], fill=255)
    f = ImageFont.truetype(WF + 'segoeuib.ttf', int(D * .80))
    for i, ch in enumerate('arst'): b = f.getbbox(ch, anchor='ls'); d.text((i * st + D * .5 - (b[0] + b[2]) / 2, D * .5 - (b[1] + b[3]) / 2), ch, font=f, anchor='ls', fill=0)
    o = flat(m.resize((w // k, h), Image.LANCZOS), c)
    return o if sub is None else stack(o, text(sub, 'GILB____.TTF', h * .34, c), gap=int(h * 1.06))
def curve(d, pts, ws, c):
    P = np.array(pts, float); q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); n = 160; W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(ws)), ws)
    for i, u in enumerate(np.linspace(0, len(P) - 1 - 1e-9, n)): k = int(u); t = u - k; a, b, e, f = q[k:k + 4]; x, y = .5 * (2 * b + (e - a) * t + (2 * a - 5 * b + 4 * e - f) * t * t + (3 * b - a - 3 * e + f) * t ** 3); r = W[i] / 2; d.ellipse([x - r, y - r, x + r, y + r], fill=c)
FG = (70, 128, 116)
# ---------------------------------------------------------------- stickers
def limite(n, h=200):
    """speed disc on the tail (80 on ordinary roads, 100 on motorways)"""
    k = 4; S = h * k; im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im); e = lambda r, c: d.ellipse([S * (.5 - r), S * (.5 - r), S * (.5 + r), S * (.5 + r)], fill=c + (255,)); e(.5, (244, 244, 242)); e(.485, (198, 30, 34)); e(.385, (244, 244, 242))
    t = text(str(n), 'arialbd.ttf', int(S * .40), (18, 18, 20), .86 if n < 100 else .70); im.alpha_composite(t, ((S - t.width) // 2, (S - t.height) // 2)); return rs(im, h, h)
def targa(posto, prov, anno, sx=1800):
    """white-edged blue bands of the Italian plate; posto 'PF' 360 mm, 'PB' 520 mm; the middle stays empty"""
    mm = sx / 1000; W = int((360 if posto == 'PF' else 520) * mm); H = int(110 * mm); im = Image.new('RGBA', (W, H), (236, 238, 236, 0)); d = ImageDraw.Draw(im); B = (20, 92, 190, 255); b = 45 * mm; Y = (248, 206, 50, 255); Q = (250, 250, 250, 255)
    d.rounded_rectangle([3 * mm, 3 * mm, b + 8 * mm, H - 3 * mm], 5 * mm, fill=B); d.rounded_rectangle([W - b - 8 * mm, 3 * mm, W - 3 * mm, H - 3 * mm], 5 * mm, fill=B); a = np.asarray(im).copy(); a[:, int(b):int(W - b), 3] = 0; im = Image.fromarray(a); d = ImageDraw.Draw(im); cx, cy = 24 * mm, 33 * mm
    for k in range(12): t = 2 * pi * k / 12; x, y = cx + 14.5 * mm * sin(t), cy - 14.5 * mm * cos(t); d.polygon([(x + (2.7 if j % 2 == 0 else 1.1) * mm * sin(j * pi / 5), y - (2.7 if j % 2 == 0 else 1.1) * mm * cos(j * pi / 5)) for j in range(10)], fill=Y)
    d.rectangle([cx - 4 * mm, 62 * mm, cx + 4 * mm, 94 * mm], fill=Q); cx = W - 24 * mm; d.ellipse([cx - 15 * mm, cy - 15 * mm, cx + 15 * mm, cy + 15 * mm], outline=Y, width=int(2.2 * mm))
    for t, y, h, c in ((anno, 33, 15, (248, 206, 50)), (prov, 78, 27, (250, 250, 250))): q = text(t, 'bahnschrift.ttf', h * 1.4 * mm, c, var=[700, 80]); q = rs(q, min(q.width * h * mm / q.height, 34 * mm), h * mm); im.alpha_composite(q, (int(cx - q.width / 2), int(y * mm - q.height / 2)))
    d = ImageDraw.Draw(im)
    for x in (13, W / mm - 13):
        for y in (9, 101): d.ellipse([(x - 3) * mm, (y - 3) * mm, (x + 3) * mm, (y + 3) * mm], fill=(26, 28, 32, 255))
    return im
# ---------------------------------------------------------------- EuroClass and its operators (drawn freehand, simplified: not copies of the real marks)
def euroclass(h=200, c=None):
    """model name on the sides: light italic letters, chromed or in one colour"""
    t = text('EuroClass', 'trebucit.ttf', h * 1.25, (255, 255, 255)); m = t.getchannel('A'); m = m.resize((m.width, h), Image.LANCZOS)
    return flat(m, c) if c else wave(m, h)
def anello(h, c, w=.16, gap=(-60, -20)):
    """ring with a small gap and a point, the 'o' of the cotral mark"""
    k = 4; S = h * k; m = Image.new('L', (S, S)); d = ImageDraw.Draw(m); r = S / 2; ww = int(S * w)
    d.arc([ww / 2, ww / 2, S - ww / 2, S - ww / 2], gap[1], 360 + gap[0], fill=255, width=ww)
    a = radians(gap[1]); cx, cy = r + (r - ww / 2) * cos(a), r + (r - ww / 2) * sin(a); d.polygon([(cx - ww, cy - ww * .2), (cx + ww, cy - ww * .2), (cx + ww * .1, cy + ww * 1.1)], fill=255)
    return flat(m.resize((h, h), Image.LANCZOS), c)
def cotral(h=200, c=(252, 252, 252)):
    a = text('c', 'segoeuisl.ttf', h * 1.30, c); b = text('tral', 'segoeuisl.ttf', h * 1.30, c); x = int(h * .74)
    return row(a, anello(x, c, .15), b, gap=int(h * .03), valign=1.0)
def fms(h=200, c=(252, 252, 252), sub=True):
    t = text('FMS', 'arialbi.ttf', h * 1.25, c, 1.10); bar = Image.new('RGBA', (t.width, max(2, int(h * .10))), (196, 32, 40, 255)); o = stack(t, bar, gap=int(h * .04))
    return stack(o, text('Ferrovie Meridionali Sarde', 'arialbi.ttf', h * .30, c), gap=int(h * .10)) if sub else o
def sita(h=200, c=(252, 252, 252)):
    t = text('SITA', 'arialbi.ttf', h * 1.30, c, 1.12, stroke=0); s = Image.new('RGBA', (int(t.width * .92), max(2, int(h * .07))), tuple(c) + (255,))
    return stack(t, s, gap=int(h * .05), align=1.0)
def tt(h=200, c=(28, 58, 132)):
    """three bands of an arch over the name"""
    k = 4; W = int(h * 1.2 * k); m = Image.new('RGBA', (W, W // 2)); d = ImageDraw.Draw(m)
    for i, col in enumerate(((236, 140, 40), (64, 156, 220), (28, 58, 132))): r = W / 2 - i * W * .07; d.arc([W / 2 - r, W * .02 + i * W * .07, W / 2 + r, W * .98 - i * W * .07 + W * .5], 200, 340, fill=col + (255,), width=int(W * .055))
    a = rs(cut(m), W / k, W / k * cut(m).height / cut(m).width); t = text('TRENTINO TRASPORTI', 'arialbd.ttf', h * .26, c, track=int(h * .02))
    return stack(a, t, gap=int(h * .02))
def extraurbano(h=120, c=(190, 34, 48)): return text('EXTRAURBANO', 'arialbd.ttf', h, c, 1.0)
def atl(h=200, c=(252, 252, 252)):
    t = text('ATL', 'arialbd.ttf', h * 1.30, c, 1.05); g = Image.new('RGBA', (t.width, max(2, int(h * .12))), (70, 170, 70, 255))
    return stack(t, g, text('Azienda Trasporti Livornese', 'arial.ttf', h * .26, c), gap=int(h * .06))
def arpa(h=200, c=(252, 252, 252), sub=True):
    t = text('ARPA', 'GILB____.TTF', h * 1.30, c, 1.05)
    return stack(t, text('Autolinee Regionali Pubbliche Abruzzesi', 'GIL_____.TTF', h * .26, c), gap=int(h * .06)) if sub else t
if __name__ == '__main__':
    A = [iveco(200), euroclass(120), euroclass(90, (250, 250, 250)), cotral(120), fms(110), sita(110), tt(160), extraurbano(80), atl(110), arpa(110), arst(130, sub='trasporto pubblico'), targa('PF', 'CA', '01', 1200), targa('PB', 'TN', '00', 1200)]
    s = Image.new('RGB', (1900, 2200), (62, 132, 204)); x = y = 10; hh = 0
    for a in A:
        if x + a.width > 1890: x = 10; y += hh + 14; hh = 0
        s.paste(a, (x, y), a); x += a.width + 24; hh = max(hh, a.height)
    s.crop((0, 0, 1900, y + hh + 10)).save('../shots/loghi.png')
