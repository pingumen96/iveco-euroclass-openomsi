"""Liveries of the EuroClass: for each one the paint of the body (4096 x 4096, 320 px/m) and the picture of the marks (4096 x 2048).
usage: liv.py <bus folder> [names...]"""
import sys
ARG = sys.argv[:]; sys.argv = [ARG[0], ARG[1], ARG[1] + '/Fonts']
from com import *
import loghi as G
import assetto
TS, K = 4096, 2; PX = I['PX'] * K; ZT = I['ZTOP']; NV = int(round(ZT * I['PX']))          # rows of one side in the atlas
mix = lambda a, b, t: tuple(int(x + (y - x) * t) for x, y in zip(a, b))
BLK = (16, 17, 19)
YS = I['YSIDE']; YCF, YSF, YCR, YSR = YS['c']
def ys_(a, z):
    """where a point of the side drawing lies on the bus: the ends of the side are squeezed to meet the round corners (yside in model.py); z without Z0"""
    if a > YCF: e = float(np.interp(z, YS['z'], YS['e'])); return YCF + (a - YCF) * (e - YCF) / (YSF - YCF)
    if a < YCR: b = float(np.interp(z, YS['z'], YS['b'])); return YCR + (a - YCR) * (YCR - b) / (YCR - YSR)
    return a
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
    """lower edge of the glass: 1.83 m, dropping at once behind the pillar to 1.50 m at the front (as warp() in model.py)"""
    t = lambda v: min(1.0, max(0.0, v)); sm = lambda v: t(v) ** 2 * (3 - 2 * t(v)); return 1.83 - .33 * (1 - (1 - t((y - 3.66) / .94)) ** 1.6) * (1 - sm((y - 5.66) / .12))
WINS = {'R': I['WINR'], 'L': I['WINL']}
def giunto(y):
    """where to draw the joint over the lockers so that it ends up where it is on the bus: level as far as the rear wheel, then sinking 3 cm to meet the top of the bumper block at the corner piece
    (the heights of this picture are those of the model before assetto.py puts them right)"""
    return 1.283 if y >= -2.16 else assetto.pre(y, 1.271 - .030 * min(1.0, max(0.0, (-3.45 - y) / 2.19)))
# the black band of the big window and of the glass above the doors, one piece from the wide pillar to the windscreen pillar: its top arches into the roof rounding
# (photo 5252 measured on the side, Iveco side drawing); side-drawing metres, so the last half metre is squeezed into the corner
TOPL = [(3.66, 2.71), (3.675, 2.77), (3.71, 2.82), (3.78, 2.85), (3.90, 2.875), (4.22, 2.91), (4.56, 2.92), (4.89, 2.895), (5.10, 2.87), (5.28, 2.845), (5.45, 2.81), (5.60, 2.77), (5.70, 2.73), (5.76, 2.68), (5.775, 2.63)]
# ribs pressed out of the lower panels: groups of three (two short ones under each handle), read on the side photos of the survey; (from, to[, rows])
_RIB = [(4.14, 4.45), (4.51, 4.83), (2.31, 2.70), (1.85, 2.24), (1.61, 1.78, (0, 2)), (1.14, 1.54), (.68, 1.07), (.115, .625), (-.125, .04, (0, 2))]
RIBS = {'R': _RIB + [(4.93, 5.12), (-.68, -.29), (-.91, -.75), (-1.363, -1.00), (-1.81, -1.43), (-2.09, -1.93), (-3.72, -3.40), (-4.38, -4.03), (-4.83, -4.42), (-5.59, -5.165)],
        'L': _RIB + [(4.945, 5.14), (-.71, -.23), (-1.17, -.80), (-1.385, -1.215, (0, 2)), (-1.80, -1.45), (-2.13, -1.86), (-3.73, -3.42), (-4.38, -4.04)]}
