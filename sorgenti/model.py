"""Iveco 380 EuroClass H 12 m (linea) - model built from scratch. Writes Model/*.o3d"""
import sys, os
from geo import *
from math import hypot, floor, ceil, atan, asin, degrees
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
MS = {}
def M(name, pivot=None):
    if name not in MS: MS[name] = Mesh(name, pivot)
    return MS[name]

# ---------------------------------------------------------------- body surface
# quote dalla scheda Iveco 380.12.35 (01/1996): 12000 x 2500 x 3265, passo 6210, sbalzi 2550/3240, carreggiate 2106/1854, piano di calpestio 1118
# fiancata, fronte e retro presi dal disegno della scheda (80 px/m) e da foto di Cotral 5042, ATL K5014, ARST 81797, TUA 1061
Z0 = .02; A = lambda z: round(z - Z0, 4)
W = 1.25; YF, YR = 6.0, -6.0; AX0, AX1 = 3.45, -2.76; RA = .60; ZC = .51; ZCB = ZC - Z0; FLOOR = 1.10
DF, PF, DR, PR = .16, 4.0, .10, 4.0
D1 = (4.87, 5.705); D2 = (-1.90, -.95); DZ = (A(.30), A(2.62)); DZ2 = (A(.30), A(2.72))      # the middle door reaches higher than the front one (side photo of the survey)
ZTOP, PX = 3.30, 320                                                   # livery atlas: top of the picture, pixels per metre
def lerp(z, *kv): return np.interp(z + Z0, [k for k, _ in kv], [v for _, v in kv])
def wz0(z): return lerp(z, (.30, 1.215), (.40, 1.224), (.55, 1.236), (.75, 1.247), (.92, 1.25), (1.83, 1.25), (2.30, 1.243), (2.80, 1.205), (2.86, 1.20))     # the outline the front end was fitted with (it ends RIENT inside this)
# half width of the body: the skirt turns under (survey: 1.22 m at 0.5 m, 1.19 m at the foot of the front doors); above the belt the side leans in along a curve, 10 cm by the top of the windows
# (window posts and door edges followed up the rear three-quarter photo, posts of the front one, outline of the straight rear photo, slots of the cap: rif/punti_retro.json)
def wz(z): return lerp(z, (.30, 1.215), (.40, 1.224), (.55, 1.236), (.75, 1.247), (.92, 1.25), (1.60, 1.25), (1.83, 1.240), (2.00, 1.229), (2.30, 1.210), (2.57, 1.185), (2.80, 1.155), (2.86, 1.146))
# the front along its middle, from the survey of a real bus (rif/): bumper 3 cm proud, its top a chamfer from 0.85 to 0.905 m that is cut away under the lamps (tacca), panel leaning back a little, crease over the slots, windscreen from 1.53 to 2.84 m
def yfz(z): return lerp(z, (.40, 5.955), (.43, 5.99), (.50, 6.0), (.80, 6.0), (.847, 5.999), (.905, 5.968), (1.04, 5.968), (1.30, 5.962), (1.36, 5.958), (1.40, 5.950), (1.50, 5.94), (1.535, 5.935), (1.57, 5.925), (1.80, 5.875), (2.05, 5.82), (2.30, 5.755), (2.50, 5.70), (2.65, 5.645), (2.75, 5.595), (2.84, 5.52), (2.86, 5.49))
# the rear along its middle, from the survey of the same bus (rif/punti_retro.json: straight rear and two three-quarter photos): bumper down to 0.31 m and, with the ledge over the lamps, 1 cm proud of the engine lid;
# between them the black band of the lamps, let in 3 cm; lid, panel and window in one upright plane; the frame of the louvres of the cooling pod overhangs the window by 3.5 cm
def yrz(z): return lerp(z, (.30, -5.955), (.333, -5.995), (.36, -6.005), (1.15, -6.005), (1.17, -5.995), (2.775, -5.995), (2.80, -6.03), (2.86, -6.03))
def inc(z): return float(lerp(z, (.60, 0), (.62, .033), (.915, .033), (.93, 0)))                 # how deep the band of the lamps is let in
# the front in plan, from the survey (rif/rilievo.py: lamps, joints and door strips seen in five photos): flat across the middle 1.4 m, then a shoulder whose radius
# shrinks from 1.1 m to 0.2 m; the side is not straight either: from 5.0 m forward it bends in by RIENT up to the black strip at the front edge of the doors, where the corner piece begins
RIENT, YT0 = .085, 5.00
def rient(z): return RIENT - float(wz0(z) - wz(z))                 # how far the side bends in at the front, height by height: the pillar of the windscreen stays where the survey found it
_X1, _B1 = .72, .006; _KF = np.radians([np.degrees(atan(2 * _B1 / _X1)), 10, 25, 45, 77]); _PH = np.linspace(_KF[0], _KF[-1], 600); _RF = np.interp(_PH, _KF, [1.148, .782, .399, .196, .27]); _XL = np.linspace(0, _X1, 40)[:-1]
def _cum(f): return np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2) * (_PH[1] - _PH[0])])
_TX = np.r_[_XL, _X1 + _cum(_RF * np.cos(_PH))]; _TY = np.r_[_B1 * (_XL / _X1) ** 2, _B1 + _cum(_RF * np.sin(_PH))]; _TX /= _TX[-1]; _TY /= _TY[-1]          # the curve as measured at the belt, 0..1 across and 0..1 back
_UG = .968
def front_y(x, w, yf, d=DF, p=PF, k=None, tap=None, tondo=0, vetro=0):
    """front in plan: w = half width of the side at that height (the front ends tap inside it), d = how far back the side begins; tondo > 0: the rounder outline of the cap"""
    u = min(abs(x) / (w - (RIENT if tap is None else tap)), 1.0)
    if tondo: return yf - d * (1 - (1 - u ** tondo) ** (1 / tondo))
    t = float(np.interp(u, _TX, _TY))
    if vetro: v = min(u / _UG, 1.0); t = t * (1 - vetro) + vetro * (.93 * (.25 * v * v + .75 * v ** 6) + .07 * max(0.0, (u - _UG) / (1 - _UG)))
    return yf - d * t
HX = (.700, 1.130); HZR = (.869, 1.034)                               # headlamp unit (housing): from the axis, above ground (front photo of the survey read on the shell, rif/sup.py)
def tacca(x, z):
    """how far the chamfer of the bumper is cut back under the lamps: there the panel goes straight down to the foot of the unit"""
    zr = z + Z0
    if not .8475 < zr < .9045 or not HX[0] - .009 < abs(x) < HX[1] + .011: return 0.0
    m = min(1.0, (abs(x) - HX[0] + .009) / .009, (HX[1] + .011 - abs(x)) / .011); n_ = 5.968 if zr >= HZR[0] else 5.968 + (5.999 - 5.968) * (HZR[0] - zr) / (HZR[0] - .847)
    return m * min(0.0, n_ - float(yfz(z)))
def rear_y(x, w, yr, d=DR, p=PR, g=0.0, b=None):
    """rear in plan: flat across as far as the seam of the corner piece, d from the side; the corner piece is a shallow curve (a quarter of an ellipse, d wide and b deep) that ends in an edge where the side begins; g = depth of the band of the lamps, whose wall rises just outside the clusters"""
    t = min(1.0, max(0.0, (abs(x) - (w - d)) / d)); return yr + (d if b is None else b) * (1 - sqrt(1 - t * t)) + (g * min(1.0, max(0.0, (w - .070 - abs(x)) / .025)) if g else 0.0)
# dfz = how far back from the middle of the front the side ends (the strip of the doors), height by height
def dfz(z): return float(lerp(z, (.40, .29), (.50, .30), (.66, .28), (.88, .255), (1.05, .235), (1.30, .235), (1.45, .21), (1.535, .20), (1.60, .188), (1.80, .195), (2.00, .186), (2.20, .175), (2.40, .16), (2.60, .143), (2.86, .14)))
def gvz(z): return float(np.clip((z - A(1.50)) / .07, 0, 1))            # 0 below the windscreen, 1 at its height: there the front in plan is the glass, which reaches the pillar already 93% of the way back (edge of the rubber seen in three photos)
def pfz(z): return float(lerp(z, (.30, .11), (.45, .14), (1.57, .14), (1.83, .13), (2.30, .12), (2.86, .11)))
# rear corners (photos B, BL, BR of the survey: the edge of the body, the seams at 1.105 and the stripes that turn the corner): all but sharp at every height. The corner pieces begin at a seam
# 14.5 cm from the side and lean forward 3-4 cm before the edge; drz = where the columns of the corner begin (at the seam on the bumper block, closer to the side beside the rear window)
def drz(z): return float(lerp(z, (.30, .145), (1.15, .145), (1.17, .06), (2.86, .06)))
def arz(z): return float(lerp(z, (.30, .145), (1.15, .145), (1.17, .10), (2.86, .10)))
def brz(z): return float(lerp(z, (.30, .030), (1.15, .030), (1.17, .040), (2.86, .040)))
def prz(z): return float(lerp(z, (.30, 2.8), (2.86, 2.8)))
# the side ends where the corner begins: the last 0.6 m of the side (A-pillar, front doors) and the first 0.9 m (B-pillar) are squeezed to fit, level by level
YCF, YSF, YCR, YSR = 5.22, 5.73, -5.55, -5.93
def e_side(z): return float(yfz(z)) - dfz(z) - .004                 # where the side ends at height z
def rientro(y, e, r=RIENT): return r * min(1.0, max(0.0, (y - YT0) / (e - YT0))) ** 2 if e > YT0 + .05 else 0.0      # how far the side has bent in at y, when it ends at e
def xlato(y, z): return float(wz(z)) - rientro(y, e_side(z), rient(z))                # half width of the body at y (already squeezed), z
def yside(y, z):
    if y > YCF: e = e_side(z); return YCF + (y - YCF) * (e - YCF) / (YSF - YCF)
    if y < YCR: b = float(yrz(z)) + brz(z) + .004; return YCR + (y - YCR) * (YCR - b) / (YCR - YSR)
    return y
def smooth(t): t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)

WINL = [(-5.72, -4.77), (-4.69, -3.48), (-3.40, -2.17), (-2.09, -.73), (-.65, .80), (.88, 2.08), (2.16, 3.46)]      # left (driver's side)
WINR = [(-5.72, -4.96), (-4.88, -3.60), (-3.52, -2.26), (-2.18, -1.98), (-.87, -.66), (-.58, .68), (.76, 2.06), (2.14, 3.46)]     # right
WPAN = (3.72, 4.84); WIND = (4.93, 5.60)      # big window above the front wheel (both sides) behind a wide pillar 3.46-3.68 (Iveco drawing, photo 5252), glass of the driver's door
ZWT = A(2.80)        # top of the windscreen: under it the cap shows a band of its own (photos 5252, 5290)
ZW = (A(1.83), A(2.80)); ZH = (A(2.50), A(2.53)); ZD = (A(1.83), A(2.62)); ZT = A(2.86)
def warp(z, y): return z
xf = [W * v for v in (0, .10, .20, .30, .40, .50, .592, .60, .69, .77, .835, .875, .903, .93, .951, .968, .98, .989, .995, .9995)]; GN = 14; NCR = GN + 1; NPB = 12        # the windscreen wraps round the corners up to xf[NCR] (1.21 m), leaving a thin pillar before the side; NPB: the front paint ends at 1.10 m, the joint of the corner piece
RFL = (0, .2, .4, .6, .78, .88, .94, 1.0); RAN = [radians(a) for a in (20.2, 31.1, 45, 62, 77)]      # the first two: the wall of the band of the lamps on the bumper block
def coda(w, yr, R, g=0.0, a=None, b=None):
    """the rear of a ring from the middle to the corner: the flat part (its last column but one is the edge of the rear window), then the corner"""
    return [(x, rear_y(x, w, yr, R if a is None else a, g=g, b=b)) for x in [f * (w - R) for f in RFL] + [w - R + R * sin(t) for t in RAN]]
ys = {YSR, -5.78, -5.63, YCR, YSF, -5.0, -4.2, 4.30, 4.55, 5.00, 5.10, 5.20, 5.30, 5.40, 5.50}
VANI = {('L', 0): (-1.83, -.735), ('L', 1): (-.735, .65), ('L', 2): (.65, 2.73), ('R', 0): (-.735, .65), ('R', 1): (.65, 2.73)}; ZV = A(1.28)      # joints and handles read on the two side photos of the survey
for a, b in WINL + WINR + [WPAN, WIND, D1, D2] + list(VANI.values()): ys |= {a, b}
for ax in (AX0, AX1):
    ys |= {ax - RA, ax + RA, ax - RA * .9995, ax + RA * .9995} | {ax + RA * cos(radians(t)) for t in range(12, 180, 12)}
