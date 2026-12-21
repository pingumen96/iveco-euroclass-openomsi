"""All EuroClass textures and fonts, painted from code (no photo, no third-party file). Liveries: liv.py"""
from com import *
import loghi
from scipy import ndimage as ndi
# the interior has its own generator (tex_i.py); here only what the outside needs
DENTRO = {'ec_parete', 'ec_soffitto', 'ec_plastica', 'ec_pavimento', 'ec_corrimano', 'ec_guscio', 'ec_cruscotto', 'ec_sedile', 'ec_tenda', 'ec_volante', 'ec_cappelliera', 'ec_obliteratrice', 'ec_stemma', 'ec_lcd', 'ec_strumenti', 'ec_strumenti_luce', 'ec_spie', 'ec_tasti', 'ec_tasti_on'}
_save = save
def save(im, n, a=None): n in DENTRO or _save(im, n, a)
# ------------------------------------------------------------------ plain materials
save(noise(256, 256, (17, 18, 19), 2.0), 'ec_nero', .10); save(noise(128, 128, (12, 12, 13), 1.5), 'ec_gomma_nera', .02)
save(noise(512, 512, (168, 169, 168), 3, 1), 'ec_parete', .03); save(noise(512, 512, (214, 213, 206), 2.5, 1), 'ec_soffitto', .03); save(noise(256, 256, (150, 152, 152), 3, .6), 'ec_plastica', .05)
fl = np.asarray(noise(1024, 1024, (96, 98, 101), 3, .5), float); yy, xx = np.mgrid[0:1024, 0:1024]; b = np.hypot((xx + (yy // 32 % 2) * 16) % 32 - 16, yy % 32 - 16) < 10; fl[b] += 16; fl[np.roll(b, 3, 0) & ~b] -= 22; save(Image.fromarray(np.uint8(np.clip(fl, 0, 255))).filter(ImageFilter.GaussianBlur(.7)), 'ec_pavimento', .04)
save(noise(128, 128, (226, 176, 22), 4), 'ec_giallo', .06); save(noise(128, 128, (96, 100, 106), 3), 'ec_corrimano', .20); save(noise(256, 256, (38, 46, 92), 3, .6), 'ec_guscio', .04); save(noise(512, 512, (70, 71, 74), 3, .6), 'ec_cruscotto', .05); save(noise(128, 128, (30, 31, 33), 2, .5), 'ec_plastica_nera', .14); save(noise(128, 128, (150, 152, 154), 2), 'ec_grigio', .12); save(noise(128, 128, (222, 224, 224), 2), 'ec_bianco_op', .08)
s = Image.new('RGB', (2048, 2048), (30, 40, 128)); d = ImageDraw.Draw(s)
for k in range(9000): x, y = rng.integers(0, 2048, 2); r = int(rng.integers(3, 8)); d.ellipse([x, y, x + r, y + r], fill=[(64, 104, 196), (44, 62, 160), (22, 28, 96)][rng.integers(0, 3)])
for k in range(74):                                                        # loose coloured curls on blue cloth
    x, y = rng.uniform(0, 2048, 2); a = rng.uniform(0, 2 * pi); c = [(236, 120, 40), (70, 200, 170), (226, 60, 60), (236, 206, 70), (120, 190, 240)][k % 5]; da = rng.uniform(-.05, .05); n = int(rng.integers(30, 80)); pts = []
    for q in range(n): x += 12 * cos(a); y += 12 * sin(a); a += da + .02 * sin(q * .2); pts.append((x, y))
    for ox in (-2048, 0, 2048):
        for oy in (-2048, 0, 2048): d.line([(p + ox, q + oy) for p, q in pts], fill=c, width=int(rng.integers(8, 14)), joint='curve')
s = s.resize((1024, 1024), Image.LANCZOS); s = Image.fromarray(np.uint8(np.clip(np.asarray(s, float) + rng.normal(0, 6, (1024, 1024, 1)), 0, 255))); save(s, 'ec_sedile', .0)
save(noise(128, 128, (112, 114, 124), 3), 'ec_tenda', .02); save(noise(128, 128, (54, 56, 59), 2, .5), 'ec_volante', .06)
g = noise(1024, 256, (186, 186, 181), 2, 1); d = ImageDraw.Draw(g)
for k in range(28):
    if k % 14: d.line([(k * 36.57, 70), (k * 36.57, 214)], fill=(150, 150, 147), width=5); d.line([(k * 36.57 + 5, 70), (k * 36.57 + 5, 214)], fill=(206, 206, 202), width=3)
    else: d.line([(k * 36.57 + 2, 0), (k * 36.57 + 2, 255)], fill=(112, 112, 110), width=5)
save(g, 'ec_cappelliera', .03)
# glass: alpha = opacity (and share of reflection)
save(Image.new('RGB', (64, 64), (15, 19, 20)), 'ec_vetro', .80); save(Image.new('RGB', (64, 64), (60, 74, 72)), 'ec_vetro_int', .12); 
gw, gh = 2048, 1134; yy, xx = np.mgrid[0:gh, 0:gw]; X = np.abs(1.30 - xx / gw * 2.60); Z = 2.75 - yy / gh * 1.44; ex = np.clip((X - 1.030) / .148, 0, 1); ez = np.maximum(np.clip((Z - 2.545) / .14, 0, 1), np.clip((1.525 - Z) / .122, 0, 1)); fr = np.clip((np.hypot(ex, ez) - .96) / .06, 0, 1)
al = np.uint8(255 * (.22 + .78 * fr)); g = np.where(fr[..., None] > .5, np.array([15, 16, 18]), np.array([34, 44, 42])); save(Image.fromarray(np.uint8(g)), 'ec_vetro_ant', Image.fromarray(al))
g = Image.new('RGB', (256, 256), (14, 14, 15)); d = ImageDraw.Draw(g)
for k in range(8): d.rectangle([6, k * 32 + 4, 249, k * 32 + 15], fill=(58, 60, 63)); d.rectangle([6, k * 32 + 15, 249, k * 32 + 18], fill=(90, 92, 95))
save(g, 'ec_griglia', .06)
g = Image.new('RGB', (128, 128), (7, 7, 8)); d = ImageDraw.Draw(g)                                  # wire mesh of the air intake under the belt
for k in range(-4, 9): d.line([(k * 32, 0), (k * 32 + 128, 128)], fill=(46, 47, 50), width=7); d.line([(k * 32, 128), (k * 32 + 128, 0)], fill=(46, 47, 50), width=7)
save(g, 'ec_rete', .04)
# rain for the plain graphics modes and the original OMSI 2 (openOMSI draws its own drops): one metre of glass a tile
r_ = np.random.default_rng(77); n = 1024; al = np.zeros((n, n)); lu = np.full((n, n), 120.0); yy, xx = np.mgrid[-40:41, -40:41]
def goccia(cx, cy, ra, al_=1.0):
    e_ = np.hypot(xx / ra, yy / (ra * al_)); h = np.clip((1 - e_) * 3, 0, 1) * (.45 + .55 * np.clip((e_ - .45) / .4, 0, 1)) * (e_ < 1); iy, ix = np.ix_((np.arange(-40, 41) + int(cy)) % n, (np.arange(-40, 41) + int(cx)) % n); k = h > al[iy, ix]; al[iy, ix] = np.maximum(al[iy, ix], h); lu[iy, ix] = np.where(k, np.clip(105 + 60 * yy / (ra * al_) + 150 * (np.hypot(xx / ra + .30, yy / (ra * al_) + .35) < .22), 40, 255), lu[iy, ix])
for _ in range(2600): goccia(*r_.uniform(0, n, 2), r_.uniform(1.5, 3.6))
for _ in range(420): goccia(*r_.uniform(0, n, 2), r_.uniform(4, 8), r_.uniform(1, 1.35))
for _ in range(9):
    x_, y_ = r_.uniform(0, n, 2)
    for t in range(int(r_.uniform(40, 190))): x_ += r_.normal(0, .35); goccia(x_, y_ + t * 2, r_.uniform(1.6, 2.4), 1.4)
    goccia(x_, y_ + t * 2, 6.5, 1.5)
save(Image.fromarray(np.uint8(np.repeat(lu[..., None], 3, 2) * [.97, 1.0, 1.03]).clip(0, 255)), 'ec_pioggia', Image.fromarray(np.uint8(al * 95)))
# wheels
def disc(n, bg): return Image.new('RGB', (n, n), bg)
g = disc(1024, (20, 20, 21)); d = ImageDraw.Draw(g)
for r, c in ((505, (24, 24, 25)), (480, (36, 36, 37)), (474, (26, 26, 27)), (372, (40, 40, 41)), (366, (27, 27, 28)), (318, (18, 18, 18))): d.ellipse([512 - r, 512 - r, 512 + r, 512 + r], fill=c)
for k in range(72): a = 2 * pi * k / 72; d.line([(512 + 488 * cos(a), 512 + 488 * sin(a)), (512 + 512 * cos(a), 512 + 512 * sin(a))], fill=(10, 10, 10), width=8)
def terra(g, quanto, col, seme):
    """dried road dust on a wheel: rings, patches and speckles"""
    r = np.random.default_rng(seme); n = g.width; yy, xx = np.mgrid[0:n, 0:n]; R_ = np.hypot(xx - n / 2, yy - n / 2) / (n / 2); up = lambda m: np.asarray(Image.fromarray(np.uint8(r.uniform(0, 255, (m, m)))).resize((n, n), Image.BICUBIC), float) / 255
    k = np.interp(R_, *quanto) * (.55 + .9 * up(9)) * (.75 + .5 * up(60)) * (.85 + .3 * up(n // 3)); k = np.clip(k, 0, .85)[..., None]; return Image.fromarray(np.uint8(np.clip(np.asarray(g, float) * (1 - k) + np.array(col, float) * k, 0, 255)))
g = terra(g, ([0, .60, .64, .80, .93, 1], [.30, .34, .46, .30, .40, .52]), (104, 96, 84), 5); save(g, 'ec_gomma', .0)
g = disc(1024, (122, 125, 128)); d = ImageDraw.Draw(g); R = lambda r: [512 - r * 512, 512 - r * 512, 512 + r * 512, 512 + r * 512]
for r, c in ((1, (146, 149, 152)), (.94, (104, 107, 110)), (.90, (132, 135, 138)), (.60, (116, 119, 122)), (.42, (84, 86, 89)), (.36, (70, 72, 74)), (.12, (52, 53, 55))): d.ellipse(R(r), fill=c)
for k in range(8):
    a = 2 * pi * k / 8; x, y = 512 + 512 * .745 * cos(a), 512 + 512 * .745 * sin(a); d.ellipse([x - 47, y - 47, x + 47, y + 47], fill=(120, 122, 125)); d.ellipse([x - 40, y - 40, x + 40, y + 40], fill=(14, 14, 15))
g = terra(g, ([0, .34, .44, .62, .86, .93, 1], [.50, .44, .62, .40, .34, .60, .30]), (92, 78, 62), 8)
save(Image.fromarray(np.uint8(np.clip(np.asarray(g.filter(ImageFilter.GaussianBlur(1)), float) * (.93 + .14 * np.asarray(Image.fromarray(np.uint8(rng.uniform(0, 255, (24, 24)))).resize((1024, 1024), Image.BICUBIC), float)[..., None] / 255), 0, 255))), 'ec_cerchio', .10)
# ------------------------------------------------------------------ lamps (off / on)
def lamps(on):
    n = 1024; g = Image.new('RGB', (n, n), (14, 14, 15)); d = ImageDraw.Draw(g)
    def lens(x0, y0, x1, y1, c, glow=None, rib=10):
        col = glow if on and glow else c; d.rounded_rectangle([x0, y0, x1, y1], 12, fill=tuple(int(v * .55) for v in col)); d.rounded_rectangle([x0 + 5, y0 + 5, x1 - 5, y1 - 5], 10, fill=col)
        for x in range(x0 + 10, x1 - 6, rib): d.line([(x, y0 + 8), (x, y1 - 8)], fill=tuple(int(min(255, v * 1.12 + 6)) for v in col), width=2)
    lens(780, 14, 1012, 88, (206, 110, 34), (255, 160, 40), 10); lens(780, 270, 1012, 344, (150, 20, 22), (255, 40, 36), 10)
    for x, retro in ((512, False), (768, True)):                              # rear clusters 3 x 2, inner column on the left: tail / brake / indicator above, fog or reverse / tail / indicator below
        d.rectangle([x, 512, x + 255, 1023], fill=(20, 20, 21)); w_ = 85
        RED, RON = (172, 26, 30), (255, 40, 34); AMB, AON = (214, 122, 40), (255, 160, 40)
        for c_, r_, col, on_ in ((0, 0, RED, RON), (1, 0, RED, (255, 34, 30)), (2, 0, AMB, AON), (1, 1, RED, RON), (2, 1, AMB, AON), (0, 1, *(((206, 208, 208), (255, 252, 244)) if retro else (RED, RON)))):
            lens(x + c_ * w_ + 3, 512 + r_ * 256 + 4, x + (c_ + 1) * w_ - 3, 512 + (r_ + 1) * 256 - 4, col, on_, 9)
    return g
save(lamps(False), 'ec_fari', .22); save(lamps(True), 'ec_fari_on', .05)
def front_lamp(on):
    """headlamp unit drawn in metres along the surface (inner end on the left): blank panel | one rectangular lens with two reflectors behind it | clear indicator with amber bulb; below it the fog lamp"""
    Q = I['FARO']; n, h = 2048, 512; g = Image.new('RGB', (n, 1024), (12, 12, 13)); d = ImageDraw.Draw(g); X = lambda v: v / Q['L'] * n; Y = lambda z: (Q['z1'] - z) / Q['H'] * h; r_ = np.random.default_rng(3)
    d.rounded_rectangle([0, 0, n + 60, h - 1], 70, fill=(21, 22, 24)); d.rounded_rectangle([16, 16, n + 60, h - 18], 58, fill=(11, 11, 12))
    # lens: u 0 inner .. 1 outer
    a0, a1, b0, b1 = int(X(Q['l0'])), int(X(Q['l1'])), int(Y(.995)), int(Y(.845)); w, e = a1 - a0, b1 - b0; v, u = np.mgrid[0:e, 0:w] / np.array([e, w])[:, None, None]; asp = w / e; div = .315
    dx, dy = (u - .155) * asp, v - .5; rr = np.hypot(dx, dy); inn = 196 - 56 * v + 54 * np.exp(-((rr - .40) / .07) ** 2) - 88 * np.exp(-(rr / .135) ** 2) + 78 * np.exp(-((dx + .05) ** 2 + (dy + .05) ** 2) / .0016) + 26 * np.sin(np.arctan2(dy, dx) * 2 + .6) * (rr < .47)      # round main-beam reflector with its bulb shield
    nc, nr = 9, 3; cu = np.clip(((u - div) / (1 - div) * nc).astype(int), 0, nc - 1); cr = np.clip((v * nr).astype(int), 0, nr - 1); ce = np.r_[0, np.cumsum(r_.uniform(.6, 1.5, 13))]; ce /= ce[-1]; ci = np.clip(np.searchsorted(ce, np.clip((u - div) / (1 - div), 0, 1), 'right') - 1, 0, 12); F_ = ndi.gaussian_filter(r_.uniform(-24, 24, (2, 13))[(v > .52).astype(int), ci], 4.0); fu, fv = ((u - div) / (1 - div) * nc) % 1, (v * nr) % 1; px, py = (u - .665) * asp, v - .50; rb = np.hypot(px, py)
    out = 208 + F_ + 16 * np.sin((u - .665) * 9) * np.sign(v - .5) - 58 * np.exp(-((v - .02) / .12) ** 2) - 46 * np.exp(-((v - 1) / .16) ** 2) + 40 * np.exp(-(py / .13) ** 2) - 92 * np.exp(-(rb / .085) ** 2) + 120 * np.exp(-((px + .02) ** 2 + (py + .02) ** 2) / .0011) + 3.5 * np.sin(u * w / 7.0 * 2 * pi)
    sh = np.where(u < div, inn, out); sh = np.where(np.abs(u - div) < .006, 96, sh); ed = np.minimum(np.minimum(u, 1 - u) * asp, np.minimum(v, 1 - v)); sh = sh * np.clip(.50 + ed / .05, 0, 1); col = np.clip(sh, 22, 250)[..., None] * np.array([.96, 1.0, 1.035])
    if on:
        out_ = 205 + 30 * np.exp(-(rb / .55) ** 2) + F_ * .5 + 60 * np.exp(-(rb / .22) ** 2); inn_ = 128 + 40 * np.exp(-((rr - .38) / .08) ** 2); hi = 190 + 60 * np.exp(-(rr / .40) ** 2); sh = np.where(u < div, inn_, out_) * np.clip(.62 + ed / .05, 0, 1); col = np.clip(sh, 0, 255)[..., None] * np.array([1.06, 1.0, .88])
    g.paste(Image.fromarray(np.uint8(np.clip(col, 0, 255))), (a0, b0)); d.rounded_rectangle([a0 - 4, b0 - 4, a1 + 4, b1 + 4], 16, outline=(8, 8, 9), width=9); d.rounded_rectangle([a0 + 6, b0 + 6, a1 - 6, b1 - 6], 10, outline=(92, 96, 100) if not on else (236, 228, 206), width=3)
    # indicator: colourless outer part, amber glow of the bulb
    a0, a1, b0, b1 = int(X(Q['i0'])), int(X(Q['i1'])), int(Y(1.000)), int(Y(.840)); w, e = a1 - a0, b1 - b0; v, u = np.mgrid[0:e, 0:w] / np.array([e, w])[:, None, None]; k = np.exp(-(((u - .42) / .34) ** 2 + ((v - .5) / .34) ** 2))[..., None]; rib = (1 + .07 * np.sin(v * e / 13 * 2 * pi) + .04 * np.sin(u * w / 15 * 2 * pi))[..., None]
    c = ((1 - k * .62) * np.array([224, 204, 190]) + k * .62 * np.array([230, 138, 76])) * rib * (1.06 - .22 * v)[..., None] if not on else ((1 - k * .7) * np.array([255, 150, 40]) + k * .7 * np.array([255, 214, 120])) * rib
    g.paste(Image.fromarray(np.uint8(np.clip(c, 0, 255))), (a0, b0)); d.rounded_rectangle([a0 - 4, b0 - 4, a1 + 4, b1 + 4], 18, outline=(8, 8, 9), width=9); d.rounded_rectangle([a0 + 6, b0 + 6, a1 - 6, b1 - 6], 12, outline=(236, 226, 218) if not on else (255, 196, 110), width=3)
    # fog lamp 0..819 x 512..1023
    d.rectangle([0, 512, 830, 1023], fill=(12, 12, 14)); v, u = np.mgrid[0:430, 0:740] / np.array([430, 740])[:, None, None]; ed = np.minimum(np.minimum(u, 1 - u) * 1.72, np.minimum(v, 1 - v)); sh = (150 - 46 * v + 16 * np.sin(u * 740 / 21 * 2 * pi) + 40 * np.exp(-(((u - .5) / .30) ** 2 + ((v - .46) / .30) ** 2))) * np.clip(.42 + ed / .13, 0, 1); m = Image.new('L', (740, 430)); ImageDraw.Draw(m).rounded_rectangle([0, 0, 739, 429], 96, fill=255)
    g.paste(Image.fromarray(np.uint8(np.clip(sh[..., None] * np.array([.98, 1.0, 1.0]), 0, 255))), (40, 552), m); d.rounded_rectangle([40, 552, 779, 981], 96, outline=(60, 62, 65), width=10); d.rounded_rectangle([386, 742, 434, 778], 6, fill=(54, 60, 92)); return g
save(front_lamp(False), 'ec_fari_ant', .30); save(front_lamp(True), 'ec_fari_ant_on', .05); front_lamp(False).save('prev_fari.png')
# ------------------------------------------------------------------ signs
g = Image.new('RGB', (1024, 512), (238, 240, 238)); d = ImageDraw.Draw(g)                        # white plates: upper half 360 x 110, lower half 520 x 110 (bands: loghi.targa)
for y0, w_ in ((0, 360), (256, 520)): mx, my = 1024 / w_, 256 / 110; d.rectangle([0, y0, 1023, y0 + 255], fill=(150, 154, 156)); d.rounded_rectangle([1.2 * mx, y0 + 1.2 * my, 1023 - 1.2 * mx, y0 + 255 - 1.2 * my], 12, fill=(240, 241, 238), outline=(40, 42, 46), width=3)
save(g, 'ec_targa', .05)
save(Image.new('RGB', (64, 64), (0, 0, 0)), 'ec_testo', 1.0)
g = Image.new('RGB', (256, 512), (200, 30, 30)); d = ImageDraw.Draw(g); d.rectangle([0, 0, 255, 511], outline=(40, 40, 42), width=26); d.ellipse([60, 250, 196, 386], fill=(245, 245, 245)); d.text((128, 120), 'STOP', fill='white', font=F('arialbd.ttf', 76), anchor='mm'); save(g, 'ec_fermata', .08)
g = Image.new('RGB', (256, 512), (226, 176, 22)); d = ImageDraw.Draw(g); d.rounded_rectangle([40, 60, 216, 170], 12, fill=(24, 28, 26)); d.text((128, 115), 'OK', fill=(90, 230, 110), font=F('consolab.ttf', 70), anchor='mm'); d.rectangle([50, 260, 206, 292], fill=(10, 10, 10)); d.polygon([(128, 250), (100, 215), (156, 215)], fill=(30, 30, 30)); d.text((128, 380), 'OBLITERARE\nIL BIGLIETTO', fill=(30, 30, 30), font=F('arialbd.ttf', 30), anchor='mm', align='center'); save(g, 'ec_obliteratrice', .05)
g = Image.new('RGB', (128, 64), (206, 208, 206)); d = ImageDraw.Draw(g); d.rectangle([4, 8, 123, 55], fill=(240, 241, 238)); save(g, 'ec_plafoniera', .0); g = Image.new('RGB', (128, 64), (255, 252, 240)); save(g, 'ec_plafoniera_on', .0)
g = Image.new('RGB', (256, 160), (54, 56, 59)); g = g.resize((512, 320)); q = loghi.iveco_flat(90, (206, 209, 213)); g.paste(q, (256 - q.width // 2, 160 - q.height // 2), q); save(g, 'ec_stemma', .05)
save(Image.new('RGB', (64, 64), (250, 88, 30)), 'ec_lancetta', 1); save(Image.new('RGB', (64, 64), (40, 52, 44)), 'ec_lcd', .05); save(Image.new('RGB', (64, 64), (26, 46, 40)), 'ec_avm', .05)
for k in ('',):
    g = Image.new('RGB', (1024, 128), (9, 9, 10)); d = ImageDraw.Draw(g); [d.rectangle([x * 8 + 2, y * 8 + 2, x * 8 + 5, y * 8 + 5], fill=(26, 20, 18)) for x in range(128) for y in range(16)]; save(g, 'ec_display' + k, .03)
g = np.zeros((512, 256)); yy, xx = np.mgrid[0:512, 0:256]; dx = np.clip((np.abs(xx - 127.5) - 78) / 48, 0, 1); dy = np.clip((np.abs(yy - 255.5) - 218) / 36, 0, 1); g = np.clip(1 - np.hypot(dx, dy), 0, 1) ** 1.5 * 200; save(Image.new('RGB', (256, 512), (0, 0, 0)), 'ec_ombra', Image.fromarray(np.uint8(g)))
save(Image.new('RGB', (64, 64), (235, 232, 220)), 'ec_bianco', 1); save(Image.new('RGB', (64, 64), (104, 99, 88)), 'ec_luce', 1); save(Image.new('RGB', (64, 64), (255, 112, 20)), 'ec_ambra', 1); save(Image.new('RGB', (64, 64), (130, 235, 185)), 'ec_verde', 1); 
# sphere map for reflections: sky at the bottom of the picture, ground at the top
n = 512; yy, xx = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; h = yy + .12 * np.sin(xx * 9) * .25; sky = np.stack([np.interp(h, [-1, -.08, 0, .06, .5, 1], c) for c in ([46, 62, 74, 214, 168, 112], [46, 64, 76, 224, 196, 156], [44, 60, 70, 232, 224, 206])], -1)
cl = np.asarray(Image.fromarray(np.uint8(rng.uniform(0, 255, (14, 14)))).resize((n, n), Image.BICUBIC), float) / 255; sky += (np.clip(cl - .5, 0, 1) * 90 * (h > .1))[..., None]; Image.fromarray(np.uint8(np.clip(sky, 0, 255))).filter(ImageFilter.GaussianBlur(3)).save(T + '/ec_riflessi.bmp')
# black placeholders the engine replaces with mirror pictures are not needed on disk
# ------------------------------------------------------------------ fonts: LED 8x16 dots, LCD, plate
CH = ''.join(chr(c) for c in list(range(33, 127)) + list(range(0xC0, 0x100))) + ' °§€'
def font(name, gh, gw, draw, gap, wd=None):
    """wd: width of single characters that are not gw wide"""
    H_ = gh + 2; wd = wd or {}; W_ = sum(wd.get(c, gw) + 2 for c in CH); al = Image.new('L', (W_, H_)); out = [f'[newfont]\n{name}\n{name}.bmp\n{name}_alpha.bmp\n{gh}\n{gap}\n']; x = 0
    for c in CH: k = wd.get(c, gw); al.paste(draw(c).crop((0, 0, k, gh)), (x, 1)); out.append(f'[char]\n{c}\n{x}\n{x + k - 1}\n1\n'); x += k + 2
    al.convert('RGB').save(f'{FONTS}/{name}_alpha.bmp'); Image.new('RGB', al.size, (255, 255, 255)).save(f'{FONTS}/{name}.bmp'); open(f'{FONTS}/{name}.oft', 'w', encoding='cp1252', newline='\r\n', errors='replace').write('\n'.join(out))
def dots(c, w=8, h=16, px=4, ft='arialbd.ttf', dot=True):
    o = 8; m = Image.new('L', (w * o * 3, h * o)); f = F(ft, 13.2 * o); dd = ImageDraw.Draw(m); dd.text((w * o * 1.5, h * o * .81), c, fill=255, font=f, anchor='ms'); b = m.getbbox()
    g = Image.new('L', (w, h))
    if b:
        wd = b[2] - b[0]; tw = min((w - 1) * o, wd); g8 = m.crop((b[0], 0, b[2], h * o)).resize((max(o, round(tw / o) * o), h * o), Image.LANCZOS); q = Image.new('L', (w * o, h * o)); q.paste(g8, (int((w - 1) * o - g8.width) // (2 * o) * o, 0)); g = q.resize((w, h), Image.BOX).point(lambda v: 255 if v > 112 else 0)
    if not dot: return g.resize((w * px, h * px), Image.NEAREST)
    a = np.asarray(g) > 0; out = np.zeros((h * px, w * px), np.uint8)
    for y in range(h):
        for x in range(w):
            if a[y, x]: out[y * px:y * px + px - 1, x * px:x * px + px - 1] = 255
    return Image.fromarray(out)
font('EuroClass_LED', 64, 32, lambda c: dots(c), 0)
def lcd(c): m = Image.new('L', (32, 64)); ImageDraw.Draw(m).text((16, 48), c, fill=255, font=F('consolab.ttf', 54), anchor='ms'); return m
font('EuroClass_LCD', 64, 32, lcd, 0)
# letters of the Italian plates since 1994: one thin line of constant width, narrow, flat-sided bowls (drawn after photographs)
def arco(x0, y0, x1, y1, a, b, n=14): return [((x0 + x1) / 2 + (x1 - x0) / 2 * cos(radians(t)), (y0 + y1) / 2 + (y1 - y0) / 2 * sin(radians(t))) for t in np.linspace(a, b, n)]
_h = .30                                                                  # height of a corner arc, letter = 1 x 1
_O = arco(0, 0, 1, 2 * _h, 180, 360) + arco(0, 1 - 2 * _h, 1, 1, 0, 180); _O = _O + _O[:1]
GL = {'0': [_O], '1': [[(.12, .22), (.62, 0), (.62, 1)]], '2': [arco(0, 0, 1, .56, 190, 360 + 28) + [(0, 1), (1, 1)]], '3': [arco(0, 0, 1, .48, 200, 360 + 90) + [(.42, .48)], [(.5, .48)] + arco(0, .48, 1, 1, 270, 360 + 160)],
      '4': [[(.62, 0), (0, .74), (1, .74)], [(.72, .48), (.72, 1)]], '5': [[(.92, 0), (.12, 0), (.06, .44)] + arco(0, .37, 1, 1, 232, 360 + 155)], '6': [[(.74, 0), (.10, .50)] + arco(0, .42, 1, 1, 180, 180 - 360, 26)], '7': [[(0, 0), (1, 0), (.34, 1)]],
      '8': [arco(.06, 0, .94, .47, -90, 270, 26), arco(0, .47, 1, 1, -90, 270, 26)], '9': [[(.26, 1), (.90, .50)] + arco(0, 0, 1, .58, 0, -360, 26)],
      'A': [[(0, 1), (.5, 0), (1, 1)], [(.16, .70), (.84, .70)]], 'B': [[(0, 0), (.5, 0)] + arco(.0, 0, .94, .47, 270, 450) + [(0, .47)], [(0, .47), (.5, .47)] + arco(0, .47, 1, 1, 270, 450) + [(0, 1), (0, 0)]], 'C': [arco(0, 0, 1, 2 * _h, 340, 180) + arco(0, 1 - 2 * _h, 1, 1, 180, 20)],
      'D': [[(0, 0), (.45, 0)] + arco(0, 0, 1, 2 * _h, 280, 360) + arco(0, 1 - 2 * _h, 1, 1, 0, 80) + [(0, 1), (0, 0)]], 'E': [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, .48), (.82, .48)]], 'F': [[(1, 0), (0, 0), (0, 1)], [(0, .48), (.82, .48)]], 'G': [arco(0, 0, 1, 2 * _h, 340, 180) + arco(0, 1 - 2 * _h, 1, 1, 180, 0) + [(1, .54), (.56, .54)]],
      'H': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .48), (1, .48)]], 'J': [[(.9, 0)] + arco(0, 1 - 2 * _h, .9, 1, 0, 160)], 'K': [[(0, 0), (0, 1)], [(1, 0), (0, .60)], [(.34, .40), (1, 1)]], 'L': [[(0, 0), (0, 1), (1, 1)]], 'M': [[(0, 1), (0, 0), (.5, .60), (1, 0), (1, 1)]], 'N': [[(0, 1), (0, 0), (1, 1), (1, 0)]],
      'P': [[(0, 1), (0, 0), (.5, 0)] + arco(0, 0, 1, .54, 270, 450) + [(0, .54)]], 'R': [[(0, 1), (0, 0), (.5, 0)] + arco(0, 0, 1, .52, 270, 450) + [(0, .52)], [(.48, .52), (1, 1)]], 'S': [arco(0, 0, 1, .50, 345, 100) + arco(0, .46, 1, 1, 280, 360 + 165)], 'T': [[(0, 0), (1, 0)], [(.5, 0), (.5, 1)]],
      'V': [[(0, 0), (.5, 1), (1, 0)]], 'W': [[(0, 0), (.24, 1), (.5, .30), (.76, 1), (1, 0)]], 'X': [[(0, 0), (1, 1)], [(1, 0), (0, 1)]], 'Y': [[(0, 0), (.5, .50), (1, 0)], [(.5, .50), (.5, 1)]], 'Z': [[(0, 0), (1, 0), (0, 1), (1, 1)]]}
def plate(c, mx, my, gw, cw, ch, sp):
    """mx, my millimetres per pixel; letter cw x ch mm, line sp mm, cell gw px x 128"""
    k = 8; W8, H8 = int(gw * mx * k), int(128 * my * k); m = Image.new('L', (W8, H8)); d = ImageDraw.Draw(m); X = lambda x: (gw * mx - cw + sp) / 2 * k + x * (cw - sp) * k; Y = lambda y: (128 * my - ch + sp) / 2 * k + y * (ch - sp) * k; r = sp * k / 2
    for l in GL.get(c, []):
        p = [(X(x), Y(y)) for x, y in l]; d.line(p, fill=255, width=int(2 * r), joint='curve'); [d.ellipse([x - r, y - r, x + r, y + r], fill=255) for x, y in p]
    return m.resize((gw, 128), Image.LANCZOS)
# 7 letters and a narrow space fill 512 pixels: 256 mm in front, 426 mm behind
font('EuroClass_TargaA', 128, 68, lambda c: plate(c, 256 / 512, 84 / 128, 68, 26.5, 62.5, 6.0), 0, {' ': 36}); font('EuroClass_TargaP', 128, 68, lambda c: plate(c, 426 / 512, 84 / 128, 68, 40, 66, 8.0), 0, {' ': 36})
NW = {'M': 56, 'W': 62}
def numero(c): m = Image.new('L', (64, 64)); ImageDraw.Draw(m).text((NW.get(c, 37) / 2, 58), c, fill=255, font=F('arialbd.ttf', 64), anchor='ms'); return m
font('EuroClass_Numero', 64, 37, numero, 0, NW)
s = Image.new('RGB', (1024, 64)); fa = Image.open(FONTS + '/EuroClass_LED_alpha.bmp'); [s.paste(fa.crop((CH.index(c) * 34, 1, CH.index(c) * 34 + 32, 65)), (i * 32, 0)) for i, c in enumerate('132 CLUSONE gàè BERGAMO 98765 MX')]; s.save('prev_led.png')