ZRB = (.51, .59, .67)                                                    # behind the rear wheels the ribs sit lower, level with the handles (rear three-quarter photos of the survey)
MANI = {'R': [(1.69, .977), (-.045, .965), (-5.00, .545), (-3.88, .575)], 'L': [(1.69, .977), (-.045, .965), (-1.30, .95), (-3.89, .585)]}      # black handles of the lockers and flaps
def paint(name, body, roof=None, bump=None, side=None, front=None, rear=None, top=None, alto=None, pannello=None, feritoia=True, **_):
    """alto: colour of the side above the windows and of the roof rounding, pannello: of the front panel between the corner pieces (None = body); feritoia: the engine lid has the long slot"""
    roof = roof or body; bump = bump or body; pan = pannello or body
    im = Image.new('RGB', (TS * K, TS * K), body); al = Image.new('L', im.size, 42); d = ImageDraw.Draw(im); da = ImageDraw.Draw(al); seam = mix(body, (0, 0, 0), .55 if sum(body) < 560 else .62)
    class Ch:
        def __init__(s, kind): s.k = kind
        def p(s, a, z):
            z = z - I['Z0']
            if s.k == 'R': a = ys_(a, z); return ((a + 6.1) * PX + 8 * K, (ZT - z) * PX + 4 * K)
            if s.k == 'L': a = ys_(a, z); return ((6.1 - a) * PX + 8 * K, (ZT - z) * PX + 1064 * K)
            if s.k == 'F': return ((1.28 - a) * PX + 8 * K, (ZT - z) * PX + 2128 * K)
            if s.k == 'B': return ((a + 1.28) * PX + 900 * K, (ZT - z) * PX + 2128 * K)
        def bent(s, a0, a1): return s.k in 'RL' and (max(a0, a1) > YCF or min(a0, a1) < YCR)
        def ring(s, a0, a1, z0, z1, n=24):
            L = np.linspace(0, 1, n); return [s.p(a0 + (a1 - a0) * t, z0) for t in L] + [s.p(a1, z0 + (z1 - z0) * t) for t in L] + [s.p(a1 + (a0 - a1) * t, z1) for t in L] + [s.p(a0, z1 + (z0 - z1) * t) for t in L]
        def rect(s, a0, a1, z0, z1, c, alpha=None, r=0):
            if s.bent(a0, a1):
                q = s.ring(a0, a1, z0, z1); d.polygon(q, fill=c)
                if alpha is not None: da.polygon(q, fill=alpha)
                return
            (x0, y0), (x1, y1) = s.p(a0, z1), s.p(a1, z0); q = [min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)]
            d.rounded_rectangle(q, r * PX, fill=c)
            if alpha is not None: da.rounded_rectangle(q, r * PX, fill=alpha)
        def poly(s, pts, c, alpha=None):
            q = [s.p(*p) for p in pts]; d.polygon(q, fill=c)
            if alpha is not None: da.polygon(q, fill=alpha)
        def line(s, a0, z0, a1, z1, c=None, w=.008): d.line([s.p(a0, z0), s.p(a1, z1)], fill=c or seam, width=max(1, int(w * PX)))
        def box(s, a0, a1, z0, z1, c=None, w=.008, r=.02):
            if s.bent(a0, a1): q = s.ring(a0, a1, z0, z1); d.line(q + q[:1], fill=c or seam, width=max(1, int(w * PX)), joint='curve'); return
            (x0, y0), (x1, y1) = s.p(a0, z1), s.p(a1, z0); d.rounded_rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], r * PX, outline=c or seam, width=max(1, int(w * PX)))
        def ribs(s, a0, a1, rows=(0, 1, 2), Z=(.600, .685, .770), h=.024):
            """ribs pressed out of the lower panels: a face that catches the light, a bright upper edge, a shadow under it"""
            for r_ in rows:
                z = Z[r_]; s.rect(a0 - .004, a1 + .004, z - h - .012, z - h + .004, mix(body, (0, 0, 0), .34), None, .006); s.rect(a0, a1, z - h, z + h, mix(body, (255, 255, 255), .30), None, .012); s.rect(a0 + .008, a1 - .008, z + h - .012, z + h - .003, mix(body, (255, 255, 255), .62), None, .004)
    OO = [(x, y, z + I['Z0']) for x, y, z in I['BOCCA']]                                          # outline of the windscreen surround (right half, bottom to top)
    for k in 'RL':
        c = Ch(k); alto and c.rect(-6.1, 6.1, 2.80, 3.4, alto); side and side(c, k)
        for y0, y1 in WINS[k]: c.poly([(y, sill(y) - .03) for y in np.linspace(y0 - .03, y1 + .03, 32)] + [(y1 + .03, 2.86), (y0 - .03, 2.86)], BLK, 100)      # rubber round the glass (the glass hides the rest)
        c.rect(-5.81, 3.49, 1.80, 2.86, BLK, 100, .05)                                              # black pillars between the side windows
        c.line(3.535, 1.30, 3.535, 2.97, seam, .007); c.line(3.543, 1.30, 3.543, 2.97, mix(body, (255, 255, 255), .22), .003)      # joint of the front section in the wide pillar
        c.line(-6.1, 2.865, -5.81, 2.865, seam, .010); c.line(3.49, 2.865, 5.62, 2.865, seam, .010); c.line(-2.16, 1.283, 6.1, 1.283, seam, .008); c.line(-2.16, 1.275, 5.66, 1.275, mix(body, (255, 255, 255), .22), .003)
        yg = np.linspace(-5.64, -2.16, 88)
        for ya, yb in zip(yg[:-1], yg[1:]): c.line(ya, giunto(ya), yb, giunto(yb), seam, .008); c.line(ya, giunto(ya) - .008, yb, giunto(yb) - .008, mix(body, (255, 255, 255), .22), .003)
        c.line(-3.4, .325, 6.1, .325, mix(body, (0, 0, 0), .40), .012); c.line(-6.1, .303, -3.4, .303, mix(body, (0, 0, 0), .40), .006)      # behind the rear wheels the skirt hangs lower under the same panels (assetto.py stretches its last 3 cm)
        for q_m, (y0, y1) in I['VANI'].items():
            if q_m[0] == k: c.box(y0 + .006, y1 - .006, .335, 1.272, seam, .008, .02)
        for g_ in RIBS[k]: c.ribs(*g_, **({'Z': ZRB} if g_[0] < -3 else {}))
        for m_, z_ in MANI[k]: c.rect(m_ - .088, m_ + .088, z_ - .050, z_ + .050, (20, 20, 22), None, .014); c.rect(m_ - .066, m_ + .066, z_ - .012, z_ + .020, (58, 60, 64), None, .008)
        for ax in (I['AX0'], I['AX1']): c.line(ax - .69, .33, ax - .69, giunto(ax - .69)); c.line(ax + .69, .33, ax + .69, giunto(ax + .69))
        c.box(4.47 - .092, 4.47 + .092, 1.086 - .092, 1.086 + .092, seam, .006, .092)                      # round flap of the filler, inside its bright ring
        if k == 'R':
            D = I['D2']; c.box(D[0] - .006, D[1] + .006, .31, 2.725, (14, 14, 16), .012, .03)
            c.line(I['D1'][0] - .004, .33, I['D1'][0] - .004, 1.56, (14, 14, 16), .012)                     # rear edge of the front door, up to its glass
            c.rect(4.955, 5.035, .498, .532, (16, 16, 18), None, .006)                                      # the small opening under the ribs of the front door (emergency cock)
        else:
            c.line(4.876, .33, 4.876, 1.56, (14, 14, 16), .010)                                             # rear edge of the driver's door (its front edge is the black strip with the hinges)
            c.box(-5.66, -4.43, .31, 1.15, seam, .008)                                                      # engine flap round the two grilles (its rear edge is the joint of the corner piece)
            for z0, z1 in ((.41, .675), (.79, 1.05)): c.rect(-5.565, -4.46, z0, z1, (12, 12, 13), None, .012)
            c.rect(-5.61, -5.26, 1.228, 1.588, (17, 18, 20), None, .02)                                      # frame of the small double intake on the belt
        c.line(5.66, .905, 6.1, .905, seam, .010)
        c.line(-5.64, .32, -5.64, 1.155, seam, .008); c.line(-5.64, 1.175, -5.64, 1.80, seam, .008); c.line(-6.1, 1.16, -5.64, 1.16, seam, .010)      # joint of the rear corner pieces (5.63 m behind the middle), top of the bumper block
    # front: x seen from outside, left of the picture is the bus' right. Heights and widths read on the front photo of the survey (rif/sup.py)
    c = Ch('F'); alto and c.rect(-1.3, 1.3, 2.80, 3.4, alto); pannello and c.rect(-1.046, 1.046, .907, 1.60, pannello); front and front(c)
    c.rect(-1.3, 1.3, .30, .905, bump); c.rect(-1.3, 1.3, .849, .903, mix(bump, (255, 255, 255), .10)); c.line(-1.3, .907, 1.3, .907, seam, .009); c.line(-1.3, .847, 1.3, .847, mix(bump, (255, 255, 255), .30), .005)      # the bumper, the chamfer at its top that catches the light, the joint with the panel
    for sg in (-1, 1):
        c.line(sg * 1.046, 1.53, sg * 1.046, 1.03, seam, .010); c.line(sg * 1.040, .87, sg * 1.022, .40, seam, .010)            # the joint where the corner piece begins, above and below the lamps
        c.poly([(sg * .454, 1.540), (sg * .766, 1.540), (sg * .752, 1.449), (sg * .468, 1.449)], mix(pan, (0, 0, 0), .26)); c.poly([(sg * .470, 1.449), (sg * .750, 1.449), (sg * .742, 1.470), (sg * .478, 1.470)], mix(pan, (0, 0, 0), .08))      # the two trays let into the cowl under the windscreen
        c.poly([(sg * .775, 1.540), (sg * .905, 1.540), (sg * .870, 1.462), (sg * .810, 1.462)], (22, 22, 24))                  # the notch of the wiper spindle
    c.line(-1.04, 1.352, 1.04, 1.352, mix(pan, (255, 255, 255), .28), .006); c.line(-1.04, 1.344, 1.04, 1.344, mix(pan, (0, 0, 0), .22), .005)      # the crease over the slots, where the panel starts leaning back
    c.poly([(x, z) for x, y, z in OO] + [(-x, z) for x, y, z in OO[::-1]], BLK, 110)
    for sg in (-1, 1):
        c.rect(*sorted((sg * .696, sg * 1.134)), .866, 1.037, (14, 14, 16), None, .012)                                            # under the headlamp unit
        c.rect(*sorted((sg * .780, sg * .994)), .476, .575, (16, 16, 18), None, .012)                                              # recesses in the bumper corners (fog lamps, or their covers)
    c.rect(-.19, .19, .408, .526, (20, 20, 22), None, .01); c.rect(-.268, .268, .528, .575, mix(bump, (0, 0, 0), .30), None, .012); c.rect(-.262, .262, .533, .571, mix(bump, (255, 255, 255), .08), None, .010)      # behind the plate; the pad it hangs from
    # rear, read on the straight rear photo of the survey: bumper up to 0.62 m with its joints and the small flap, black band of the lamps, ledge, engine lid from 1.20 to 1.79 m with the pad at its foot
    # and the long slot, window in its black surround, black sill of the louvres (the frame of the pod stays in the colour of the body)
    c = Ch('B'); c.rect(-1.3, 1.3, .30, .615, bump); rear and rear(c)
    c.rect(-1.152, 1.152, .618, .926, (15, 15, 17), None, .012); c.line(-1.3, .612, 1.3, .612, seam, .008); c.line(-1.3, .933, 1.3, .933, mix(body, (0, 0, 0), .30), .006)
    for x in (-1.105, -.21, .21, 1.105): c.line(x, .315, x, .605, mix(bump, (0, 0, 0), .5), .008)
    c.box(-.532, -.416, .406, .513, mix(bump, (0, 0, 0), .45), .005, .008)                                                      # small flap in the bumper
    c.line(-1.3, 1.16, 1.3, 1.16, seam, .012); c.line(-1.3, 1.172, 1.3, 1.172, mix(body, (255, 255, 255), .22), .004)          # top of the bumper block, under the lid
    c.box(-1.107, 1.107, 1.195, 1.79, seam, .010, .03); c.line(-1.09, 1.782, 1.09, 1.782, mix(body, (255, 255, 255), .22), .004)
    c.rect(-.092, .092, 1.141, 1.211, mix(body, (0, 0, 0), .28), None, .010); c.rect(-.085, .085, 1.148, 1.205, mix(body, (255, 255, 255), .08), None, .008)      # pad at the foot of the lid
    feritoia and c.rect(-.975, .975, 1.555, 1.733, (18, 18, 20), None, .012)                                                                 # behind the slot
    c.poly([(-1.125, 2.058), (1.125, 2.058), (1.045, 2.80), (-1.045, 2.80)], BLK, 105); c.rect(-1.06, 1.06, 2.795, 2.88, BLK, 105)
    c.rect(.58, .78, .30, .355, (14, 14, 16), None, .03)                                                                        # exhaust cut-out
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
        if sd in 'RL': h = h / (1 + float(assetto.dz(a, z + .06) - assetto.dz(a, z - .06)) / .12)      # the strip under the windows is taller on the bus than in this picture (assetto.py): the marks keep their shape
        X_ = I['DECX'][k]; u = float(np.interp(a, X_, np.linspace(0, x1 - x0, len(X_)))) if sd == 'B' else float(np.interp(-a, [-v for v in X_], np.linspace(0, x1 - x0, len(X_)))) if sd == 'F' else (a1 - a) * sx if sd == 'L' else (a - a0) * sx      # on the round ends the patch is spread by length along the surface
        q = G.rs(im, w * sx, h * sz); u -= {'m': q.width / 2, 'l': 0, 'r': q.width}[scrittura]; X, Y = int(round(x0 + u)), int(round(y0 + (z1 - z) * sz - q.height / 2))
        b = (max(0, x0 - X), max(0, y0 - Y), min(q.width, x1 - X), min(q.height, y1 - Y)); assert b[2] > b[0] and b[3] > b[1], (k, a, z); s.im.alpha_composite(q.crop(b), (X + b[0], Y + b[1]))
    def save(s, n): a = np.asarray(s.im).copy(); a[a[..., 3] == 0, :3] = s.body; dds(Image.fromarray(a), f'{T}/{n}.dds'); return Image.fromarray(a)