ys |= set(np.arange(3.80, 4.80, .10)) | {3.528, 3.542}
ys = np.array(sorted(ys)); keep = [0]
for i in range(1, len(ys)):
    if ys[i] - ys[keep[-1]] > 2e-4: keep.append(i)
ys = ys[keep]
NR, NS, NF = len(RFL) + len(RAN), len(ys), len(xf); NH = NR + NS + NF
_fz = lambda h: .30 + (h - .40) * .98 / .88                             # the level that the lift brings to height h at the front
zl = [A(v) for v in (.30, .333, .36, .411, .45, .60, .62, .66, .745, _fz(.847), _fz(.869), _fz(.905), .915, .93, _fz(1.034), 1.15, 1.17, 1.28, 1.36, 1.40, 1.50, 1.535, 1.57, 1.70, 1.83, 2.00, 2.08, 2.20, 2.38, 2.50, 2.53, 2.62, 2.72, 2.775, 2.80, 2.86)]; NZ = len(zl)      # below 1.28 m the levels are stretched between the lower edge (which rises at the ends) and the belt: these give the front its bumper, ledge and lamp band at the right heights
th = [radians(t) for t in (12, 24, 36, 48, 56, 64, 72, 79, 85, 90)]; RI, RH = .28, .215     # roof rings; width and height of the rounding along the sides
# the cap over the driver, from the side photos of the survey: a dome that climbs fast from the top of the windscreen (15 cm in the first 30 cm), is all but flat from 1.2 m back, and ends in a step down to the roof
YW = float(yfz(ZT)); PN = ((0, 0), (.04, .028), (.10, .060), (.15, .080), (.27, .137), (.37, .170), (.57, .232), (.87, .284), (1.19, .317), (1.61, .33), (1.95, .33)); PNT = .33; DCAP = .30
def pn(b): return float(np.interp(b, [p for p, _ in PN], [q for _, q in PN]))
_bg = np.linspace(0, 1.95, 1951)
def nose_b(s, d):
    """where (back from the top of the windscreen) the roof ring at fraction s of the height crosses the centre line: the cap is that high there, and higher by 1/s where the ring reaches the side, d further back"""
    if s >= .9999: return BTOP
    r = np.array([pn(b) / max(pn(b + d), 1e-9) for b in _bg]); return min(float(_bg[min(np.argmax(r >= s), len(_bg) - 1)]), BTOP)
YCUT = (3.528, 3.542); BTOP = YW - YCUT[1] - DCAP - .02              # the cap ends in a cut across the roof, over the joint in the wide pillar (photos 047, 5206, 5252, 5306)
def dome(y): return float(np.interp(y, (-5.93, -5.50, -4.10, -3.60, *YCUT), (0, .105, .105, RH, RH, PNT))) if y < YCUT[1] else pn(YW - y)      # lower where the raised tail covers it; the cap over the driver
def domei(y): return float(np.interp(y, (-4.10, -3.60, *YCUT), (.10, .186, .186, .275))) if y < YCUT[1] else .275 / PNT * pn(YW - y)      # ceiling: 1945 above the floor along the aisle (Iveco sheet), lower under the cooling unit
def archz(y):
    for ax in (AX0, AX1):
        if abs(y - ax) < RA * .9998: return ZCB + sqrt(max(0, RA ** 2 - (y - ax) ** 2))
    return zl[0] + .10 * float(np.clip((y - 4.3) / 1.43, 0, 1))      # approach angle: the lower edge is 0.40 m up at the front corner (survey); at the rear skirt and bumper stay 0.31 m from the ground
ZR0, ZF0 = A(.30), A(.40)
def lift(zq, z0): return zq if zq >= A(1.28) else z0 + (zq - zl[0]) / (A(1.28) - zl[0]) * (A(1.28) - z0)
def half(j, RI=RI, dome=dome):
    """right half outline, rear centre -> front centre, at level j"""
    if j < NZ: z = zl[j]; k = 0; zz = z; zf = lift(z, ZF0)                      # zf: the true height of this level at the front
    else: t = th[j - NZ]; k = RI * (1 - cos(t)); zz = zf = ZT; z = None
    cap_ = j >= NZ; w, r = wz(zz) - k, yrz(zz); f = (YW - nose_b(sin(t), DCAP)) if cap_ else float(yfz(zf)); wF = wz(zf) - k; out = []; sc = w / W; hz = (lambda y: z) if j < NZ else (lambda y: ZT + dome(y) * sin(t)); dF, dR, pR = (DCAP if cap_ else dfz(zf)), drz(zz), prz(zz); bR = brz(zz); e0 = e_side(zf)
    for x, y in coda(w, float(r), dR, inc(zz) if j < NZ else 0.0, arz(zz), bR): out.append((x, y, lift(z, ZR0) if j < NZ else hz(-6.0)))
    for y in ys:
        yy = float(np.clip(yside(y, zz), r + bR + .002, f - dF - .002)) if cap_ else yside(y, zf if y > YCF else z); zb = archz(y)
        zv = hz(yy) if cap_ else warp(z, y) if z >= A(1.28) else zb + (z - zl[0]) / (A(1.28) - zl[0]) * (A(1.28) - zb)
        out.append(((wz(zv) if j < NZ else w) - rientro(yy, e0, rient(zv if j < NZ else ZT)), yy, zv))
    tF = rientro(min(f - dF, e0), e0, rient(zf)); scf = (wF - tF) / W
    for x in xf[::-1]: out.append((x * scf, front_y(x * scf, wF, f, dF, tap=tF, tondo=2.4 if cap_ else 0, vetro=0 if cap_ else gvz(zf)) + (0 if cap_ else tacca(x * scf, zf)), lift(z, ZF0) if j < NZ else ZT + dome(f)))      # across the cap: a line of equal height
    return out
J = NZ + len(th)
def anello(**k):
    """full ring of points, closed at rear centre, with its normals"""
    H = np.array([half(j, **k) for j in range(J)]).transpose(1, 0, 2); G = np.concatenate([H, (H * [-1, 1, 1])[::-1][1:]]); n = len(G)          # [i, j, 3]
    di = np.gradient(G, axis=0); di[0] = di[-1] = G[1] - G[-2]; dj = np.gradient(G, axis=1); dj[:, NZ - 1] = G[:, NZ] - G[:, NZ - 2]; N = np.cross(di, dj)
    for i in range(n):                                       # arch columns: use the plain side normal
        ih = i if i < NH else n - 1 - i
        if NR <= ih < NR + NS and ys[ih - NR] < YT0 + .01: N[i, :NZ] = [(1 if i < NH else -1, 0, .02)] * NZ
    return H, G, N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
H, G, N = anello(); NI = len(G); _, GI, NN_ = anello(RI=.36, dome=domei)
def piega(G, N):
    """normals taken from one side only on the crease of the front: the middle panel and the corner piece meet in an edge, not a round"""
    dj = np.gradient(G, axis=1); dj[:, NZ - 1] = G[:, NZ] - G[:, NZ - 2]; iR = NR + NS + NF - 1 - NCR; iL = 2 * NH - 2 - iR; Nm, Ns = N.copy(), N.copy()
    for i, (c0, c1), (s0, s1) in ((iR, (iR, iR + 1), (iR - 1, iR)), (iL, (iL - 1, iL), (iL, iL + 1))):
        for Nx, (a, b) in ((Nm, (c0, c1)), (Ns, (s0, s1))):
            n_ = np.cross(G[b] - G[a], dj[i]); Nx[i, :NZ] = (n_ / np.linalg.norm(n_, axis=1, keepdims=True))[:NZ]
    return Nm, Ns
def taglio(G, N):
    """the cut at the end of the cap: on its two columns the normals come from one side only, so the roof and the cap meet the cut in sharp edges"""
    i0 = NR + int(np.searchsorted(ys, YCUT[0] - 1e-6)); i1 = i0 + 1; l0, l1 = 2 * NH - 2 - i0, 2 * NH - 2 - i1; dj = np.gradient(G, axis=1); N = N.copy()
    for i, a, b in ((i0, i0 - 1, i0), (i1, i1, i1 + 1), (l0, l0, l0 + 1), (l1, l1 - 1, l1)):
        n_ = np.cross(G[b] - G[a], dj[i]); N[i, NZ:] = (n_ / np.linalg.norm(n_, axis=1, keepdims=True))[NZ:]
    return N, i0, 2 * NH - 3 - i0
N, IC0, ICL = taglio(G, N); NMID, NCOR = N, N               # no crease: the front is round everywhere
STEP = {(i, j) for i in (IC0, ICL) for j in range(NZ - 1, J - 1)}; NST = N.copy(); NST[[IC0, IC0 + 1, ICL, ICL + 1], NZ - 1:] = (0, -1.0, 0)

# ---------------------------------------------------------------- livery atlas (metres -> uv), 4096 x 4096, 320 px/m
TS = 4096
def uv_side(p, right):
    u = ((p[..., 1] + 6.1) if right else (6.1 - p[..., 1])) * PX + 8; v = (ZTOP - p[..., 2]) * PX + (4 if right else 1064)
    return np.stack([u, v], -1) / TS
def uv_end(p, front):
    u = ((1.28 - p[..., 0]) * PX + 8) if front else ((p[..., 0] + 1.28) * PX + 900); return np.stack([u, (ZTOP - p[..., 2]) * PX + 2128], -1) / TS
def uv_roof(p): return np.stack([(p[..., 1] + 6.1) * PX + 8, (1.28 - p[..., 0]) * PX + 3200], -1) / TS
BODY, INT, BLK = 'ec_livrea.dds', 'ec_parete.dds', 'ec_nero.dds'

def zone(i):  # quad column -> section
    ih = i if i < NH - 1 else NI - 2 - i; right = i < NH - 1
    if ih < NR: return 'rear', ih, right
    if ih < NR + NS - 1: return 'side', ih - NR, right
    return 'front', NF - 1 - (ih - NR - NS + 1), right      # 0 = centre .. NF-1 = corner
def inr(a, b, R): return a >= R[0] - 1e-3 and b <= R[1] + 1e-3
VRT, VRB = .16, .05                                       # corners of the windscreen glass: big round at the top, small at the foot (photo 5042, Iveco front drawing)
XV = lambda z: xf[NCR] * (float(wz(z)) - rient(z)) / W                 # edge of the windscreen (the crease) at height z

def cell(i, j):
    """what a cell of the shell is: body / glass name / door hole / hopper bar (the windscreen and the glazing of the cab are cut along their own outlines, further down)"""
    k, n, right = zone(i)
    if j >= NZ - 1: return 'body'
    z0, z1 = zl[j], zl[j + 1]
    if k == 'side':
        y0, y1 = ys[n], ys[n + 1]
        for (q, m), R_ in VANI.items():
            if (q == 'R') == right and inr(y0, y1, R_) and inr(z0, z1, (A(.30), ZV)): return f'vano_{q}{m}'
        if right:
            for D in (D1, D2):
                if inr(y0, y1, D) and inr(z0, z1, DZ2 if D is D2 else DZ): return 'door'
        for w in (WINR if right else WINL):
            if inr(y0, y1, w) and inr(z0, z1, ZW): return 'bar' if inr(z0, z1, ZH) else 'gside'
        if y0 >= D1[1] - 1e-3: return 'nero'                    # the black strip at the front edge of the doors, from the skirt to the roof
    if k == 'rear' and n <= 5 and inr(z0, z1, (A(2.08), A(2.775))): return 'grear'
    return 'body'
