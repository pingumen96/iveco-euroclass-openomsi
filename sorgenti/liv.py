"""Liveries of the EuroClass: for each one the paint of the body (4096 x 4096, 320 px/m) and the picture of the marks (4096 x 2048).
usage: liv.py <bus folder> [names...]"""
import sys
ARG = sys.argv[:]; sys.argv = [ARG[0], ARG[1], ARG[1] + '/Fonts']
from com import *
import loghi as G
TS, K = 4096, 2; PX = I['PX'] * K; ZT = I['ZTOP']; NV = int(round(ZT * I['PX']))          # rows of one side in the atlas
mix = lambda a, b, t: tuple(int(x + (y - x) * t) for x, y in zip(a, b))
BLK = (16, 17, 19)
def sporco():
    """road grime of a bus in service: tail and bumper, sides behind the wheels, speckled, with faint runs"""
    P_ = I['PX']; g = np.zeros((TS, TS)); r = np.random.default_rng(41); cl = lambda v: np.clip(v, 0, 1)
    def nub(h, w, n, m): return np.asarray(Image.fromarray(np.uint8(r.uniform(0, 255, (n, m)))).resize((w, h), Image.BICUBIC), float) / 255
    z = (ZT - np.arange(NV) / P_)[:, None]
    for k, y0 in (('R', 4), ('L', 1064)):
        y = (np.arange(TS) - 8) / P_ - 6.1; y = (y if k == 'R' else -y)[None, :]; q = np.zeros((NV, TS))
        for ax, fo, al_, ln in ((I['AX1'], .66, 1.10, 3.0), (I['AX0'], .42, .85, 1.5)):                      # spray thrown back by the wheel
            d_ = ax - .35 - y; q = np.maximum(q, fo * cl(d_ / .25) * cl(1.15 - np.maximum(d_, 0) / ln) * cl((al_ + .10 * np.maximum(d_, 0) - z) / .75) ** 1.3)
        q = np.maximum(q, .16 * cl((-4.2 - y) / 1.8) * cl((2.0 - z) / 1.2)); g[y0:y0 + NV] = q * (.55 + .75 * nub(NV, TS, 12, 46)) * (.82 + .36 * nub(NV, TS, 6, 700))
    x0, x1 = 900, 900 + int(2.56 * P_) + 16; w = x1 - x0; x = ((np.arange(w) - 0) / P_ - 1.28)[None, :]; q = .46 * cl((1.80 - z) / .75) ** .8 * (1 - .25 * np.abs(x)); q = np.maximum(q, .10 * cl((2.9 - z) / .9)); q[:] *= (.60 + .62 * nub(NV, w, 16, 14)) * (.80 + .40 * nub(NV, w, 5, 190)); g[2128:2128 + NV, x0:x1] = q
    s = nub(TS, TS, TS // 3, TS // 3); return g * (.80 + .55 * cl((s - .60) / .25))                                                                     # speckles
SPORCO = sporco()
def sill(y):
    """lower edge of the glass: 1.83 m, dropping to 1.52 m at the front (as warp() in model.py)"""
    t = lambda v: min(1.0, max(0.0, v)); sm = lambda v: t(v) ** 2 * (3 - 2 * t(v)); return 1.83 - .31 * sm((y - 3.74) / .70) * (1 - sm((y - 5.62) / .18))
WINS = {'R': I['WINR'] + [I['WPAN']], 'L': I['WINL'] + [I['WPAN'], I['WIND']]}
LOWER = {'R': [(-5.82, I['AX1'] - .66), (I['AX1'] + .66, I['D2'][0] - .04), (I['AX0'] + .66, I['D1'][0] - .04)], 'L': [(-4.70, I['AX1'] - .66), (I['AX0'] + .66, 4.86)]}   # plain lower panels with slots
def paint(name, body, roof=None, bump=None, side=None, front=None, rear=None, top=None, alto=None, **_):
    """alto: colour of the side above the windows and of the roof rounding (None = body)"""
    roof = roof or body; bump = bump or body
    im = Image.new('RGB', (TS * K, TS * K), body); al = Image.new('L', im.size, 42); d = ImageDraw.Draw(im); da = ImageDraw.Draw(al); seam = mix(body, (0, 0, 0), .55 if sum(body) < 560 else .62)
    class Ch:
        def __init__(s, kind): s.k = kind
        def p(s, a, z):
            z = z - I['Z0']
            if s.k == 'R': return ((a + 6.1) * PX + 8 * K, (ZT - z) * PX + 4 * K)
            if s.k == 'L': return ((6.1 - a) * PX + 8 * K, (ZT - z) * PX + 1064 * K)
            if s.k == 'F': return ((1.28 - a) * PX + 8 * K, (ZT - z) * PX + 2128 * K)
            if s.k == 'B': return ((a + 1.28) * PX + 900 * K, (ZT - z) * PX + 2128 * K)
        def rect(s, a0, a1, z0, z1, c, alpha=None, r=0):
            (x0, y0), (x1, y1) = s.p(a0, z1), s.p(a1, z0); q = [min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)]
            d.rounded_rectangle(q, r * PX, fill=c)
            if alpha is not None: da.rounded_rectangle(q, r * PX, fill=alpha)
        def poly(s, pts, c, alpha=None):
            q = [s.p(*p) for p in pts]; d.polygon(q, fill=c)
            if alpha is not None: da.polygon(q, fill=alpha)
        def line(s, a0, z0, a1, z1, c=None, w=.008): d.line([s.p(a0, z0), s.p(a1, z1)], fill=c or seam, width=max(1, int(w * PX)))
        def box(s, a0, a1, z0, z1, c=None, w=.008, r=.02):
            (x0, y0), (x1, y1) = s.p(a0, z1), s.p(a1, z0); d.rounded_rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], r * PX, outline=c or seam, width=max(1, int(w * PX)))
        def slots(s, a0, a1, rows=(.43, .51, .59), L=.15, P=.20):
            """rows of short horizontal air slots on the lower panels"""
            n = int((a1 - a0 - .06) // P); o = a0 + (a1 - a0 - (n * P - (P - L))) / 2
            for z in rows:
                for i in range(n): x = o + i * P; s.rect(x, x + L, z, z + .026, mix(body, (0, 0, 0), .70), None, .010); s.rect(x + .006, x + L - .006, z, z + .006, mix(body, (255, 255, 255), .25))
    OO = [(x, y, z + I['Z0']) for x, y, z in I['BOCCA']]                                          # outline of the windscreen surround (right half, bottom to top)
    for k in 'RL':
        c = Ch(k); alto and c.rect(-6.1, 6.1, 2.80, 3.4, alto); side and side(c, k)
        for y0, y1 in WINS[k]: c.poly([(y, sill(y) - .03) for y in np.linspace(y0 - .03, y1 + .03, 32)] + [(y1 + .03, 2.83), (y0 - .03, 2.83)], BLK, 100)      # rubber round the glass (the glass hides the rest)
        c.rect(-5.76, 3.68, 1.80, 2.83, BLK, 100)                                              # black pillars between the side windows
        c.line(-6.1, 2.86, 5.62, 2.86, seam, .010); c.line(-6.1, 1.283, 5.66, 1.283, seam, .008); c.line(-6.1, 1.165, 5.66, 1.165, mix(body, (255, 255, 255), .25), .004)
        c.line(-6.1, .325, 6.1, .325, mix(body, (0, 0, 0), .40), .012)
        for q_m, (y0, y1) in I['VANI'].items():
            if q_m[0] != k: continue
            c.box(y0 + .012, y1 - .012, .335, 1.135, seam, .009, .03); c.slots(y0 + .02, y1 - .02); m_ = (y0 + y1) / 2; c.rect(m_ - .07, m_ + .07, 1.00, 1.06, (26, 26, 28), None, .012); c.rect(m_ - .05, m_ + .05, 1.018, 1.042, (78, 80, 84), None, .008)
        for y0, y1 in LOWER[k]: c.slots(y0, y1)
        for ax in (I['AX0'], I['AX1']): c.line(ax - .66, .33, ax - .66, 1.165); c.line(ax + .66, .33, ax + .66, 1.165)
        if k == 'R':
            for D in (I['D1'], I['D2']): c.box(D[0] - .006, D[1] + .006, .31, 2.625, (14, 14, 16), .012, .03)
            c.rect(5.10, 5.50, .55, .80, (22, 22, 24), None, .02); c.box(4.40, 4.66, .70, .95, seam, .006)          # step light / fuel flap
        else:
            W = I['WIND']; c.box(W[0] - .06, W[1] + .04, .36, 2.70, seam, .010, .03); c.rect(4.95, 5.10, 1.16, 1.20, (26, 26, 28), None, .01)       # driver's door and its handle
            c.box(-5.75, -4.70, .66, 1.24, seam, .008)
        pts = [(y, z) for x, y, z in OO if x > .9]; c.poly([(6.1, pts[0][1])] + pts + [(6.1, pts[-1][1])], BLK, 110)      # windscreen surround wrapped round the corner
        c.line(5.66, .80, 6.1, .80, seam, .010)
    # front: x seen from outside, left of the picture is the bus' right
    c = Ch('F'); front and front(c)
    c.rect(-1.3, 1.3, .30, .80, bump); c.line(-1.3, .80, 1.3, .80, seam, .010); c.line(-1.3, .795, 1.3, .795, mix(bump, (255, 255, 255), .25), .004)
    c.poly([(x, z) for x, y, z in OO] + [(-x, z) for x, y, z in OO[::-1]], BLK, 110)
    for sg in (-1, 1):
        c.rect(*sorted((sg * .785, sg * 1.215)), .815, 1.025, (14, 14, 16), None, .02)                                             # recess of the headlamp
        c.line(sg * .975, .82, sg * .975, 1.50, seam, .008)
        c.rect(*sorted((sg * .55, sg * .72)), .345, .425, mix(bump, (0, 0, 0), .45), None, .012)                                     # towing eye covers
    c.line(-.975, 1.24, .975, 1.24, seam, .008); c.line(-.975, 1.235, .975, 1.235, mix(body, (255, 255, 255), .22), .003)
    c.rect(-.20, .20, .335, .455, (20, 20, 22), None, .01)
    # rear: black louvre band at the top, window, engine lid with its seams, lamps joined by a black band that holds the plate
    c = Ch('B'); c.rect(-1.3, 1.3, .30, .92, bump); rear and rear(c)
    c.rect(-1.3, 1.3, 2.72, 3.4, BLK, 105); c.rect(-1.10, 1.10, 1.96, 2.75, BLK, 105, .03)
    c.box(-1.07, 1.07, .97, 1.93, seam, .010, .05); c.line(-1.07, 1.925, 1.07, 1.925, mix(body, (255, 255, 255), .22), .004)
    c.rect(-.70, .70, .62, .94, (18, 18, 20), None, .02); c.line(-1.3, .94, 1.3, .94, seam, .010); c.line(-1.3, .60, 1.3, .60, seam, .010)
    for sg in (-1, 1): c.rect(*sorted((sg * .62, sg * 1.20)), .62, .94, (14, 14, 16), None, .02)
    c.rect(.60, .80, .30, .40, (14, 14, 16), None, .04)                                                                     # exhaust cut-out
    # roof
    x = lambda y: (y + 6.1) * PX + 8 * K; y = lambda a: (1.28 - a) * PX + 3200 * K
    d.rectangle([0, y(1.29), TS * K, y(-1.29)], fill=roof); top and top(d, x, y); q = [(px, py) for px, py, z in OO if z - I['Z0'] >= I['ZTETTO'] - .006]
    if len(q) > 1: q = [(q[0][0], 6.2)] + q; q = [(x(b), y(a)) for a, b in q + [(-a, b) for a, b in q[::-1]]]; d.polygon(q, fill=BLK); da.polygon(q, fill=110)
    for a in (-3.40, .50, 4.40): d.line([(x(a), y(1.3)), (x(a), y(-1.3))], fill=mix(roof, (0, 0, 0), .4), width=8)
    im = im.resize((TS, TS), Image.LANCZOS); al = al.resize((TS, TS), Image.LANCZOS)
    # road dirt rising from the skirt + faint paint variation
    A = np.asarray(im, float); g = np.zeros((TS, TS))
    for y0 in (4, 1064, 2128): v = np.arange(NV); z = ZT - v / I['PX']; g[y0:y0 + NV] = np.maximum(g[y0:y0 + NV], (np.clip((.95 - z) / .65, 0, 1) ** 1.8 * .17)[:, None])
    g = np.maximum(g, SPORCO * .98)
    bl_ = np.asarray(Image.fromarray(np.uint8(rng.uniform(0, 255, (22, 22)))).resize((TS, TS), Image.BICUBIC), float) / 255; g *= .75 + .5 * bl_; g = np.clip(g, 0, .6)[..., None]; al = Image.fromarray(np.uint8(np.asarray(al, float) * (1 - np.clip(g[..., 0] * 1.5, 0, .75))))
    A = A * (1 - g) + np.array([118, 108, 94]) * g; im = Image.fromarray(np.uint8(np.clip(A + rng.normal(0, .8, (TS, TS, 1)), 0, 255))); im.putalpha(al); dds(im, f'{T}/{name}.dds')
    return im
# ------------------------------------------------------------------ marks
class Dec:
    def __init__(s, body): s.im = Image.new('RGBA', (4096, 2048)); s.body = body
    def put(s, k, im, a, z, h=None, w=None, scrittura='m'):
        sd, a0, a1, z0, z1, x0, y0, x1, y1 = I['DEC'][k]; sx = (x1 - x0) / (a1 - a0); sz = (y1 - y0) / (z1 - z0); w = w or h * im.width / im.height; h = h or w * im.height / im.width
        q = G.rs(im, w * sx, h * sz); u = (a1 - a) * sx if sd in 'FL' else (a - a0) * sx; u -= {'m': q.width / 2, 'l': 0, 'r': q.width}[scrittura]; X, Y = int(round(x0 + u)), int(round(y0 + (z1 - z) * sz - q.height / 2))
        b = (max(0, x0 - X), max(0, y0 - Y), min(q.width, x1 - X), min(q.height, y1 - Y)); assert b[2] > b[0] and b[3] > b[1], (k, a, z); s.im.alpha_composite(q.crop(b), (X + b[0], Y + b[1]))
    def save(s, n): a = np.asarray(s.im).copy(); a[a[..., 3] == 0, :3] = s.body; dds(Image.fromarray(a), f'{T}/{n}.dds'); return Image.fromarray(a)
def marks(name, body, dec=None, prov='RM', anno='99', modello=True, **_):
    D = Dec(body); iv = G.iveco(300)
    D.put('F', iv, 0, 1.095, w=.40); D.put('B', iv, -.70, 1.80, w=.30)
    if modello: ec = G.euroclass(160); D.put('R', ec, 3.20, 1.50, w=.42); D.put('L', ec, 3.20, 1.50, w=.42); D.put('B', G.euroclass(160), .70, 1.80, w=.30)
    D.put('B', G.limite(80), -.86, 1.06, h=.17); D.put('B', G.limite(100), .86, 1.06, h=.17)
    dec and dec(D); D.put('PF', G.targa('PF', prov, anno), 0, .395, w=.36); D.put('PB', G.targa('PB', prov, anno), 0, .78, w=.52); return D.save(name)
WH = (250, 250, 250)
# ------------------------------------------------------------------ ARST (photos of 0601, 1601, 8769 ex FMS, 81797): one red bay in front of the middle door, from the skirt over the roof
AZ_A, RO = (34, 134, 216), (150, 30, 52)
BAND = {'R': (-.92, .72), 'L': (-.74, .90)}
def arst_side(c, k): c.rect(*BAND[k], .2, 3.4, RO)
def arst_dec(D):
    for k in 'RL': m = sum(BAND[k]) / 2; D.put(k, G.arst(240, WH), m, 1.60, w=1.05); D.put(k, G.text('trasporto pubblico', 'GILB____.TTF', 200, WH), m, 1.36, w=.70)
    D.put('F', G.arst(240, WH), .62, 1.10, w=.52)
# ------------------------------------------------------------------ FMS Ferrovie Meridionali Sarde (no photo of the old livery found: plain azure with the name, approximate)
def fms_dec(D):
    for k in 'RL': D.put(k, G.fms(260), 1.40, 1.56, w=1.25)
    D.put('F', G.fms(200, sub=False), .60, 1.10, w=.30); D.put('B', G.fms(200, sub=False), 0, 1.50, w=.45)
# ------------------------------------------------------------------ Cotral (photos of 5033, 5042, 5165)
AZ_C = (24, 136, 226)
def cotral_dec(D):
    for k in 'RL': D.put(k, G.cotral(260), .60 if k == 'R' else .80, 1.54, w=1.15)
    D.put('F', G.cotral(200), -.70, 1.10, w=.42); D.put('B', G.cotral(200), 0, 1.50, w=.70)
# ------------------------------------------------------------------ SITA (only photos from inside found: azure with the name, approximate)
AZ_S = (40, 130, 210)
def sita_dec(D):
    for k in 'RL': D.put(k, G.sita(260), 1.30, 1.55, w=1.10)
    D.put('F', G.sita(200), .66, 1.10, w=.36); D.put('B', G.sita(200), 0, 1.50, w=.55)
# ------------------------------------------------------------------ Trentino Trasporti, extraurbano (photos of 1655, 1659): red sides, white roof and front
RT, BT = (164, 42, 66), (238, 238, 234)
def tt_front(c):
    c.rect(-1.3, 1.3, .80, 3.4, BT)
    for i, (x0, w) in enumerate(((.98, .10), (.80, .07), (.66, .05))):                       # three red strokes on the left of the front
        c.poly([(x0, .86), (x0 - w, .86), (x0 - w + .26, 1.18 - i * .04), (x0 + .26, 1.18 - i * .04)], RT)
def tt_dec(D):
    D.put('F', G.extraurbano(160), .38, 1.35, w=.62); D.put('F', G.tt(200), -.30, .95, w=.28)
    for k in 'RL': D.put(k, G.tt(220, (250, 250, 250)), 3.20, 1.36, w=.34)
    D.put('B', G.tt(220, (250, 250, 250)), 0, 1.45, w=.40)
# ------------------------------------------------------------------ ATL Livorno (photos of K5057, K5059): azure, number on a white plate
AZ_L = (36, 126, 222)
def atl_dec(D):
    for k in 'RL': D.put(k, G.atl(240), .70, 1.55, w=.80)
    D.put('F', G.atl(200), -.66, 1.11, w=.26); D.put('B', G.atl(200), 0, 1.50, w=.40)
    pl = Image.new('RGBA', (400, 150), (246, 246, 244, 255)); ImageDraw.Draw(pl).rectangle([4, 4, 395, 145], outline=(30, 30, 32, 255), width=6); D.put('F', pl, .85, 1.125, w=.38, h=.145)
# ------------------------------------------------------------------ ARPA Abruzzo (photos show it later as TUA: azure, name on the sides, approximate)
AZ_P = (38, 140, 228)
def arpa_dec(D):
    for k in 'RL': D.put(k, G.arpa(240), 1.50, 1.55, w=1.15)
    D.put('F', G.arpa(200, sub=False), 0, 1.38, w=.36); D.put('B', G.arpa(200), 0, 1.50, w=.70)
# name in the game, file, number (place, kind: see ec_num_* in scr.py), paint and marks
LIV = {'': ('ec', 1, 0, dict(body=(32, 132, 218), prov='RM', anno='99')),
       'ARST Sardegna': ('arst', 1, 1, dict(body=AZ_A, side=arst_side, top=lambda d, x, y: d.rectangle([x(BAND['R'][0]), y(1.3), x(BAND['R'][1]), y(-1.3)], fill=RO), dec=arst_dec, prov='CA', anno='99')),
       'FMS Ferrovie Meridionali Sarde': ('fms', 1, 2, dict(body=(44, 138, 214), dec=fms_dec, prov='CA', anno='99')),
       'Cotral Lazio': ('cotral', 0, 3, dict(body=AZ_C, dec=cotral_dec, prov='RM', anno='99')),
       'SITA': ('sita', 1, 4, dict(body=AZ_S, dec=sita_dec, prov='SA', anno='00')),
       'Trentino Trasporti': ('tt', 2, 5, dict(body=RT, alto=BT, roof=BT, front=tt_front, side=lambda c, k: c.rect(5.74, 6.1, .80, 3.4, BT), dec=tt_dec, prov='TN', anno='00')),
       'ATL Livorno': ('atl', 3, 6, dict(body=AZ_L, dec=atl_dec, prov='LI', anno='99')),
       'ARPA Abruzzo': ('arpa', 2, 7, dict(body=AZ_P, dec=arpa_dec, prov='PE', anno='99'))}
def one(n):
    f, *_, o = LIV[n]; a, b = ('ec_livrea', 'ec_decal') if not n else (f'Livree/livrea_{f}', f'Livree/loghi_{f}'); paint(a, **o); marks(b, **o); return n or 'di serie'
if __name__ == '__main__':
    from multiprocessing import Pool
    L = [n for n in LIV if len(ARG) < 3 or LIV[n][0] in ARG[2:]]
    with Pool(min(4, len(L))) as p: [print(x, flush=True) for x in p.imap_unordered(one, L)]
    if len(ARG) < 3:
        o = ''.join(f'[item]\n{n}\nlivrea\nlivrea_{f}.dds\n\n[setvar]\nec_num_pos\n{a}\n\n[setvar]\nec_num_tipo\n{b}\n\n[item]\n{n}\nloghi\nloghi_{f}.dds\n\n' for n, (f, a, b, _) in LIV.items() if n); open(f'{T}/Livree/livree_euroclass.cti', 'w', encoding='cp1252', newline='\r\n').write(o)