def fendinebbia(body, cover):
    """what sits in a recess of the bumper (20 x 8.5 cm): a rectangular fog lamp with a fluted lens, or the plain cover painted with the body"""
    w, h = 846, 360; v, u = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    if cover: a = np.ones((h, w, 3)) * np.array(mix(body, (0, 0, 0), .10)) * (1.04 - .10 * v[..., None]); im = Image.fromarray(np.uint8(np.clip(a, 0, 255))).convert('RGBA'); ImageDraw.Draw(im).rounded_rectangle([3, 3, w - 4, h - 4], 26, outline=mix(body, (0, 0, 0), .55) + (255,), width=9); return im
    dx, dy = (u - .58) * 2.35, v - .5; rr = np.hypot(dx, dy); sh = (62 + 92 * np.clip(rr / .8, 0, 1) - 36 * np.exp(-((rr - .3) / .08) ** 2)) * (1 + .07 * np.sin(u * w / 15 * 2 * np.pi)); sh = sh * (1 - .7 * np.exp(-(rr / .1) ** 2)) + 180 * np.exp(-((dx + .02) ** 2 + (dy + .03) ** 2) / .0012)
    im = Image.new('RGBA', (w, h), (10, 10, 11, 255)); m = Image.new('L', (w - 110, h - 80)); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 111, h - 81], 34, fill=255)
    im.paste(Image.fromarray(np.uint8(np.clip(sh[40:h - 40, 55:w - 55, None] * np.array([.97, 1.0, 1.03]), 0, 255))).convert('RGBA'), (55, 40), m); ImageDraw.Draw(im).rounded_rectangle([55, 40, w - 56, h - 41], 34, outline=(54, 56, 60, 255), width=7); return im