C = [[cell(i, j) for j in range(J - 1)] for i in range(NI - 1)]
T_ = .055; Q = GI - NN_ * T_; Q[..., 2] = np.where(GI[..., 2] > ZT + .001, GI[..., 2] - .045, GI[..., 2]); Q[:, NZ - 1:, 1] = np.maximum(Q[:, NZ - 1:, 1], float(yrz(ZT)) + .068)      # the ceiling ends behind the back of the opening in the raised tail: it stuck out between the slats
allc = [(i, j) for i in range(NI - 1) for j in range(J - 1)]
# ---- glazing with curved outlines: the cells of the shell are cut along them. The outlines come from the survey (rif/): the windscreen in its rubber as seen from the front (x, z),
# the glazing of the cab - one black outline on each side, with the big pane, a black post and the glass of the door inside it - as seen from the side (y, z)
GOM, CORN = .046, .040                                    # width of the windscreen rubber; of the black frame round the glass of the cab
def arco(c, r, a0, a1, n=8): return [(c[0] + r * cos(radians(a)), c[1] + r * sin(radians(a))) for a in np.linspace(a0, a1, n)]
def _bocca():
    """right half of the outer edge of the windscreen rubber, from the middle of the foot to the middle of the top: 1.53 to 2.84 m, top edge 5 cm lower at the corners, corners of 22 cm above and 10 cm below"""
    zb, zt, rb, rt = A(1.528), A(2.837), .10, .22; xt = XV(zt - rt) - rt; top = lambda x: zt - .047 * (x / .88) ** 2
    return [(x, zb) for x in np.linspace(0, XV(zb + rb) - rb, 4)] + arco((XV(zb + rb) - rb, zb + rb), rb, -90, 0)[1:] + [(XV(z), z) for z in np.linspace(zb + rb, top(xt) - rt, 8)[1:-1]] + arco((xt, top(xt) - rt), rt, 0, 90, 10) + [(x, top(x)) for x in np.linspace(xt, 0, 8)[1:]]
def _bolla():
    """outline of the glazing of the cab, the same on both sides: rear edge at the wide pillar, arched top that peaks at 2.99 m well above the other windows, front edge leaning back with the pillar 4.5 cm behind the strip of the door, sill sweeping down from 1.94 m to 1.54 m"""
    sill = [(3.62, 2.00), (3.625, 1.955), (3.66, 1.915), (3.77, 1.84), (3.90, 1.765), (4.01, 1.727), (4.12, 1.69), (4.20, 1.666), (4.335, 1.627), (4.40, 1.615), (4.544, 1.59), (4.62, 1.58), (4.83, 1.56), (4.93, 1.545), (5.10, 1.54)]
    fr = lambda z: e_side(A(z)) - .045
    front = [(fr(1.58) - .06, 1.54), (fr(1.58) - .02, 1.55), (fr(1.60), 1.59)] + [(fr(z), z) for z in (1.75, 1.90, 2.05, 2.20, 2.35, 2.47)]
    top = [(5.42, 2.62), (5.37, 2.70), (5.25, 2.775), (5.10, 2.84), (4.97, 2.89), (4.80, 2.94), (4.62, 2.968), (4.40, 2.99), (4.20, 2.99), (4.06, 2.975), (3.86, 2.945), (3.70, 2.915), (3.64, 2.885), (3.62, 2.84)]
    return [(y, A(z)) for y, z in sill + front + top]
def sdist(P, poly):
    """distance of the points P [n, 2] from a closed outline, negative inside"""
    a = np.asarray(poly, float); b = np.roll(a, -1, 0); ab = b - a; ap = P[:, None, :] - a[None]; t = np.clip((ap * ab).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-18), 0, 1)
    d = np.linalg.norm(ap - t[..., None] * ab, axis=-1).min(1); x, y = P[:, :1], P[:, 1:]
    c = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < ab[:, 0] * (y - a[:, 1]) / np.where(ab[:, 1] == 0, 1e-30, ab[:, 1]) + a[:, 0]); return np.where(c.sum(1) % 2 == 1, -d, d)
_bo = _bocca(); WSCR = np.array(_bo + [(-x, z) for x, z in _bo[::-1]][1:-1]); BOL = np.array(_bolla()); YPOST = (4.83, 4.97); ZTEL = A(2.55)        # black post between the big pane and the glass of the door; header over the glass of the door
FW = [('gfront', lambda P, d: d + GOM), ('gomma', lambda P, d: d)]
_pane = lambda P, d: np.maximum(d + CORN, P[:, 0] - YPOST[0]); _dglass = lambda y0: (lambda P, d: np.maximum.reduce([d + CORN, y0 - P[:, 0], P[:, 1] - ZTEL]))
FBR = [('gside', _pane), ('nero', lambda P, d: d)]                                                     # right: big pane; the door is a hole, its leaf carries the rest
FBL = [('gside', _pane), ('gscorre', lambda P, d: np.maximum(_dglass(YPOST[1] + .02)(P, d), P[:, 0] - 5.20)), ('gside', _dglass(5.225)), ('nero', lambda P, d: d)]      # left: the driver's glass, whose rear half slides
FD = [('vetro', _dglass(YPOST[1])), ('nero', lambda P, d: d)]                                           # on the leaf of door 1
UNIT = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
def taglia(poly, k):
    """a convex polygon [(s, t, f0, f1, ...)] split where f_k = 0: the part inside, the part outside"""
    ins, out = [], []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        fa, fb = a[2 + k], b[2 + k]; (ins if fa < 0 else out).append(a)
        if (fa < 0) != (fb < 0): u = fa / (fa - fb); c = tuple(a[q] + (b[q] - a[q]) * u for q in range(len(a))); ins.append(c); out.append(c)
    return ins, out
def frammenti(c2, base, funs, passo=.05):
    """a cell (its four corners c2 on the plane of the drawing) cut by the outlines: {class: [polygons in the cell's own coordinates 0..1]}, None = what is left over.
    The cell is first divided into pieces no bigger than passo, so that a curved outline stays curved"""
    ms = max(1, int(ceil(max(np.linalg.norm(c2[1] - c2[0]), np.linalg.norm(c2[2] - c2[3])) / passo))); mt = max(1, int(ceil(max(np.linalg.norm(c2[3] - c2[0]), np.linalg.norm(c2[2] - c2[1])) / passo)))
    S_, T2 = np.meshgrid(np.linspace(0, 1, ms + 1), np.linspace(0, 1, mt + 1), indexing='ij'); P = (c2[0] * ((1 - S_) * (1 - T2))[..., None] + c2[1] * (S_ * (1 - T2))[..., None] + c2[2] * (S_ * T2)[..., None] + c2[3] * ((1 - S_) * T2)[..., None]).reshape(-1, 2)
    d = base(P); F = np.stack([f(P, d) for _, f in funs], -1).reshape(ms + 1, mt + 1, len(funs)); out = {}
    if F.min() >= 0: return {None: [UNIT]}
    for k, (cl, _) in enumerate(funs):
        if F[..., k].max() < 0 and (k == 0 or F[..., :k].min() >= 0): return {cl: [UNIT]}
    for a in range(ms):
        for b in range(mt):
            rest = [[(float(S_[i, j]), float(T2[i, j]), *map(float, F[i, j])) for i, j in ((a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1))]]
            for k, (cl, _) in enumerate(funs):
                nr = []
                for pg in rest:
                    fk = [v[2 + k] for v in pg]
                    if max(fk) < 0: out.setdefault(cl, []).append([v[:2] for v in pg]); continue
                    if min(fk) >= 0: nr.append(pg); continue
                    i_, o_ = taglia(pg, k)
                    if len(i_) >= 3: out.setdefault(cl, []).append([v[:2] for v in i_])
                    if len(o_) >= 3: nr.append(o_)
                rest = nr
            for pg in rest: out.setdefault(None, []).append([v[:2] for v in pg])
    return out
FRAG = {}; DOORF = {}; JW0 = zl.index(A(1.50))
for i, j in allc:
    k, n, right = zone(i); c = C[i][j]
    if k == 'front' and JW0 <= j < NZ - 1: base, funs, pr_ = (lambda P: sdist(P, WSCR)), FW, [0, 2]
    elif k == 'side' and ys[n + 1] > 3.55 and JW0 <= j <= NZ + 2 and c in ('body', 'door'): base, pr_ = (lambda P: sdist(P, BOL)), [1, 2]; funs = FD if c == 'door' else FBR if right else FBL
    else: continue
    fr = frammenti(np.array([G[a, b][pr_] for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]), base, funs)
    if c == 'door': DOORF[i, j] = fr; continue
    if len(fr) == 1 and next(iter(fr.values()))[0] is UNIT: C[i][j] = next(iter(fr)) or 'body'; continue
    fr['body'] = fr.pop(None, []); FRAG[i, j] = {k_: v for k_, v in fr.items() if v}; C[i][j] = 'cut'
# low window in the leaf of door 1 (to see the kerb): 4.905-5.665 m, 0.868-1.171 m above ground, round corners, in a thin black frame (side and three-quarter photos of the survey)
LOWW = (4.905, 5.665, A(.868), A(1.171))
def _rr(P, r=.03, m=0.0):
    q = np.abs(P - [(LOWW[0] + LOWW[1]) / 2, (LOWW[2] + LOWW[3]) / 2]) - [(LOWW[1] - LOWW[0]) / 2 + m - r, (LOWW[3] - LOWW[2]) / 2 + m - r]; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
FDL = [('vetro', lambda P, d: _rr(P)), ('nero', lambda P, d: _rr(P, .045, .015))]
for i, j in allc:
    k, n, right = zone(i)
    if k == 'side' and right and C[i][j] == 'door' and ys[n] > 3.0 and j < JW0 and zl[j + 1] > LOWW[2] - .15 and zl[j] < LOWW[3] + .05:
        DOORF[i, j] = frammenti(np.array([G[a, b][[1, 2]] for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]), lambda P: np.zeros(len(P)), FDL, passo=.03)
BOCCA = [(float(x), 0.0, float(z)) for x, z in _bo]              # for the paint: nothing of the livery goes inside the rubber
def pezzi(classi, cond=None):
    """the pieces of the shell that belong to the given classes: whole cells (i, j, None) and the parts of the cut ones (i, j, polygon)"""
    out = []
    for i, j in allc:
        if cond and not cond(i, j): continue
        c = C[i][j]
        if c == 'cut': out += [(i, j, pg) for cl in classi for pg in FRAG[i, j].get(cl, [])]
        elif c in classi: out.append((i, j, None))
    return out
def bil(A_, i, j, s, t): return A_[i, j] * ((1 - s) * (1 - t)) + A_[i + 1, j] * (s * (1 - t)) + A_[i + 1, j + 1] * (s * t) + A_[i, j + 1] * ((1 - s) * t)
def emit(mesh, cells, surf, nrm, uvf, mat, flip=False, uvg=None):
    """shared-vertex patch from pieces of the shell: (i, j) or (i, j, None) a whole cell, (i, j, polygon) a part of one"""
    idx = {}; P = []; Nn = []; T = []; U = []
    def vert(i, j, s, t):
        key = (round((i + s) * 8192), round((j + t) * 8192))
        if key not in idx:
            idx[key] = len(P); P.append(bil(surf, i, j, s, t)); n_ = bil(nrm, i, j, s, t); Nn.append(n_ / max(np.linalg.norm(n_), 1e-12))
            if uvg is not None: U.append(bil(uvg, i, j, s, t))
        return idx[key]
    for it in cells:
        i, j = it[:2]; q = [vert(i, j, s, t) for s, t in ((it[2] if len(it) > 2 and it[2] is not None else UNIT))]; T += [(q[0], q[a], q[a + 1]) for a in range(1, len(q) - 1)]
    if not P: return
    P = np.array(P); Nn = np.array(Nn); T = np.array(T)
    if flip: T = T[:, ::-1]; Nn = -Nn
    mesh.add(P, Nn, uvf(P) if uvg is None else np.array(U), T, mat)
def sect(i, j=0):
    k, n, r = zone(i)
    if k == 'front' and n >= NPB and not (n < NCR and A(1.535) - 1e-4 <= zl[min(j, NZ - 1)] and j < NZ - 1): return 'side', r          # the corner piece takes the paint of the side, except round the glass (black of the front)
    if k == 'rear' and n >= NR - 3: return 'side', r
    return k, r
def group(classi, cond=None):
    g = {}
    for it in pezzi(classi, cond): k, r = sect(*it[:2]); g.setdefault('roof' if it[1] >= NZ + 2 else (k + ('R' if r else 'L') if k == 'side' else k), []).append(it)
    return g
