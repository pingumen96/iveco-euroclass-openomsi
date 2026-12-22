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
def euroclass(h=200, c=(238, 236, 226), riga='l'):
    """name on the sides: upright bold letters with 'by ORLANDI' in small under them, at the left or (riga='r') at the right (photos of K5014 and 1656)"""
    a = text('EuroClass', 'trebucbd.ttf', h * 1.25, c, .92, stroke=max(1, int(h * .02)), sc=c); b = text('by ORLANDI', 'trebucbd.ttf', h * .52, c, .92); return shadow(stack(a, b, gap=int(h * .16), align=0 if riga == 'l' else 1), 0, max(1, int(h * .02)), (20, 24, 30), 1, 120)
def tratto(d, P, w, c=255):
    """line of constant width through the points P, with square ends"""
    P = np.array(P, float); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = t[:, ::-1] * [1, -1] * w / 2; d.polygon([tuple(p) for p in np.vstack([P + n, (P - n)[::-1]])], fill=c)
def arco(cx, cy, r, a0, a1, n=60): return [(cx + r * cos(radians(a)), cy + r * sin(radians(a))) for a in np.linspace(a0, a1, n)]
def cotral(h=200, c=(252, 252, 252)):
    """c and o in one line round a dot, open letters (front of 5042 and side of 5252)"""
    k = 4 * h / 247; m = Image.new('L', (int(920 * k), int(260 * k))); d = ImageDraw.Draw(m); K = lambda L: [((x - 40) * k, (y - 32) * k) for x, y in L]; T = lambda L, w=35: tratto(d, K(L), w * k)
    T(arco(140, 170, 75, -90, -360) + arco(314, 168, 99, -178, 135, 120)); x, y = K([(313, 167)])[0]; r = 48 * k; d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    T([(490, 50), (490, 188)] + arco(555, 190, 65, 180, 100)); d.rectangle([*K([(490, 82)])[0], *K([(543, 112)])[0]], fill=255)
    T([(615, 240), (615, 152)] + arco(672, 150, 57, 180, 262)); T(arco(755, 150, 63, -88, 0) + [(818, 237)]); T(arco(765, 206, 62, -40, -268)); T([(900, 38), (900, 188)] + arco(965, 190, 65, 180, 100))
    return cut(flat(m.resize((m.width // 4, m.height // 4), Image.LANCZOS), c), 0)
def regione_lazio(h=200):
    """arms and name on the tail of the Cotral coaches (side of 5307), simplified"""
    k = 4 * h / 250; im = Image.new('RGBA', (int(680 * k), int(250 * k))); d = ImageDraw.Draw(im); P = lambda *L: [(x * k, y * k) for x, y in L]; W = (244, 248, 250, 255)
    O = [(56, 4), (134, 4), (188, 62), (188, 178), (134, 244), (56, 244), (2, 178), (2, 62)]; d.polygon(P(*O), fill=(236, 226, 186, 255)); Q = [(95 + (x - 95) * .86, 124 + (y - 124) * .86) for x, y in O]; d.polygon(P(*Q), fill=(232, 214, 196, 255))
    d.polygon(P((60, 22), (95, 22), (95, 118), (20, 118), (20, 66)), fill=(96, 84, 150, 255)); d.polygon(P((95, 22), (130, 22), (170, 66), (170, 118), (95, 118)), fill=(176, 160, 96, 255)); d.polygon(P((20, 130), (95, 130), (95, 226), (62, 226), (20, 174)), fill=(206, 76, 58, 255)); d.polygon(P((95, 130), (170, 130), (170, 174), (128, 226), (95, 226)), fill=(170, 92, 104, 255)); d.polygon(P((95, 62), (128, 96), (128, 142), (95, 184), (62, 142), (62, 96)), fill=(226, 196, 200, 255))
    w = int(9 * k)
    for L in (((210, 8), (550, 8), (585, 44), (612, 14), (668, 14)), ((585, 44), (530, 120), (212, 120)), ((214, 230), (560, 230), (625, 120), (672, 120)), ((585, 190), (612, 230), (672, 230))): d.line(P(*L), fill=W, width=w, joint='curve')
    for t, y, x1 in (('REGIONE', 66, 512), ('LAZIO', 176, 426)): q = text(t, 'arialbd.ttf', 96 * k, W[:3]); q = q.resize((int((x1 - 212) * k), int(74 * k)), Image.LANCZOS); im.alpha_composite(q, (int(212 * k), int(y * k - q.height / 2)))
    return rs(im, im.width / 4, im.height / 4)
def fms(h=200, c=(18, 22, 62)):
    """mark of the Ferrovie Meridionali Sarde: heavy slanted letters cut by a thin line (traced from the picture on Wikimedia Commons)"""
    return flat(outline(LG['FMS'], h), c)
def sita(h=200, c=(252, 252, 252)):
    t = text('SITA', 'arialbi.ttf', h * 1.30, c, 1.12, stroke=0); s = Image.new('RGBA', (int(t.width * .92), max(2, int(h * .07))), tuple(c) + (255,))
    return stack(t, s, gap=int(h * .05), align=1.0)
def tt(h=200, chiaro=False):
    """two thin arches over the name, half dark and half light (fronts and sides of 1655-1663); chiaro: all white"""
    k = 4; H = h * k; N, G_, Z = ((28, 44, 104), (232, 170, 48), (84, 170, 224)) if not chiaro else ((248, 248, 246),) * 3; P = lambda t, z, c: text(t, 'GILB____.TTF', H * z, c)
    a, b = P('T', .62, N), P('REN', .48, N); g = int(H * .02); T = row(a, b, P('TI', .48, G_), P('NO', .48, N), Image.new('RGBA', (int(H * .05), 4)), P('T', .62, Z), P('RASPORTI', .48, Z), gap=g, valign=1.0)
    W = T.width; im = Image.new('RGBA', (W, int(H * 1.02))); im.alpha_composite(T, (0, im.height - T.height)); d = ImageDraw.Draw(im)
    for x0, x1, y0, top, c, w in ((.36, .80, .50, .02, N, .085), (.40, .74, .56, .20, G_, .075)):
        X = np.linspace(-1, 1, 60); up = [((x0 + (x1 - x0) * (x + 1) / 2) * W, (top + (y0 - top) * abs(x) ** 2.2) * H) for x in X]; lo = [(p[0], p[1] + H * w * (1 - x * x)) for p, x in zip(up, X)]; d.polygon(up + lo[::-1], fill=c + (255,))
    for x, y in ((.80, .30), (.845, .40)): d.polygon([(x * W, y * H), ((x + .03) * W, (y + .05) * H), ((x + .024) * W, (y + .12) * H), ((x - .006) * W, (y + .07) * H)], fill=N + (255,))
    return rs(cut(im), cut(im).width / k, cut(im).height / k)
def tt_segni(ppm=2000, c=(128, 24, 44)):
    """dark red strokes on the left of the front: a long blade, a short one, three drops; the picture covers x 1.04 to .42 and z .92 to 1.33"""
    im = Image.new('RGBA', (int(.62 * ppm), int(.41 * ppm)), tuple(c) + (0,)); d = ImageDraw.Draw(im); P = lambda L: [((1.04 - x) * ppm, (1.33 - z) * ppm) for x, z in L]
    def liscia(L, n=14):
        q = np.vstack([L[0], L, L[-1]]).astype(float); o = []
        for i in range(len(L) - 1): p0, p1, p2, p3 = q[i:i + 4]; o += [tuple(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)) for t in np.linspace(0, 1, n)]
        return o
    d.polygon(P(liscia([(.965, 1.313), (.875, 1.268), (.785, 1.185), (.700, 1.078)]) + liscia([(.703, 1.060), (.790, 1.130), (.890, 1.225), (1.022, 1.313)])), fill=c)
    d.polygon(P(liscia([(.548, 1.268), (.530, 1.200), (.532, 1.120)]) + liscia([(.545, 1.115), (.590, 1.185), (.668, 1.268)])), fill=c)
    for x, z in ((.640, 1.014), (.540, .992), (.468, 1.038)): d.polygon(P(liscia([(x + .012, z + .058), (x - .018, z + .010), (x - .030, z - .055)]) + liscia([(x - .024, z - .058), (x + .022, z - .008), (x + .028, z + .045)])), fill=c)
    return im
def extraurbano(h=120, c=(124, 24, 42)): return text('EXTRAURBANO', 'arialbd.ttf', h, c, 1.0)
def atl(h=200):
    """green and dark blue flag beside the slanted name (front and side of K5014)"""
    k = 4 * h / 945; X = 1.70; P = lambda L: [((x - 46) * X * k, (y - 32) * k) for x, y in L]; im = Image.new('RGBA', (int(918 * X * k), int(946 * k))); d = ImageDraw.Draw(im); V, B = (146, 216, 122, 255), (50, 48, 116, 255)
    d.polygon(P([(225, 35), (492, 298), (205, 300), (158, 250)]), fill=V); d.polygon(P([(145, 333), (492, 328), (410, 675), (50, 680)]), fill=V); d.polygon(P([(48, 708), (328, 702), (380, 750), (318, 975)]), fill=B)
    d.polygon(P([(430, 672), (518, 330), (580, 330), (594, 392), (612, 328), (868, 325), (845, 565), (962, 565), (945, 662), (752, 665), (788, 432), (735, 435), (712, 667), (578, 668), (560, 615), (515, 615), (500, 672)]), fill=B)
    for q in ([(605, 435), (672, 432), (645, 635)], [(540, 515), (524, 586), (557, 586)]): d.polygon(P(q), fill=(0, 0, 0, 0))
    return rs(im, im.width / 4, im.height / 4)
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