def marks(name, body, dec=None, prov='RM', anno='99', modello=True, nebbia=True, coperchio=None, iveco=1.095, dietro=(1, 1), dischi=True, riga='l', **_):
    """nebbia: fog lamps, or their covers (coperchio = colour of these, None = body); iveco: height of the maker's name in front; dietro: IVECO and EuroClass at the back; dischi: speed discs on the black band; riga: see euroclass() in loghi.py"""
    D = Dec(body); iv = G.iveco(300)
    for k_, sg in (('N1', 1), ('N2', -1)): fn = fendinebbia(coperchio or body, not nebbia); D.put(k_, fn if sg > 0 else fn.transpose(Image.FLIP_LEFT_RIGHT), sg * .887, .5255, w=.20, h=.085)
    D.put('F', iv, 0, iveco, w=.40); dietro[0] and D.put('B', iv, -.859, 1.962, w=.41)
    if modello: ec = G.euroclass(160, riga=riga); D.put('R', ec, 3.17, 1.728, w=.43); D.put('L', ec, 3.25, 1.729, w=.43); dietro[1] and D.put('B', G.euroclass(160), .82, 1.962, w=.30)
    if dischi: D.put('V1', G.limite(100), -.488, .762, h=.21); D.put('V2', G.limite(80), .488, .762, h=.21)
    dec and dec(D); D.put('PF', G.targa('PF', prov, anno), 0, .467, w=.36); D.put('PB', G.targa('PB', prov, anno), 0, .828, w=.52); return D.save(name)