UVF = {'sideR': lambda p: uv_side(p, True), 'sideL': lambda p: uv_side(p, False), 'front': lambda p: uv_end(p, True), 'rear': lambda p: uv_end(p, False), 'roof': uv_roof}
# the ring runs rear -> right -> front: di x dj points outward
for g, c in group(('body', 'bar'), lambda i, j: (i, j) not in STEP).items(): emit(M('carrozzeria'), c, G, NMID if g == 'front' else NCOR if g.startswith('side') else N, UVF[g], BODY)
for g, c in group(('body',), lambda i, j: (i, j) in STEP).items(): emit(M('carrozzeria'), c, G, NST, UVF[g], BODY)          # the face of the cut, facing back
emit(M('carrozzeria'), pezzi(('nero',)), G, N, UVF['roof'], BLK); emit(M('carrozzeria'), pezzi(('gomma',)), G + N * .004, N, UVF['roof'], BLK)      # black frames of the cab glazing and door strips; the windscreen rubber, standing 4 mm proud
VANO = {}; NOMI_VANO = {('L', 0): 'sx_post', ('L', 1): 'sx_cen', ('L', 2): 'sx_ant', ('R', 0): 'dx_post', ('R', 1): 'dx_ant'}
for (q, m), R_ in VANI.items():                                  # door with its inner face, and the dark bay behind it (under the floor, across the bus)
    c = [(i, j) for i, j in allc if C[i][j] == f'vano_{q}{m}']; n_ = 'sportello_' + NOMI_VANO[q, m]; emit(M(n_), c, G, N, UVF['side' + q], BODY); emit(M(n_), c, G - N * .022, N, lambda p: p[..., 1:] * 2, 'ec_grigio.dds', flip=True); sx = 1 if q == 'R' else -1; x_ = sx * float(wz(ZV)); VANO[n_] = (x_, sum(R_) / 2, ZV)
    xa, xb, ya, yb, za, zb_ = sorted((sx * .02, sx * 1.235)) + list(R_) + [A(.33), A(1.13)]
    for P_ in (((xa, ya, za), (xb, ya, za), (xb, yb, za), (xa, yb, za)), ((xa, yb, zb_), (xb, yb, zb_), (xb, ya, zb_), (xa, ya, zb_)), ((xa, ya, za), (xa, ya, zb_), (xb, ya, zb_), (xb, ya, za)), ((xa, yb, za), (xb, yb, za), (xb, yb, zb_), (xa, yb, zb_)), *([((xa, ya, za), (xa, yb, za), (xa, yb, zb_), (xa, ya, zb_))] if sx > 0 else [((xb, yb, za), (xb, ya, za), (xb, ya, zb_), (xb, yb, zb_))])): M('vani').quad(*P_, 'ec_montante.dds', two=True)
    for yv in (R_[0] + .30, R_[1] - .30): M('vani').box((xa, yv - .012, za), (xb, yv + .012, za + .008), 'ec_grigio.dds', skip='-z')
    M('vani').quad((sx * 1.232, ya, zb_), (sx * 1.232, yb, zb_), (sx * 1.232, yb, ZV), (sx * 1.232, ya, ZV), 'ec_montante.dds', two=True)          # the rail between the bay and the belt, seen when the door is up
iw = lambda p: np.stack([p[..., 1] + p[..., 0], 1 - p[..., 2]], -1); ic = lambda p: np.stack([p[..., 1], p[..., 0]], -1)
_wall = lambda i, j: .90 < zl[min(j, NZ - 1)] < ZT - .001; _nf = lambda i, j: zone(i)[0] != 'front'
emit(M('interno'), pezzi(('body',), lambda i, j: _wall(i, j) and _nf(i, j) and zl[j] < A(1.80)), Q, N, iw, INT, flip=True)
emit(M('interno'), pezzi(('body', 'bar'), lambda i, j: _wall(i, j) and _nf(i, j) and (zl[j] >= A(1.80) or C[i][j] == 'bar')), Q, N, iw, 'ec_montante.dds', flip=True)
emit(M('interno'), pezzi(('body', 'gomma', 'nero'), lambda i, j: _wall(i, j) and not _nf(i, j)) + pezzi(('nero',), _nf), Q, N, iw, BLK, flip=True)
NC_ = N.copy(); _h = N[:, NZ - 1] * [1, 1, 0]; _h = _h / np.maximum(np.linalg.norm(_h, axis=1, keepdims=True), 1e-9)      # normals of the lining turn evenly towards the ceiling and always look down: those of the shell caught the sun in bright slivers along the arch
for j_ in range(NZ - 1, NC_.shape[1]): t_ = .75 + (j_ - NZ + 1) / (NC_.shape[1] - NZ) * (pi / 2 - .75); NC_[:, j_] = _h * cos(t_) + np.array([0, 0, 1.0]) * sin(t_)
emit(M('interno'), pezzi(('body',), lambda i, j: j >= NZ - 1), Q, NC_, ic, 'ec_soffitto.dds', flip=True); emit(M('interno'), pezzi(('nero', 'gomma', 'bar'), lambda i, j: j >= NZ - 1), Q, NC_, iw, BLK, flip=True)      # the black band of the front section arches into the rounding: the lining goes on behind it
gin = G - N * .006; pg = lambda p: np.stack([(1.30 - p[..., 0]) / 2.60, (A(2.95) - p[..., 2]) / 1.44], -1); pl = lambda p: np.stack([p[..., 1] * .4 + p[..., 0] * .4, 1 - p[..., 2] * .4], -1)
_d = np.linalg.norm(np.diff(G[:, :, :2], axis=0), axis=2); SA = np.vstack([np.zeros((1, J)), np.cumsum(_d, axis=0)]); SA -= SA[NH - 1]; SEV = -SA[NR + NS + NF - 2 - GN]
UVW = np.stack([.5 + SA / (2 * SEV[None, :]), (ZWT - G[..., 2]) / (ZWT - A(1.57))], -1)
for g, mname in (('gside', 'vetri'), ('gscorre', 'finestrino'), ('gfront', 'parabrezza'), ('grear', 'vetri')):
    c = pezzi((g,)); fr_ = g == 'gfront'
    tx = 'ec_vetro_ant.dds' if fr_ else 'ec_vetro.dds'
    off_ = .014 if g == 'gscorre' else 0; emit(M(mname + '_est'), c, gin - N * off_, N, pl, tx, uvg=UVW if fr_ else None); emit(M(mname + '_int'), c, G - N * (.012 + off_), N, pl, 'ec_vetro_ant_int.dds' if fr_ else 'ec_vetro_int.dds', flip=True, uvg=UVW if fr_ else None)
# rain: a film on each side of the bus, both faces of the glass in one mesh (the scripts fade it in, the game draws its own drops on it)
FILM = lambda p: np.stack([p[..., 1] + p[..., 0], 2 - p[..., 2]], -1)
for nm, cl_, te_ in (('pioggia_ant', 'gfront', None), ('pioggia_fin', 'gscorre', None), ('pioggia_post', 'grear', None), ('pioggia_sx', 'gside', lambda i, j: not zone(i)[2]), ('pioggia_dx', 'gside', lambda i, j: zone(i)[2])):
    c = pezzi((cl_,), te_); off_ = .014 if nm == 'pioggia_fin' else 0; t_ = 'ec_pioggia.dds'
    emit(M(nm), c, G - N * (off_ - (.004 if off_ else .003)), N, FILM, t_); emit(M(nm), c, G - N * (.016 + off_), N, FILM, t_, flip=True)
# reveals between outer and inner skins, all round every opening (whole cells and cut ones alike)
SOLIDI = ('body', 'bar', 'nero', 'gomma')
def dentro(pg, s, t):
    sg = 0
    for (x0, y0), (x1, y1) in zip(pg, pg[1:] + pg[:1]):
        c = (x1 - x0) * (t - y0) - (y1 - y0) * (s - x0)
        if abs(c) < 1e-12: continue
        if sg and (c > 0) != (sg > 0): return False
        sg = 1 if c > 0 else -1
    return True
def classe(u, v):
    """what the shell is at a point given in cells (column, level)"""
    if v < 0 or v >= J - 1: return None
    i = int(floor(u)) % (NI - 1); j = int(floor(v)); c = C[i][j]
    if c != 'cut': return c
    for cl, pgs in FRAG[i, j].items():
        for pg_ in pgs:
            if dentro(pg_, u - floor(u), v - j): return cl
    return 'body'
for i, j in allc:
    c = C[i][j]
    for cl, pgs in (FRAG[i, j].items() if c == 'cut' else ((c, [UNIT]),)):
        if cl in SOLIDI: continue
        for pg_ in pgs:
            for p_, q_ in zip(pg_, pg_[1:] + pg_[:1]):
                dx, dy = q_[0] - p_[0], q_[1] - p_[1]; L = hypot(dx, dy)
                if L < 1e-7: continue
                v = j + (p_[1] + q_[1]) / 2 - dx / L * 2e-3
                if v < 0 or classe(i + (p_[0] + q_[0]) / 2 + dy / L * 2e-3, v) == cl: continue
                M('interno').quad(bil(G, i, j, *q_), bil(G, i, j, *p_), bil(Q, i, j, *p_), bil(Q, i, j, *q_), BLK)
# roof cap and ceiling cap
YBOT = (2.10, -1.60); top, topi = H[:, -1], Q[:NH, -1]
def cap(T0, crown):
    """closes the roof between the two edges; extra rows and columns at the hatches. Returns points and the mask of open cells"""
    T = [T0[0]]
    for a, b in zip(T0, T0[1:]):
        T += [a + (b - a) * (v - a[1]) / (b[1] - a[1]) for v in sorted(y + d for y in YBOT for d in (-.30, .30)) if a[1] + 1e-3 < v < b[1] - 1e-3]; T.append(b)
    T = np.array(T); s = np.array(sorted([-1, -.9, -.75, -.6, -.2, 0, .2, .6, .75, .9, 1] + [-.36 / T[len(T) // 2, 0], .36 / T[len(T) // 2, 0]])); P = np.zeros((len(T), len(s), 3)); x = T[:, :1]
    P[..., 0] = x * s; P[..., 1] = T[:, 1:2]; P[..., 2] = T[:, 2:3] + crown * (x / .95) ** 2 * (1 - s ** 2); my = (P[1:, 0, 1] + P[:-1, 0, 1]) / 2; mx = np.abs(P[len(T) // 2, 1:, 0] + P[len(T) // 2, :-1, 0]) / 2
    return P, np.any([np.abs(my - y) < .30 for y in YBOT], axis=0)[:, None] & (mx < .36)[None]
def capgrid(mesh, P, aperto, mat, UV, Nn, flip=False):
    n, m = P.shape[:2]; J_ = np.arange(n * m).reshape(n, m); k = ~aperto; a, b, c, d = J_[:-1, :-1][k], J_[1:, :-1][k], J_[1:, 1:][k], J_[:-1, 1:][k]; T = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); mesh.add(P, -Nn if flip else Nn, UV, T[:, ::-1] if flip else T, mat)
def sul_guscio(x, z):
    """point and normal of the outer shell (as built, between its rings) at x, z on the front middle panel"""
    j = min(max(int(np.searchsorted(zl, z)) - 1, 0), NZ - 2); u = (z - zl[j]) / (zl[j + 1] - zl[j]); a, b = NR + NS, NH; out = []
    for jj in (j, j + 1):
        X = H[a:b, jj, 0][::-1]; out.append([np.interp(abs(x), X, H[a:b, jj, k][::-1]) for k in (1, 2)] + [np.interp(abs(x), X, NMID[a:b, jj, k][::-1]) for k in range(3)])
    q = np.array(out[0]) * (1 - u) + np.array(out[1]) * u; n_ = q[2:] * [np.sign(x) or 1, 1, 1]; return np.array([x, q[0], q[1]]), n_ / np.linalg.norm(n_)
P, ap = cap(top, .02); k0 = int(np.argmin(np.abs(P[:, 0, 1] - YCUT[0]))); ap2 = ap.copy(); ap2[k0] = True; capgrid(M('carrozzeria'), P, ap2, BODY, uv_roof(P), -(np.broadcast_to(np.array([0, 0, 1.0]), P.shape) + P * [.12, 0, 0]), True)
Ps = P[k0:k0 + 2]; capgrid(M('carrozzeria'), Ps, np.zeros((1, Ps.shape[1] - 1), bool), BODY, uv_roof(Ps), np.broadcast_to(np.array([0, 1.0, 0]), Ps.shape), True)
P, ap = cap(topi, .0); capgrid(M('interno'), P, ap, 'ec_soffitto.dds', ic(P), np.broadcast_to(np.array([0, 0, -1.0]), P.shape))

# ---------------------------------------------------------------- helpers on the surface
def S(side, a, z, off=0.0):
    """point + normal: side 'F'/'B' a=x, 'R'/'L' a=y"""
    w, yf, yr = wz(z), yfz(z), yrz(z)
    if side in 'FB':
        f = (lambda x: front_y(x, w, yf, dfz(z), pfz(z), tap=rient(z), vetro=gvz(z)) + tacca(x, z)) if side == 'F' else (lambda x: rear_y(x, w, yr, arz(z), g=inc(z), b=brz(z)))
        wl = w - (rient(z) + 1e-4 if side == 'F' else 1e-4); e = 1e-3; t = (f(min(a + e, wl)) - f(max(a - e, -wl))) / (min(a + e, wl) - max(a - e, -wl)); g = 1 if side == 'F' else -1
        n = np.array([-t * g, g, 0.0]); n /= np.linalg.norm(n); p = np.array([a, f(a), z])
    else:
        yy = yside(a, z); e = e_side(z); sg = 1.0 if side == 'R' else -1.0; sl = 2 * rient(z) * (yy - YT0) / (e - YT0) ** 2 if YT0 < yy and e > YT0 + .05 else 0.0
        n = np.array([sg, sg * 0 + sl, 0]); n /= np.linalg.norm(n); p = np.array([sg * xlato(yy, z), yy, z])
    return p + n * off, n
def patch(mesh, side, a0, a1, z0, z1, off, mat, uv=None, n=8, m=2, edge=True, zmin=None):
    """curved sticker; u runs left->right as seen from outside. zmin: below it the sticker hangs straight down (a plate under the turn of the bumper)"""
    if side in 'FL': a0, a1 = a1, a0
    P = np.zeros((n + 1, m + 1, 3)); Nn = np.zeros_like(P); al = np.linspace(a0, a1, n + 1)
    if side in 'FB':
        fa = np.linspace(a0, a1, 400); q = np.array([S(side, a, (z0 + z1) / 2)[0][:2] for a in fa]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; al = np.interp(np.linspace(0, L[-1], n + 1), L, fa)
    for i, a in enumerate(al):
        for j, z in enumerate(np.linspace(z0, z1, m + 1)): P[i, j], Nn[i, j] = S(side, a, z if zmin is None else max(z, zmin), off); P[i, j, 2] = z
    u0, v0, u1, v1 = uv or (0, 0, 1, 1)
    UV = np.stack(np.meshgrid(np.linspace(u0, u1, n + 1), np.linspace(v1, v0, m + 1), indexing='ij'), -1)
    mesh.grid(P, mat, UV, Nn); patch.al = al
    if edge and off > .004:
        for Ae, B in ((P[:, 0], 1), (P[:, -1], -1)):
            b = Ae - Nn[:, 0] * off
            for i in range(n): q = (Ae[i], b[i], b[i + 1], Ae[i + 1]); mesh.quad(*(q if B > 0 else q[::-1]), BLK)
        for A_, Nk, B in ((P[0], Nn[0], 1), (P[-1], Nn[-1], -1)):
            b = A_ - Nk * off
            for j in range(m): q = (b[j], A_[j], A_[j + 1], b[j + 1]); mesh.quad(*(q if B < 0 else q[::-1])[::-1], BLK)
# ---------------------------------------------------------------- exterior details
ext = M('esterni')
# headlamps: rectangular unit in the panel above the bumper (lamp inside, indicator outside), fog lamp recesses in the bumper, rear clusters 3 x 2 at the bumper
# read on the front photo of the survey (rif/sup.py): housing .700-1.130 m from the axis and .869-1.034 m above ground, lens of the lamp .715-.953, of the indicator .964-1.112; fog lamps .787-.987 x .483-.568
HZ = (A(HZR[0]), A(HZR[1])); RX = (.685, 1.147); RZ = (A(.630), A(.898)); FGX = (.787, .987); FGZ = (A(.483), A(.568)); LZ = (.882, 1.026)
_fa = np.linspace(*HX, 600); _q = np.array([S('F', a, (HZ[0] + HZ[1]) / 2)[0][:2] for a in _fa]); _L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_q, axis=0), axis=1))]; LH = float(_L[-1]); SX = lambda x: float(np.interp(x, _fa, _L))
FARO = dict(L=LH, H=HZ[1] - HZ[0], z1=HZ[1] + Z0, lz0=LZ[0], lz1=LZ[1], **{k: SX(x) for k, x in dict(pan=HX[0], l0=.715, l1=.953, i0=.964, i1=1.112).items()})
FRONTI = {1: [(4.68, A(.465)), (1.72, A(.445)), (-.01, A(.445)), (-1.99, A(.445)), (-5.02, A(.350))], -1: [(4.69, A(.465)), (1.655, A(.445)), (-.07, A(.445)), (-1.98, A(.445)), (-4.99, A(.355))]}        # amber side marker lamps, low on the skirt (side photos of the survey)
def HL(sx, x0, x1, z0, z1, mesh, off=.010, tex='ec_fari_ant_on.dds', n=10, edge=False):
    """piece of the headlamp unit between two distances from the axis; the picture is drawn in metres along the surface"""
    u0, u1 = SX(x0) / LH, SX(x1) / LH; v0, v1 = (HZ[1] - A(z1)) / (HZ[1] - HZ[0]) / 2, (HZ[1] - A(z0)) / (HZ[1] - HZ[0]) / 2
    patch(M(mesh), 'F', *sorted((sx * x0, sx * x1)), A(z0), A(z1), off, tex, (u0, v0, u1, v1) if sx < 0 else (u1, v0, u0, v1), n=n, edge=edge)
MX, MXZ = {1: (4.69, A(1.143)), -1: (4.69, A(1.150))}, .065        # side repeaters, just behind the front doors; the round flap beside them (4.47, 1.086) has a bright ring
for sx in (-1, 1):
    HL(sx, *HX, *HZR, 'esterni', .008, 'ec_fari_ant.dds', 24, True)
    for a, b, za, zb in ((HX[0], HX[1], HZR[0], LZ[0] - .002), (HX[0], HX[1], LZ[1] + .002, HZR[1]), (HX[0], .713, LZ[0] - .002, LZ[1] + .002), (1.114, HX[1], LZ[0] - .002, LZ[1] + .002), (.955, .962, LZ[0] - .002, LZ[1] + .002), (.688, HX[0], .952, 1.018)):      # black housing standing 1.2 cm proud, the lenses just inside it; a lug on its inner side
        patch(ext, 'F', *sorted((sx * a, sx * b)), A(za), A(zb), .012, 'ec_plastica_nera.dds', n=max(2, int((b - a) / .025)), m=1)
    patch(ext, 'B', *sorted((sx * RX[0], sx * RX[1])), *RZ, .010, 'ec_fari.dds', (.75, .5, .5, 1) if sx < 0 else (.75, .5, 1.0, 1), n=10)
    for y, z in FRONTI[sx]: patch(ext, 'R' if sx > 0 else 'L', y - .055, y + .055, z - .018, z + .018, .016, 'ec_fari.dds', (.76, .01, .99, .09), n=1, m=1)
    ext.tube([S('R' if sx > 0 else 'L', 4.47 + .098 * cos(a), A(1.086) + .098 * sin(a), .004)[0] for a in np.linspace(0, 2 * pi, 25)], .005, 'ec_cerchio.dds', 5)
    y, z = MX[sx]; patch(ext, 'R' if sx > 0 else 'L', y - MXZ, y + MXZ, z - .022, z + .022, .022, 'ec_fari.dds', (.76, .01, .99, .09), n=1, m=1)
def RL(sx, c0, c1, r0, r1, mesh):
    """lit cells of a rear cluster: columns c0..c1 of 3 from the inside, rows r0..r1 of 2 from the bottom"""
    xa, xb = RX[0] + (RX[1] - RX[0]) * c0 / 3, RX[0] + (RX[1] - RX[0]) * c1 / 3; za, zb = RZ[0] + (RZ[1] - RZ[0]) * r0 / 2, RZ[0] + (RZ[1] - RZ[0]) * r1 / 2
    b_ = .5 if sx < 0 else .75; ua, ub = b_ + .25 * c0 / 3, b_ + .25 * c1 / 3; va, vb = 1 - .5 * r1 / 2, 1 - .5 * r0 / 2
    patch(M(mesh), 'B', *sorted((sx * xa, sx * xb)), za, zb, .013, 'ec_fari_on.dds', (ub, va, ua, vb) if sx < 0 else (ua, va, ub, vb), n=4, edge=False)
for sx, q in ((-1, 'sx'), (1, 'dx')):
    HL(sx, .715, .953, *LZ, 'luce_anabb'); HL(sx, .715, .830, *LZ, 'luce_fern', .012); HL(sx, .860, .945, LZ[0] + .003, LZ[0] + .030, 'luce_pos', .013, n=3); HL(sx, .964, 1.112, *LZ, 'luce_freccia_' + q, n=6)
    RL(sx, 2, 3, 1, 2, 'luce_freccia_' + q); RL(sx, 1, 2, 1, 2, 'luce_stop'); RL(sx, 0, 1, 1, 2, 'luce_retro')       # upper row from outside: amber, brake, white reversing lamp (rear photo of the survey)
    RL(sx, 2, 3, 0, 1, 'luce_pos'); RL(sx, 0, 1, 0, 1, 'luce_pos'); RL(sx, 1, 2, 0, 1, 'luce_nebbia')                 # lower row: tail, fog, tail
    for y, z in FRONTI[sx]: patch(M('luce_pos'), 'R' if sx > 0 else 'L', y - .055, y + .055, z - .018, z + .018, .019, 'ec_fari_on.dds', (.76, .01, .99, .09), n=1, m=1, edge=False)
    y, z = MX[sx]; patch(M('luce_freccia_' + q), 'R' if sx > 0 else 'L', y - MXZ, y + MXZ, z - .022, z + .022, .025, 'ec_fari_on.dds', (.76, .01, .99, .09), n=1, m=1, edge=False)
# driver's door (left): its handle, and the two hinge blocks on the black strip at its front edge
x_ = -xlato(5.02, A(1.28)); ext.box((x_ - .026, 4.935, A(1.262)), (x_ + .004, 5.104, A(1.296)), 'ec_plastica_nera.dds')
for z0, z1 in ((.60, .72), (1.44, 1.53)): patch(ext, 'L', 5.645, 5.728, A(z0), A(z1), .032, 'ec_plastica_nera.dds', n=2, m=1)
# roof marker lamps over the windscreen
_rp = np.concatenate([G[:, NZ - 1:].reshape(-1, 3), cap(top, .02)[0].reshape(-1, 3)]); roofz = lambda x, y: float(_rp[np.hypot(_rp[:, 0] - x, _rp[:, 1] - y).argsort()[:3], 2].mean())
for x in (-1.02, 1.02):                                                  # on the corners of the cap, 1.02 m from the axis (survey): a wedge with a clear lens looking forward (K5014, 5042, 1655)
    a_, b_, c_ = 5.312, 5.262, 5.165; za_, zb_, zc_ = roofz(x, a_), roofz(x, b_), roofz(x, c_); l_, r_ = x - .026, x + .026; WL_ = ((.515, .27), (.575, .27), (.575, .47), (.515, .47)); t_ = za_ + .060
    ext.quad((r_, a_, za_ - .01), (l_, a_, za_ - .01), (l_ + .002, a_ - .012, t_), (r_ - .002, a_ - .012, t_), 'ec_fari.dds', uv=WL_); M('luce_pos').quad((r_, a_ + .002, za_ - .01), (l_, a_ + .002, za_ - .01), (l_ + .002, a_ - .010, t_), (r_ - .002, a_ - .010, t_), 'ec_fari_on.dds', uv=WL_)
    for x_, y_ in ((l_, 1), (r_, -1)):                                   # flanks: lens in front, black behind
        q = [(x_, a_, za_ - .01), (x_, b_, zb_ - .02), (x_, b_, t_ + .004), (x_, a_ - .012, t_)]; ext.quad(*(q[::-1] if y_ < 0 else q), 'ec_fari.dds', uv=WL_, two=True); q = [(x_, b_, zb_ - .02), (x_, c_, zc_ - .02), (x_, c_, zc_ + .004), (x_, b_, t_ + .004)]; ext.quad(*(q[::-1] if y_ < 0 else q), BLK, two=True)
    ext.quad((r_, a_ - .012, t_), (l_, a_ - .012, t_), (l_, b_, t_ + .004), (r_, b_, t_ + .004), 'ec_fari.dds', uv=WL_, two=True); ext.quad((r_, b_, t_ + .004), (l_, b_, t_ + .004), (l_, c_, zc_ + .004), (r_, c_, zc_ + .004), BLK, two=True)
    ext.box((x - .032, a_ - .004, za_ - .03), (x + .032, a_ + .006, za_ + .004), BLK)
_cg = G[:, NZ - 1:].reshape(-1, 3); _cn = N[:, NZ - 1:].reshape(-1, 3)
for sx in (-1, 1):                                                       # three small slots on each flank of the cap
    for y in (3.66, 3.775, 3.89):
        k = np.hypot(_cg[:, 0] - sx * 1.135, _cg[:, 1] - y).argsort()[:3]; p = np.array([sx * 1.135, y, _cg[k, 2].mean()]); n_ = _cn[k].mean(0); n_ /= np.linalg.norm(n_); tu = np.cross(n_, (0, 1, 0)); tu /= np.linalg.norm(tu); p = p + n_ * .004
        q = [p + (0, a, 0) + tu * b for a, b in ((-.034, -.013), (.034, -.013), (.034, .013), (-.034, .013))]; ext.quad(*(q if sx < 0 else q[::-1]), BLK, two=True)
# plates: 360 x 110 mm in front (low on the bumper), 520 x 110 mm behind between the lamps; the coloured bands sit in the picture of the marks
for sd, k, hw, tw in (('F', A(.467), .180, .128), ('B', A(.828), .260, .213)):
    zm = A(.505) if sd == 'F' else None                          # the front plate hangs from the pad on the bumper, flat, in front of the turn-under
    patch(ext, sd, -hw - .006, hw + .006, k - .061, k + .061, .006, BLK, n=4, zmin=zm); u = (0, .0, 1, .5) if sd == 'F' else (0, .5, 1, 1)
    patch(M('targa' if sd == 'F' else 'targa_post'), sd, -hw, hw, k - .055, k + .055, .010, 'ec_targa.dds', u, n=4, edge=False, zmin=zm)
    patch(M('targa_txt_' + sd.lower()), sd, -tw, tw, k - .042, k + .042, .013, 'ec_testo.dds', n=4, edge=False, zmin=zm)
# marks: one picture per livery (4096 x 2048), drawn in metres on these areas
DEC = {'F': ('F', -1.15, 1.15, .860, 1.560, 0, 0, 2000, 609, .0035, 24, 16), 'B': ('B', -1.10, 1.10, 1.21, 2.06, 2060, 0, 3968, 657, .004, 12, 3),
       'R': ('R', -.95, 4.80, 1.29, 1.83, 0, 870, 4050, 1275, .004, 23, 27), 'L': ('L', -.95, 4.80, 1.29, 1.83, 0, 1285, 4050, 1690, .004, 23, 27),
       'TR': ('R', -5.80, -.97, 1.29, 1.83, 0, 1700, 2020, 1910, .004, 20, 27), 'TL': ('L', -5.80, -.97, 1.29, 1.83, 2040, 1700, 4060, 1910, .004, 20, 27),      # in rows of 2 cm: the side starts leaning in at 1.60 m and the marks must lie on it
       'PF': ('F', -.180, .180, .412, .522, 0, 1922, 392, 2042, .0115, 4, 2), 'PB': ('B', -.260, .260, .773, .883, 420, 1922, 987, 2042, .0115, 4, 2),
       'N1': ('F', FGX[0], FGX[1], .483, .568, 1010, 1922, 1292, 2042, .005, 8, 2), 'N2': ('F', -FGX[1], -FGX[0], .483, .568, 1300, 1922, 1582, 2042, .005, 8, 2),
       'V1': ('B', -.593, -.383, .657, .867, 1600, 1922, 1720, 2042, .004, 3, 3), 'V2': ('B', .383, .593, .657, .867, 1730, 1922, 1850, 2042, .004, 3, 3)}      # the two speed discs on the black band, 100 on the left and 80 on the right      # fog lamps, or the covers some fleets have in their place: in the picture of the marks, so each livery has its own
DEC.update({'VG1': ('B', -.92, -.68, 2.44, 2.68, 1862, 1922, 1982, 2042, .006, 3, 3), 'VG2': ('B', -.92, -.68, 2.16, 2.40, 1994, 1922, 2114, 2042, .006, 3, 3), 'LG': ('B', .58, 1.02, 2.10, 2.232, 2126, 1922, 2526, 2042, .006, 6, 2)})      # on the rear glass: speed discs and mark of the Cotral coaches
DECX = {}                                                                 # where the columns of a patch lie: they are equally spaced along the curved surface, not in x
for k, (sd, a0, a1, z0, z1, x0, y0, x1, y1, of, n, m) in DEC.items(): DECX[k] = None; patch(M('decalc_vetro' if k in ('VG1', 'VG2', 'LG') else 'decalc'), sd, a0, a1, A(z0), A(z1), of, 'ec_decal.dds', (x0 / 4096, y0 / 2048, x1 / 4096, y1 / 2048), n=n, m=m, edge=False, zmin=A(.505) if k == 'PF' else None); DECX[k] = [float(v) for v in patch.al]
# fleet number: place and colour follow the livery (variable ec_num_pos)
NUM = {'0': (.64, .98, 1.060, 1.180), '1': (-.98, -.64, 1.060, 1.180), '2': (-.98, -.64, 1.060, 1.180), '4': (.64, .98, 1.060, 1.180), '5': (.24, .58, .450, .530)}      # x > 0 is on the left as seen from the front
for k, (x0, x1, z0, z1) in NUM.items(): patch(M('numero_' + k), 'F', x0, x1, A(z0), A(z1), .006, 'ec_testo.dds', n=6, m=3, edge=False)
for k in '0124': patch(M('numero_' + k), 'B', .50, .94, A(.985), A(1.105), .006, 'ec_testo.dds', n=3, edge=False)      # on the ledge over the right-hand lamps
def num(k, sd, c, z, cap, w, n, tw=256):
    """number read on a photo: n digits, w wide in all and cap tall, centred in c, z. In the picture of the text (tw x 64) a digit is 37 x 46 pixels and stands on row 58"""
    m = min(n * 18.5 + 9, tw / 2); h = w * m / (n * 37)                   # half width of what is shown, in pixels and in metres
    if sd in 'FB': fa = np.linspace(-1.2, 1.2, 1201); q = np.array([S(sd, a, A(z))[0][:2] for a in fa]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; o = np.interp(c, fa, L); a0, a1 = np.interp([o - h, o + h], L, fa)
    else: a0, a1 = c - h, c + h
    patch(M('numero_' + k), sd, float(a0), float(a1), A(z - cap * (.5 + 5 / 46)), A(z + cap * (.5 + 6 / 46)), .006, 'ec_testo.dds', (.5 - m / tw, 6 / 64, .5 + m / tw, 63 / 64), n=8, m=8 if sd in 'RL' else 4, edge=False)
num('3', 'F', -.80, 1.160, .076, .235, 5); num('3', 'B', -.80, 1.045, .076, .235, 5)                                                                      # ATL: on the white plate (front of K5014), on the ledge at the back (K5059)
num('6', 'F', -.84, 1.165, .180, .300, 3, 128); num('6', 'B', .84, 1.675, .185, .320, 3, 128); [num('6', q, 4.715, 1.390, .165, .230, 3, 128) for q in 'RL']      # FMS: tall narrow figures in front, on the lid and behind both front doors (755, 8769)
num('7', 'F', .755, 1.150, .145, .363, 4); num('7', 'B', .80, 2.660, .120, .330, 4); [num('7', q, 3.20, 1.470, .112, .310, 4) for q in 'RL']                  # Cotral: over the lamp, in the corner of the rear glass, over the front wheels (5042, 5165, 5252)
# three slots under the windscreen, engine air on the left of the tail, louvre band at the back of the raised tail
for x0 in (-.343, -.100, .143): patch(ext, 'F', x0, x0 + .20, A(1.283), A(1.327), .003, 'ec_griglia.dds', (0, .05, 1, .70), n=4, m=1, edge=False)      # 20 cm each, 4.3 cm apart, under the crease (survey)
for z0, z1 in ((.42, .665), (.80, 1.04)): patch(ext, 'L', -5.555, -4.47, A(z0), A(z1), .004, 'ec_rete.dds', (0, 0, 9, 2), n=2, m=1)       # the two wire grilles of the radiator, in the flap at the left of the tail (three-quarter photo of the survey)
for z0, z1 in ((1.256, 1.38), (1.42, 1.56)): patch(ext, 'L', -5.58, -5.29, A(z0), A(z1), .004, 'ec_griglia.dds', (0, 0, 1, .5), n=1, m=1)   # the small double intake above it, on the belt
patch(M('feritoia'), 'B', -.962, .962, A(1.567), A(1.721), .010, 'ec_griglia.dds', (0, 0, 1, .75), n=6, m=1, edge=False)                              # long louvred slot across the engine lid: a part of its own, because some fleets had the lid without it (variable ec_feritoia_via)
ext.box((-.087, float(yrz(A(1.50))) - .022, A(1.449)), (.087, float(yrz(A(1.50))) + .004, A(1.552)), 'ec_plastica_nera.dds'); ext.box((-.050, float(yrz(A(1.50))) - .026, A(1.478)), (.050, float(yrz(A(1.50))) - .020, A(1.508)), BLK)      # its handle, under the slot
# raised rear roof (cooling pod), from the three rear photos of the survey: top at 3.19 m (the marker lamps on its corners reach 3.23); its flanks carry on the lean of the sides (1.08 m from the axis at 3.0 m, 1.0 m at the top);
# its back is one opening, 5.5 cm deep, with seven slats and three stays, in a frame that narrows from 10 cm at the foot to 2 cm at the top
def wp(z): return float(wz(ZT)) - float(lerp(z, (2.86, 0), (3.00, .069), (3.13, .126), (3.15, .137), (3.172, .155), (3.182, .178), (3.19, .22)))
ZP = [A(v) for v in (2.848, 2.90, 2.95, 3.00, 3.05, 3.10, 3.13, 3.15, 3.16, 3.172, 3.182, 3.19)]; ZOT = A(3.15); JPT = ZP.index(A(3.172))
YP = lambda z: lerp(z, (2.86, -3.40), (2.97, -3.45), (3.02, -3.58), (3.06, -3.72), (3.12, -3.88), (3.165, -3.99), (3.19, -4.06))
XO = lambda z: float(lerp(z, (2.80, 1.048), (3.00, 1.008), (3.15, .987)))           # half width of the opening
xp = [0, .25, .5, .7, .82, .90, .94, .965, .982, .992, .9985]; sy = np.linspace(0, 1, 14); PO = (0, .25, .5, .75, 1.0); YFR = float(yrz(ZT)); DEP = .055; NRP = len(PO) + 5
def podring(z):
    w = wp(z); xo = min(XO(z), w - .012); rc = min(.05, .8 * (w - xo)); yF = YFR + .04 * (1 - sqrt(max(0, 1 - float(np.clip((z - A(3.172)) / .018, 0, 1)) ** 2))); yb = yF if z > ZOT + 1e-4 else YFR + DEP; yf = YP(z)
    o = [(f * xo, yb, z) for f in PO] + [(xo, yF, z), ((xo + w - rc) / 2, yF, z)] + [(w - rc + rc * sin(a), yF + rc * (1 - cos(a)), z) for a in (0, pi / 6, pi / 3)]; a, b = yF + rc + .004, yf - .13
    o += [(w, a + (b - a) * t, z) for t in sy]; o += [(x * w, yf - .12 * (1 - (1 - x ** 3) ** (1 / 3)), z) for x in xp[::-1]]; return o
Hp = np.array([podring(z) for z in ZP]).transpose(1, 0, 2); Gp = np.concatenate([Hp, (Hp * [-1, 1, 1])[::-1][1:]]); ni = len(Gp); di = np.gradient(Gp, axis=0); di[0] = di[-1] = Gp[1] - Gp[-2]; Np = np.cross(di, np.gradient(Gp, axis=1)); Np /= np.maximum(np.linalg.norm(Np, axis=2, keepdims=True), 1e-9); nh = len(Hp)
g = {}
for i in range(ni - 1):
    ih = i if i < nh - 1 else ni - 2 - i; r_ = i < nh - 1
    for j in range(len(ZP) - 1):
        if ih >= NRP + len(sy) + 2 and all(Hp[c_, j + 1, 2] < roofz(Hp[c_, j + 1, 0], Hp[c_, j + 1, 1]) - .004 for c_ in (ih, min(ih + 1, nh - 1))): continue      # under the roof skin: would show below the ceiling
        k = 'nero' if ih < len(PO) and ZP[j] < ZOT + 1e-4 else 'roof' if ih >= NRP + len(sy) - 1 or j >= JPT else 'rear' if ih < NRP - 2 else 'sideR' if r_ else 'sideL'; g.setdefault(k, []).append((i, j))
for k, c in g.items(): emit(M('carrozzeria'), c, Gp, Np, UVF.get(k, UVF['roof']), BLK if k == 'nero' else BODY)
K_ = 8; s_ = np.linspace(-1, 1, K_ + 1); P = np.zeros((nh, K_ + 1, 3))
for i in range(nh): P[i, :, 0] = Hp[i, -1, 0] * s_; P[i, :, 1] = Hp[i, -1, 1]; P[i, :, 2] = Hp[i, -1, 2]
M('carrozzeria').grid(P, BODY, uv_roof(P), N=np.broadcast_to(np.array([0, 0, 1.0]), P.shape), flip=True)
xo_ = XO(ZT); zs_, zi_ = ZT + .026, ZT + .040; ext.quad((xo_, YFR, zs_), (-xo_, YFR, zs_), (-xo_, YFR + DEP, zi_), (xo_, YFR + DEP, zi_), BLK, two=True); ext.quad((xo_, YFR - .002, ZT - .025), (-xo_, YFR - .002, ZT - .025), (-xo_, YFR - .002, zs_), (xo_, YFR - .002, zs_), BLK, two=True)      # the sill of the opening, above the crown of the roof skin, and its black edge down to the lip over the window
for k in range(7):                                                       # seven dark slats leaning out at the foot
    zt = A(3.137) - k * .0435; zb = zt - .034; xa, xb = XO(zb) - .004, XO(zt) - .004; ext.quad((xa, YFR + .004, zb), (-xa, YFR + .004, zb), (-xb, YFR + .042, zt), (xb, YFR + .042, zt), 'ec_plastica_nera.dds', two=True)
for x in (-.52, 0, .52): ext.box((x - .012, YFR - .003, A(2.862)), (x + .012, YFR + .010, A(3.146)), 'ec_plastica_nera.dds')      # the stays in front of them
for sx in (-1, 1):                                                       # red marker lamps standing on the rear corners of the pod
    xm = sx * .955; zt_ = ZP[-1]; lo, hi = xm - .028, xm + .028; ext.box((lo, YFR + .02, zt_ - .03), (hi, YFR + .13, zt_ + .036), BLK)
    for m_, t_, e_ in ((ext, 'ec_fari.dds', 0), (M('luce_pos'), 'ec_fari_on.dds', .002)):
        m_.box((lo + .004, YFR + .008 - e_, zt_ - .006 - e_), (hi - .004, YFR + .022, zt_ + .030 + e_), t_, scale=None, uv=((.78, .275), (.97, .275), (.97, .325), (.78, .325)))
# underbody, bumpers' inside, arch liners
XB = {AX0: .62, AX1: .52}                                 # inner side of the wheel houses
for a, b in ((-5.70, AX1 - RA), (AX1 + RA, AX0 - RA), (AX0 + RA, 4.90)): ext.box((-1.2, a, A(.32)), (1.2, b, A(.38)), BLK, skip='+z')
fo_ = [(y, float(S('R', y, A(.36))[0][0]) - .025, A(z)) for y, z in ((4.90, .32), (5.10, .33), (5.30, .35), (5.50, .38), (5.62, .41), (5.70, .43))]; fo_[0] = (4.90, 1.2, A(.32))      # under the driver the floor narrows with the body and rises to the hem of the bumper: a plain box stuck out under the corners
for (ya, wa, za), (yb, wb, zb_) in zip(fo_[:-1], fo_[1:]):
    ext.quad((-wa, ya, za), (-wb, yb, zb_), (wb, yb, zb_), (wa, ya, za), BLK, two=True)
    for sg in (-1, 1): ext.quad((sg * wa, ya, za), (sg * wb, yb, zb_), (sg * wb, yb, zb_ + .06), (sg * wa, ya, za + .06), BLK, two=True)
for ax in (AX0, AX1):
    for sx in (-1, 1):
        t = np.linspace(-.28, pi + .28, 25); L = np.zeros((25, 2, 3))
        for i, a in enumerate(t): L[i, 0] = (sx * 1.24, ax + RA * cos(a), ZCB + RA * sin(a)); L[i, 1] = (sx * XB[ax], ax + RA * cos(a), ZCB + RA * sin(a))
        ext.grid(L, BLK, flip=sx < 0); c = np.array([sx * XB[ax], ax, ZCB]); ext.tube([(sx * 1.254, ax + (RA + .006) * cos(a), ZCB + (RA + .006) * sin(a)) for a in np.linspace(-.32, pi + .32, 29)], .013, BLK, 6); ext.box((min(sx * .80, sx * 1.22), ax - RA - .03, A(.16)), (max(sx * .80, sx * 1.22), ax - RA - .015, A(.50)), BLK)
        for i in range(24): ext.quad(c, *((L[i, 1], L[i + 1, 1]) if sx > 0 else (L[i + 1, 1], L[i, 1])), c, BLK, two=True)
    ext.tube([(-.95, ax, ZCB), (.95, ax, ZCB)], .09, BLK, 10); ext.box((-.5, ax - RA, 1.0), (.5, ax + RA, 1.05), BLK)
ext.tube([(.68, -5.3, .29), (.68, -5.85, .265), (.69, -6.07, .245)], .06, 'ec_grigio.dds', 12); ext.tube([(.688, -5.95, .255), (.69, -6.069, .245)], .052, BLK, 10)
import math
EYE = np.array([-.67, 4.58, 2.08]); MIR = {-1: (np.array([-1.337, 5.386, A(2.423)]), (.20, .09, .44), (-.17, -1, -.10)), 1: (np.array([1.288, 5.897, A(2.42)]), (.21, .10, .46), (.15, -1, -.10))}; MYAW = {}
# heads triangulated from the front and three-quarter photos of the survey: the left one close to the pillar on a hoop, the right one half a metre further forward on a long arm; each has a stay to the pillar below
ARM = {-1: ([(-1.14, 5.52, A(2.52)), (-1.19, 5.50, A(2.665)), (-1.263, 5.44, A(2.72)), (-1.325, 5.395, A(2.712)), (-1.337, 5.386, A(2.64))], [(-1.33, 5.39, A(2.21)), (-1.30, 5.42, A(2.155)), (-1.20, 5.52, A(2.14)), (-1.165, 5.57, A(2.146))]),
        1: ([(1.136, 5.528, A(2.572)), (1.15, 5.56, A(2.66)), (1.19, 5.70, A(2.71)), (1.25, 5.85, A(2.73)), (1.288, 5.897, A(2.65))], [(1.30, 5.90, A(2.20)), (1.275, 5.88, A(2.10)), (1.21, 5.74, A(2.085)), (1.158, 5.63, A(2.08))])}
for sx, (c, sz, tg) in MIR.items():
    d = c - EYE; d /= np.linalg.norm(d); r = np.array(tg, float); r /= np.linalg.norm(r); n = r - d; n /= np.linalg.norm(n); yaw = math.degrees(atan2(n[0], n[1])) % 360; MYAW[sx] = (yaw, math.degrees(asin(n[2]))); yd = 180 - yaw
    ext.tube(ARM[sx][0], [.022, .020, .020, .020, .020], 'ec_plastica_nera.dds', 10); ext.tube(ARM[sx][1], [.018, .018, .018, .018], 'ec_plastica_nera.dds', 8)       # arm from the corner of the roof, stay to the pillar
    h_ = Mesh('h'); P, Nn = rbox(0, 0, 0, *sz, p=6, n=8, m=8); h_.grid(P, 'ec_plastica_nera.dds', N=Nn); ext.merge(h_, mv(*c) @ rot('z', yd)); ry = radians(yd); rr = np.array([cos(ry), sin(ry), 0]); b = np.array([sin(ry), -cos(ry), 0])
    w = sz[0] / 2 - .020; h = sz[2] / 2 - .024; o = c + b * (sz[1] / 2 + .004); t = np.linspace(0, 2 * pi, 49)[:-1]; e_ = lambda v: np.sign(v) * np.abs(v) ** .34      # glass with rounded corners in a black rim
    R = lambda k, dy: np.array([o + b * dy + rr * (w + k) * e_(np.cos(a)) + np.array([0, 0, (h + k) * e_(np.sin(a))]) for a in t]); G_ = R(0, 0); fan = [(48, k, (k + 1) % 48) for k in range(48)]
    M('specchio_sx' if sx < 0 else 'specchio_dx').add(np.vstack([G_, o]), [b] * 49, [((1 - e_(np.cos(a))) / 2, (1 - e_(np.sin(a))) / 2) for a in t] + [(.5, .5)], fan, 'reflexion0.bmp' if sx < 0 else 'reflexion1.bmp')
    rim = np.stack([R(.007, -.030), R(.007, .001), R(0, .001)], 1); ext.grid(np.vstack([rim, rim[:1]]), 'ec_plastica_nera.dds', closed_u=True, smooth=False)
# wipers (pivoted at their spindles under the glass, parked along its lower edge)
for k, (x, xe, b0, b1, of, zb_) in enumerate(((.84, .19, .706, -.32, .022, 1.612), (-.84, -.25, -.72, .283, .034, 1.705))):      # both spindles 0.84 m from the axis, both blades parked level, the left one higher (front photo of the survey)
    p, n = S('F', x, A(1.50), .030); m = M(f'tergi_{k}'); pts = [p] + [S('F', x + (xe - x) * t, A(1.50 + (zb_ - 1.50) * t), .045)[0] for t in (.35, .7, 1)]
    m.tube(pts, [.018, .015, .012, .010], 'ec_plastica_nera.dds', 8); m2 = M(f'wiperblade_{k}'); m2.tube([S('F', q, A(zb_), of)[0] for q in np.linspace(b0, b1, 11)], .010, BLK, 5); m2.pv = p           # the rubber alone, under the name by which openOMSI looks for it
    m.lathe([(-.03, .0), (-.03, .035), (.02, .03), (.02, 0)], p, BLK, 12, axis='y'); m.pv = p
# ---------------------------------------------------------------- wheels (own meshes, modelled at their place): 295/80 R 22.5 on 8.25 x 22.5 discs
def wheel(name, x, y, sx, dual):
    m = M(name); c = (0, y, ZC + .0)
    def prof(p): return [(sx * a, r) for a, r in p]
    fl = sx < 0
    tyre = [(-.142, .29), (-.148, .40), (-.142, .48), (-.118, .515), (.118, .515), (.142, .48), (.148, .40), (.132, .29)]
    for off in ((0, -.33) if dual else (0,)): m.lathe(prof([(x + off + a, r) for a, r in tyre]), c, 'ec_gomma.dds', 36, uv='planar', rad=.515, flip=fl)
    rim = [(x + .132, .29), (x + .122, .275), (x + (.02 if dual else .09), .262), (x + (-.02 if dual else .10), .17), (x + (.06 if dual else .16), .13), (x + (.10 if dual else .18), .10), (x + (.10 if dual else .18), 0.0)]
    m.lathe(prof(rim), c, 'ec_cerchio.dds', 36, rad=.29, flip=fl)
    for k in range(10):
        a = 2 * pi * k / 10; r = .1675; b = x + (-.005 if dual else .105); m.lathe(prof([(b, .013), (b + .03, .011), (b + .03, 0)]), (0, y + r * cos(a), ZC + r * sin(a)), 'ec_cerchio.dds', 6, rad=.29, flip=fl)
XW = {0: 1.053, 1: 1.092}
wheel('ruota_al', XW[0], AX0, -1, False); wheel('ruota_ar', XW[0], AX0, 1, False); wheel('ruota_pl', XW[1], AX1, -1, True); wheel('ruota_pr', XW[1], AX1, 1, True)

# ---------------------------------------------------------------- doors: one leaf each, pushed out and slid along the side (rototraslanti)
def leaf(name, y0, y1, hinge_rear):
    m = M(name); g = M(name + '_vetro'); F = .055; Y = [y0 + .006, y0 + F, y1 - F, y1 - .006]; Z = [A(.32), A(.38), A(1.38), A(1.80), A(1.83), A(2.30), A(2.64), A(2.715)]; TH = .038; NP_ = len(Z) - 3      # painted panel up to the sill of the windows, then the black frame with its pane as high as theirs (side photo of the survey); the leaf leans with the side
    p = lambda y, z, d: np.array([xlato(yside(y, z), z) - .004 - d, yside(y, z), z])
    for a in range(3):
        for b in range(len(Z) - 1):
            pane = a == 1 and 4 <= b <= NP_; q = [p(Y[a], Z[b], 0), p(Y[a + 1], Z[b], 0), p(Y[a + 1], Z[b + 1], 0), p(Y[a], Z[b + 1], 0)]; qi = [v - [TH, 0, 0] for v in q]
            if pane:
                qq = [v - [.008, 0, 0] for v in q]; v0_, v1_ = ((Z[b + e_] - Z[4]) / (Z[NP_ + 1] - Z[4]) * .6 for e_ in (0, 1)); uv = ((0, v0_), (.4, v0_), (.4, v1_), (0, v1_)); g.quad(*qq, 'ec_vetro.dds', uv); g.quad(*[v - [.004, 0, 0] for v in qq[::-1]], 'ec_vetro_int.dds', uv); fq = [(v[1], 2 - v[2]) for v in q]; g.quad(*[v - [.005, 0, 0] for v in q], 'ec_pioggia.dds', fq); g.quad(*[v - [.015, 0, 0] for v in q[::-1]], 'ec_pioggia.dds', fq[::-1])
                for k in range(4):
                    if not (k == 0 and b > 4 or k == 2 and b < NP_): m.quad(q[(k + 1) % 4], q[k], qi[k], qi[(k + 1) % 4], BLK)
            else:
                uu = uv_side(np.array(q), True); m.add(q, [(1, 0, 0)] * 4, uu, [(0, 1, 2), (0, 2, 3)], BODY if b < 3 else 'ec_plastica_nera.dds'); m.quad(*qi[::-1], 'ec_montante.dds')
    c = [p(Y[0], Z[0], 0), p(Y[-1], Z[0], 0), p(Y[-1], Z[-1], 0), p(Y[0], Z[-1], 0)]
    for k in range(4): a, b = c[k], c[(k + 1) % 4]; m.quad(b, a, a - [TH, 0, 0], b - [TH, 0, 0], 'ec_gomma_nera.dds')
    L, d_ = .016, TH + .002; g_ = 'ec_gomma_nera.dds'          # labbro
    for ya, yb in ((y0 - L, y0 + .02), (y1 - .02, y1 + L)):
        for za, zb in zip(Z[:-1], Z[1:]): m.quad(p(ya, za, d_), p(yb, za, d_), p(yb, zb, d_), p(ya, zb, d_), g_, two=True)
    for za, zb in ((Z[0] - L, Z[0] + .02), (Z[-1] - .02, Z[-1] + L)): m.quad(p(y0 - L, za, d_), p(y1 + L, za, d_), p(y1 + L, zb, d_), p(y0 - L, zb, d_), g_, two=True)
    yh = y0 + .16 if hinge_rear else y1 - .16; x = lambda z: float(wz(z)) - .10
    m.tube([(x(1.25) + .05, yh, 1.25), (x(1.30), yh, 1.30), (x(1.81), yh, 1.81), (x(2.20), yh, 2.20), (x(2.25) + .05, yh, 2.25)], .016, 'ec_corrimano.dds', 8)
def anta(name):
    """the leaf of door 1 is a piece of the shell itself, so it follows the bend of the side and carries its part of the cab glazing: painted skin, black frame, glass, inner face, rubber edge"""
    m = M(name); g = M(name + '_vetro'); TH = .038; Gd = G - N * .004; Gi = G - N * TH; cells = [(i, j) for i, j in allc if C[i][j] == 'door' and ys[zone(i)[1]] > 3.0]; S_ = set(cells)
    it = lambda cl: [(i, j, pg_) for i, j in cells for pg_ in DOORF.get((i, j), {None: [UNIT]}).get(cl, [])]
    emit(m, it(None), Gd, N, UVF['sideR'], BODY); emit(m, it('nero'), Gd, N, UVF['sideR'], BLK); emit(m, it(None) + it('nero'), Gi, N, iw, 'ec_montante.dds', flip=True)
    v = it('vetro'); emit(g, v, Gd - N * .008, N, pl, 'ec_vetro.dds'); emit(g, v, Gd - N * .012, N, pl, 'ec_vetro_int.dds', flip=True); emit(g, v, Gd - N * .005, N, FILM, 'ec_pioggia.dds'); emit(g, v, Gd - N * .015, N, FILM, 'ec_pioggia.dds', flip=True)
    for i, j in cells:
        for (di_, dj_), (a, b) in {(-1, 0): ((i, j), (i, j + 1)), (1, 0): ((i + 1, j + 1), (i + 1, j)), (0, -1): ((i + 1, j), (i, j)), (0, 1): ((i, j + 1), (i + 1, j + 1))}.items():
            if (i + di_, j + dj_) not in S_:
                m.quad(Gd[b], Gd[a], Gi[a], Gi[b], 'ec_gomma_nera.dds', two=True); lb = []      # and its lip, that shuts the crack round the leaf
                for p_ in (a, b): t_ = G[p_] - G[p_[0] - di_, p_[1] - dj_]; lb.append((G[p_] - N[p_] * (TH + .002), t_ / np.linalg.norm(t_)))
                m.quad(lb[0][0] - lb[0][1] * .02, lb[1][0] - lb[1][1] * .02, lb[1][0] + lb[1][1] * .018, lb[0][0] + lb[0][1] * .018, 'ec_gomma_nera.dds', two=True)
    yh = D1[0] + .16; x = lambda z: xlato(yh, z) - .10; m.tube([(x(1.25) + .05, yh, 1.25), (x(1.30), yh, 1.30), (x(1.81), yh, 1.81), (x(2.20), yh, 2.20), (x(2.25) + .05, yh, 2.25)], .016, 'ec_corrimano.dds', 8)
anta('porta_1'); leaf('porta_2', *D2, False)

# ---------------------------------------------------------------- interior
for _f in ('interno_a.py', 'interno_b.py'): exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), _f), encoding='utf-8').read(), _f, 'exec'))
# the steps, the end of the dashboard and the furniture in the front corners stop at the inside of the round front
for _n in ('arredo', 'gradini', 'cruscotto'):
    for v in MS[_n].V:
        for k in np.nonzero((v[:, 1] > 4.8) & (v[:, 2] > A(.32)) & (v[:, 2] < ZT - .01))[0]:
            x_, y_, z_ = v[k, :3]; w_ = float(wz(z_))
            if abs(x_) < w_: v[k, 1] = y_ = min(y_, front_y(x_, w_, float(yfz(z_)), dfz(z_), tap=rient(z_), vetro=gvz(z_)) - .03)
            if y_ > YT0 and abs(x_) > xlato(min(y_, e_side(z_)), z_) - .07: v[k, 0] = np.sign(x_) * (xlato(min(y_, e_side(z_)), z_) - .07)      # and at the inside of the sides, which bend in towards the front