WH = (250, 250, 250)
# ------------------------------------------------------------------ ARST (photos of 0601, 1601, 8769 ex FMS, 81797): one red bay in front of the middle door, from the skirt over the roof
AZ_A, RO = (34, 134, 216), (150, 30, 52)
BAND = {'R': (-.92, .72), 'L': (-.74, .90)}
def arst_side(c, k): c.rect(*BAND[k], .2, 3.4, RO)
def arst_dec(D):
    for k in 'RL': m = sum(BAND[k]) / 2; D.put(k, G.arst(240, WH), m, 1.60, w=1.05); D.put(k, G.text('trasporto pubblico', 'GILB____.TTF', 200, WH), m, 1.36, w=.70)
    D.put('F', G.arst(240, WH), .62, 1.12, w=.52)
# ------------------------------------------------------------------ FMS Ferrovie Meridionali Sarde: the twenty 380.12.35 of 1996-97, numbers 750-769 (755 still in this paint; 8769, already ARST's, for the tail; other FMS coaches for the mark)
FM = (18, 22, 62)
def fms_dec(D):
    for k in 'RL': D.put(k, G.fms(300, FM), 0, 1.57, w=.76)
    D.put('F', G.fms(300, FM), .80, 1.140, w=.36); D.put('B', G.fms(300, FM), -.36, 1.962, w=.34)