# shadow blob
M('ombra').quad((-1.55, -6.3, 0), (1.55, -6.3, 0), (1.55, 6.3, 0), (-1.55, 6.3, 0), 'ec_ombra.dds')

# ---------------------------------------------------------------- write
def pivot(p, ax):
    """o3d pivot matrix: row 0 = axis, row 3 = origin, in file axes (x, up, forward)"""
    f = lambda v: np.array([v[0], v[2], v[1]], float); a = f(ax) / np.linalg.norm(ax); h = np.array([0, 1., 0]) if abs(a[1]) < .9 else np.array([1., 0, 0]); c = np.cross(a, h); c /= np.linalg.norm(c); b = np.cross(c, a); o = np.eye(4); o[0, :3], o[1, :3], o[2, :3], o[3, :3] = a, b, c, f(p); return o
import assetto                                                          # the nominal heights (the survey bus sags at the rear): see assetto.py
CASSA = ('carrozzeria', 'sportello_', 'vani', 'interno', 'vetri_', 'finestrino_', 'parabrezza_', 'pioggia_', 'esterni', 'feritoia', 'luce_', 'targa', 'decalc', 'numero_', 'specchio_sx', 'specchio_dx', 'tergi_', 'wiperblade_', 'porta_', 'botola_', 'pulsante_est')
PARETI = ('arredo', 'luci_interne', 'pulsanti_fermata_', 'valvola_', 'display_', 'tendina', 'specchio_int')       # what hangs from walls and ceiling follows the body, what stands on the floor stays
for n, m in MS.items():
    if n.startswith('ruota') or n == 'ombra': continue
    for v in m.V: v[:, 2] += Z0
    if hasattr(m, 'pv'): m.pv = np.array(m.pv, float) + [0, 0, Z0]
    f_ = assetto.dz if n.startswith(CASSA) else assetto.dzi if n.startswith(PARETI) else None
    if f_ is None: continue
    for v in m.V: v[:, 2] += f_(v[:, 1], v[:, 2])
    if hasattr(m, 'pv'): m.pv[2] += float(f_(m.pv[1], m.pv[2]))
for n, m in MS.items():
    if hasattr(m, 'axis') or n.startswith(('tergi_', 'wiperblade_')): m.pivot = pivot(m.pv, getattr(m, 'axis', (0, 1, 0)))
for n in ('finestrino_est', 'finestrino_int', 'pioggia_fin'): MS[n].pivot = pivot((0, 5.2, 1.8), (0, 1, 0))
for n in ('porta_1', 'porta_1_vetro', 'porta_2', 'porta_2_vetro'): MS[n].pivot = pivot((1.25, sum(D1) / 2 if '1' in n else sum(D2) / 2, 1.5), (0, 1, 0))
for n, sx, ax in (('al', -1, AX0), ('ar', 1, AX0), ('pl', -1, AX1), ('pr', 1, AX1)): MS['ruota_' + n].pivot = pivot((sx * XW[0 if ax > 0 else 1], ax, ZC), (1, 0, 0))
tot = [0, 0]
for n, m in MS.items():
    a, b = m.write(f'{OUT}/{n}.o3d'); tot[0] += a; tot[1] += b
    P = np.vstack(m.V)[:, :3]; print(f'{n:20s} v{a:6d} t{b:6d}  {np.round(P.min(0),2)} {np.round(P.max(0),2)} {m.mats}')
print('TOTAL', tot, 'seats', len(SEATS))
import json
json.dump(dict(seats=SEATS, ctrl=CT, pv={n: list(map(float, m.pv)) for n, m in MS.items() if hasattr(m, 'pv')},
     gauges=GAUGES, ip=(IPW, IPH), console=(CW, CH), lu=[list(map(float, q)) for q in LU], lamps=LAMPS, meshes={n: m.mats for n, m in MS.items()}, AX0=AX0, AX1=AX1, ZC=ZC, Z0=Z0, RA=RA, YL=YL, YR=YR_ + YRb, D1=D1, D2=D2, FLOOR=FLOOR, WINL=WINL, WINR=WINR, WPAN=WPAN, PX=PX, ZTOP=ZTOP, WIND=WIND, XW=[XW[0], XW[1]], MYAW={str(k): v for k, v in MYAW.items()}, MIR={str(k): [float(v[0][0]), float(v[0][1]), float(v[0][2] + assetto.dz(v[0][1], v[0][2] + Z0))] for k, v in MIR.items()}, W=W, DF=DF, PF=PF, DR=DR, PR=PR, FARO=FARO, BOCCA=[list(map(float, q)) for q in BOCCA], ZTETTO=float(ZT + RH * sin(th[1])), DEC={k: v[:9] for k, v in DEC.items()}, DECX=DECX, YSIDE=dict(z=[float(A(v)) for v in np.linspace(.30, 3.30, 61)], e=[float(yfz(A(v)) - dfz(A(v)) - .004) for v in np.linspace(.30, 3.30, 61)], b=[float(yrz(A(v)) + brz(A(v)) + .004) for v in np.linspace(.30, 3.30, 61)], c=[YCF, YSF, YCR, YSR]), VETRO=dict(se=float(SEV[NZ - 6:NZ].mean()), z0=A(1.57) + Z0, z1=ZWT + Z0), NUM=list(NUM), VANI={f'{q}{m}': v for (q, m), v in VANI.items()}, RX=RX, RZ=[RZ[0] + Z0, RZ[1] + Z0], HX=HX, HZ=[HZ[0] + Z0, HZ[1] + Z0]), open(os.path.dirname(os.path.abspath(__file__)) + '/info.json', 'w'))