# ------------------------------------------------------------------ Cotral (5042 in front, 5252 on the side, 5165 at the back, 5307 for the arms of the region)
AZ_C = (24, 136, 226)
def cotral_dec(D):
    for k in 'RL': D.put(k, G.cotral(280, WH), 1.45, 1.57, w=1.12)
    D.put('F', G.cotral(280, WH), -.82, 1.122, w=.386); D.put('LG', G.cotral(280, WH), .80, 2.168, w=.42); D.put('TR', G.regione_lazio(300), -5.27, 1.60, w=.72)
    D.put('VG1', G.limite(100), -.80, 2.56, h=.236); D.put('VG2', G.limite(80), -.80, 2.28, h=.236)
# ------------------------------------------------------------------ SITA (only photos from inside found: azure with the name, approximate)
AZ_S = (40, 130, 210)
def sita_dec(D):
    for k in 'RL': D.put(k, G.sita(260), 1.30, 1.55, w=1.10)
    D.put('F', G.sita(200), .66, 1.145, w=.34); D.put('B', G.sita(200), 0, 1.33, w=.55)
# ------------------------------------------------------------------ Trentino Trasporti, extraurbano (photos of 1655-1663): red, with the front panel, the cap and the roof white
RT, BT = (162, 60, 82), (238, 238, 234)
def tt_front(c): c.rect(-1.3, 1.3, 1.565, 3.4, BT)                       # the pillars of the windscreen are white down to the panel
def tt_dec(D):
    D.put('F', G.extraurbano(160), 0, 1.402, w=.76); D.put('F', G.tt_segni(), .73, 1.125, w=.62); D.put('F', G.tt(260), -.43, 1.10, w=.40)
    for k in 'RL': D.put(k, G.tt(260), 2.76, 1.52, w=.70); D.put(k, G.extraurbano(120, WH), 4.50, 1.375, w=.46)
# ------------------------------------------------------------------ ATL Livorno (K5014 for front and side, K5059 for the tail): azure, green and blue flag, number on a white plate
AZ_L = (36, 126, 222)
def atl_dec(D):
    for k in 'RL': D.put(k, G.atl(400), 1.28, 1.565, w=.76)
    D.put('F', G.atl(300), .46, 1.150, w=.39); pl = Image.new('RGBA', (640, 240)); ImageDraw.Draw(pl).rounded_rectangle([2, 2, 637, 237], 26, fill=(246, 246, 244, 255), outline=(40, 40, 44, 255), width=8); D.put('F', pl, -.80, 1.160, w=.32, h=.12)
# ------------------------------------------------------------------ ARPA Abruzzo (photos show it later as TUA: azure, name on the sides, approximate; in front the maker's name is over the slots, as on 1059)
AZ_P = (38, 140, 228)
def arpa_dec(D):
    for k in 'RL': D.put(k, G.arpa(240), 1.50, 1.55, w=1.15)
    D.put('F', G.arpa(200, sub=False), 0, 1.115, w=.36); D.put('B', G.arpa(200), 0, 1.33, w=.70)
# name in the game, file, number (place, kind: see ec_num_* in scr.py), paint and marks
LIV = {'': ('ec', 1, 0, dict(body=(32, 132, 218), prov='RM', anno='99')),
       'ARST Sardegna': ('arst', 1, 1, dict(body=AZ_A, side=arst_side, top=lambda d, x, y: d.rectangle([x(BAND['R'][0]), y(1.3), x(BAND['R'][1]), y(-1.3)], fill=RO), dec=arst_dec, prov='CA', anno='99')),
       'FMS Ferrovie Meridionali Sarde': ('fms', 6, 2, dict(body=AZ_A, dec=fms_dec, nebbia=False, coperchio=(118, 116, 108), dietro=(1, 0), feritoia=False, prov='CA', anno='97')),
       'Cotral Lazio': ('cotral', 7, 3, dict(body=AZ_C, dec=cotral_dec, nebbia=False, dietro=(0, 0), dischi=False, feritoia=False, top=lambda d, x, y: d.rectangle([0, y(1.3), x(3.535), y(-1.3)], fill=(234, 236, 234)), prov='RM', anno='99')),      # roof white behind the cap (photos 5252, 5482, 5689)
       'SITA': ('sita', 1, 4, dict(body=AZ_S, dec=sita_dec, prov='SA', anno='00')),
       'Trentino Trasporti': ('tt', 2, 5, dict(body=RT, alto=BT, roof=BT, pannello=BT, front=tt_front, side=lambda c, k: c.rect(5.74, 6.1, 1.565, 3.4, BT), dec=tt_dec, riga='r', prov='TN', anno='00')),
       'ATL Livorno': ('atl', 3, 6, dict(body=AZ_L, dec=atl_dec, prov='LI', anno='99')),
       'ARPA Abruzzo': ('arpa', 2, 7, dict(body=AZ_P, dec=arpa_dec, iveco=1.402, prov='PE', anno='99'))}
def one(n):
    f, *_, o = LIV[n]; a, b = ('ec_livrea', 'ec_decal') if not n else (f'Livree/livrea_{f}', f'Livree/loghi_{f}'); paint(a, **o); marks(b, **o); return n or 'di serie'
if __name__ == '__main__':
    from multiprocessing import Pool
    L = [n for n in LIV if len(ARG) < 3 or LIV[n][0] in ARG[2:]]
    with Pool(min(4, len(L))) as p: [print(x, flush=True) for x in p.imap_unordered(one, L)]
    if len(ARG) < 3:
        o = ''.join(f'[item]\n{n}\nlivrea\nlivrea_{f}.dds\n\n[setvar]\nec_num_pos\n{a}\n\n[setvar]\nec_num_tipo\n{b}\n\n[setvar]\nec_feritoia_via\n{int(not o_.get("feritoia", True))}\n\n[item]\n{n}\nloghi\nloghi_{f}.dds\n\n' for n, (f, a, b, o_) in LIV.items() if n); open(f'{T}/Livree/livree_euroclass.cti', 'w', encoding='cp1252', newline='\r\n').write(o)
