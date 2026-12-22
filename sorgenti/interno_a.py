# Saloon of the EuroClass: run inside model.py (same names). High floor at 1.12 m over the wheels, steps at both doors, 47 seats (sheet of the 380.12.35, version with two doors), open racks.
from comandi import *
it = M('arredo'); FL = 'ec_pavimento.dds'; TAP = 'ec_tappeto.dds'; PLG = 'ec_plastica.dds'; HR = 'ec_corrimano.dds'; XI = 1.205; NP = 'ec_plastica_nera.dds'; GR = 'ec_grigio.dds'; MT = 'ec_montante.dds'; DP = 'ec_cruscotto.dds'; BLU = 'ec_plancia_blu.dds'; GU = 'ec_guscio.dds'; SE = 'ec_sedile.dds'; GI = 'ec_giallo.dds'; RO = 'ec_rosso.dds'
CT = {}                                                                     # moving parts: mesh -> mouse event, animations, pivot, axis
def ctrl(mesh, ev=None, an=(), pv=None, ax=None, **kw):
    """an: (kind, variable, amount): 'rot' degrees right-handed about ax, 'tra' metres along ax"""
    CT[mesh] = dict(ev=ev, an=[(k, v, (-f if k == 'rot' else f)) for k, v, f in an], **kw)
    if pv is not None: M(mesh).pv = np.array(pv, float); M(mesh).axis = np.array(ax, float)
    return M(mesh)
class Fr:
    """flat working plane: U to the right, V up, n towards the viewer"""
    def __init__(s, O, U, V):
        s.O, s.U, s.V = (np.array(t, float) for t in (O, U, V)); s.U /= np.linalg.norm(s.U); s.V /= np.linalg.norm(s.V); s.n = np.cross(s.U, s.V); s.M = s.at(0, 0)
    def at(s, u, v, h=0.0): X = np.eye(4); X[:3, 0], X[:3, 1], X[:3, 2], X[:3, 3] = s.U, s.V, s.n, s.p(u, v, h); return X
    def p(s, u, v, h=0.0): return s.O + s.U * u + s.V * v + s.n * h
    def q(s, u0, v0, u1, v1, h=0.0): return [s.p(u0, v0, h), s.p(u1, v0, h), s.p(u1, v1, h), s.p(u0, v1, h)]
    def box(s, m, u0, v0, h0, u1, v1, h1, mat, skip='-z', **k): m.box((u0, v0, h0), (u1, v1, h1), mat, M=s.M, skip=skip, **k)
    def lathe(s, m, prof, u, v, mat, n=16, h=0.0): c = Mesh('c'); c.lathe(prof, (0, 0, 0), mat, n, axis='z'); m.merge(c, s.at(u, v, h))
def tile(k, nx, ny): a, b = (k % nx) / nx, 1 - (k // nx + 1) / ny; return ((a, b), (a + 1 / nx, b), (a + 1 / nx, b + 1 / ny), (a, b + 1 / ny))
def rotabout(P, c, ax, deg): ax = np.array(ax, float) / np.linalg.norm(ax); t = radians(deg); P = np.array(P, float) - c; return c + P * cos(t) + np.cross(ax, P) * sin(t) + ax * (P @ ax)[..., None] * (1 - cos(t))
YP = 4.08                                                                   # partition behind the driver
# the sides lean in above the waist: pieces on the walls follow them
ZW_ = [A(v) for v in (.30, .40, .55, .75, .92, 1.60, 1.83, 2.00, 2.30, 2.57, 2.80, 2.86)]
def xmur(z, d=0.0): return float(wz(z)) - d                                 # x at depth d inside the outer skin
def qo(m, q, n, mat, uv=None):
    """quad facing n"""
    q = [np.array(p, float) for p in q]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ np.array(n, float) < 0: q = q[::-1]; uv = uv and tuple(uv)[::-1]
    m.quad(*q, mat, *([uv] if uv else []))
def fascia(m, sx, y0, y1, z0, z1, d0, d1, mat, ends=True, out=False):
    """strip against a side, leaning with it: from d1 to d0 inside the outer skin"""
    zs = [z0] + [z for z in ZW_ if z0 + 1e-4 < z < z1 - 1e-4] + [z1]
    for za, zb in zip(zs, zs[1:]):
        a0, a1, b0, b1 = sx * xmur(za, d0), sx * xmur(za, d1), sx * xmur(zb, d0), sx * xmur(zb, d1)
        qo(m, [(a0, y0, za), (a0, y1, za), (b0, y1, zb), (b0, y0, zb)], (-sx, 0, 0), mat)
        if out: qo(m, [(a1, y0, za), (a1, y1, za), (b1, y1, zb), (b1, y0, zb)], (sx, 0, 0), mat)
        for y, f in ((y0, -1), (y1, 1)): qo(m, [(a0, y, za), (a1, y, za), (b1, y, zb), (b0, y, zb)], (0, f, 0), mat)
    if ends:
        for z, f in ((z0, -1), (z1, 1)): qo(m, [(sx * xmur(z, d0), y0, z), (sx * xmur(z, d1), y0, z), (sx * xmur(z, d1), y1, z), (sx * xmur(z, d0), y1, z)], (0, 0, f), mat)
def muro(sx, y, z, x0=1.170):
    """carries a piece built against an upright trim at x0 onto the leaning one (trim face 80 mm inside the skin)"""
    f = degrees(atan((xmur(z - .05) - xmur(z + .05)) / .10)); return mv(sx * xmur(z, .080), y, z) @ rot('y', -sx * f) @ mv(-sx * x0, -y, -z)
# ---------------------------------------------------------------- floor, front platform and the steps of the doors
# risers from the sheet: front door 362/300/282 mm up to the platform of the driver, 174 more to the saloon; middle door 362/252/252/252
def floor(x0, y0, x1, y1, z=FLOOR, t=FL): it.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), t, ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))
SW = .47; PL = .94; YS = 4.45; XA = -.36                                    # stairwell from x = SW to the door; platform at PL in front of YS (and of the partition on the driver's side)
floor(-XI, -5.80, XI, D2[0]); floor(-XI, D2[0], SW, D2[1]); floor(-XI, D2[1], XI, YP); floor(XA, YP, XI, YS)
floor(-XI, YP, XA, 5.74, PL, TAP); floor(XA, YS, XI, D1[0], PL, TAP); floor(XA, D1[0], SW + .245, D1[1], PL, TAP); floor(XA, D1[1], 1.12, 5.74, PL, TAP)
for q in (((XI, YS, PL), (XA, YS, PL), (XA, YS, FLOOR), (XI, YS, FLOOR)), ((XA, YS, PL), (XA, YP, PL), (XA, YP, FLOOR), (XA, YS, FLOOR)), ((XA, YP, PL), (-XI, YP, PL), (-XI, YP, FLOOR), (XA, YP, FLOOR))): it.quad(*q, MT)
it.box((XA, YS - .004, FLOOR - .002), (XI, YS + .035, FLOOR + .004), GI); it.box((XA - .035, YP, FLOOR - .002), (XA + .004, YS, FLOOR + .004), GI)
it = M('gradini')
for (a, b), xs, hz in ((D1, [SW + .245, SW + .49, 1.210], [PL, A(.662), A(.362)]), (D2, [SW, SW + .245, SW + .49, 1.210], [FLOOR, A(.866), A(.614), A(.362)])):      # treads at the heights of the Iveco sheet: 362 from the ground, then 300 and 282 at the front door, 252 each at the middle one
    for k in range(1, len(xs)):
        x0, x1 = xs[k - 1], xs[k]; z = hz[k]; it.quad((x0, a, z), (x1, a, z), (x1, b, z), (x0, b, z), TAP, ((x0, a), (x1, a), (x1, b), (x0, b)))
        it.quad((x0, a, z), (x0, b, z), (x0, b, hz[k - 1]), (x0, a, hz[k - 1]), MT); it.box((x0 - .035, a, hz[k - 1] - .002), (x0 + .004, b, hz[k - 1] + .004), GI)
        for y in np.linspace(a + .12, b - .12, 3): M('luci_gradini').quad((x0 + .002, y - .05, z + .10), (x0 + .002, y + .05, z + .10), (x0 + .002, y + .05, z + .13), (x0 + .002, y - .05, z + .13), 'ec_plafoniera.dds')
        for y, f in ((a, 1), (b, -1)): q = [(x0, y, z), (x1, y, z), (x1, y, hz[0]), (x0, y, hz[0])]; it.quad(*(q if f < 0 else q[::-1]), MT)     # side walls of the stairwell
    xb_ = xmur(hz[-1], .016); hem = [(y, min(float(S('R', y, hz[-1])[0][0]) - .042, xb_), min(A(np.interp(y, (4.87, 5.65), (.318, .395))), hz[-1] - .002) if a > 0 else A(.305)) for y in np.linspace(a, b, 9 if a > 0 else 2)]
    for (ya, xq, za), (yb, xr, zb) in zip(hem[:-1], hem[1:]): it.quad((xq, ya, za), (xr, yb, zb), (xr, yb, hz[-1]), (xq, ya, hz[-1]), BLK)      # under the front door the hem climbs and bends in with the body
    it.box((1.172, a, hz[-1] - .002), (xb_ + .003, b, hz[-1] + .004), GI)      # sill behind the door leaf
it = M('arredo')
for y in (3.05, 1.45, .25, -2.60, -3.55, -4.60): it.quad((-.20, y - .36, FLOOR + .003), (.20, y - .36, FLOOR + .003), (.20, y + .36, FLOOR + .003), (-.20, y + .36, FLOOR + .003), 'ec_botola_pav.dds')
# heating convectors along the walls, window sills, pillars
for sx in (-1, 1):
    for a, b in ((-5.55, YP - .05),) if sx < 0 else ((-5.55, D2[0] - .04), (D2[1] + .04, YS - .05)):
        lo, hi = sorted((sx * 1.10, sx * 1.205)); it.box((lo, a, FLOOR + .02), (hi, b, FLOOR + .17), MT, skip='-z')
        for y in np.arange(a + .1, b - .5, .62): x = sx * 1.099; q = [(x, y, FLOOR + .05), (x, y + .5, FLOOR + .05), (x, y + .5, FLOOR + .13), (x, y, FLOOR + .13)]; u = ((0, 0), (0, 4), (.35, 4), (.35, 0)); it.quad(*(q if sx < 0 else q[::-1]), 'ec_griglia.dds', u if sx < 0 else u[::-1])
    for a, b in ((-5.55, 3.66),) if sx < 0 else ((-5.55, D2[0] - .02), (D2[1] + .02, 3.66)): lo, hi = sorted((sx * xmur(A(1.815), .065), sx * xmur(A(1.815), .028))); it.box((lo, a, A(1.795)), (hi, b, A(1.835)), NP)
    W_ = WINL if sx < 0 else WINR
    for (a0, a1), (b0, b1) in zip(W_ + [WPAN], W_[1:] + [WPAN]):
        if sx > 0 and a1 < D2[0] < b0 or b0 <= a1: continue
        ym = (a1 + b0) / 2; wd = max(.05, b0 - a1 + .03) / 2; fascia(it, sx, ym - wd, ym + wd, A(1.83), A(2.80), .080, .051, MT, ends=False)
# ---------------------------------------------------------------- lofted cushions
def crom(p, n):
    """smooth curve through the points"""
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for u in np.linspace(0, len(p) - 1 - 1e-9, n): k = int(u); t = u - k; a, b, c, d = q[k:k + 4]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)
def loft(m, sec, mat, n=16, p=3.2, uv=None):
    """sec: (z, y centre, half width, half thickness, bolster) bottom to top; closed rings of rounded rectangles"""
    a = np.linspace(0, 2 * pi, n + 1); f = lambda w: np.sign(w) * np.abs(w) ** (2 / p); P = np.zeros((n + 1, len(sec), 3))
    for j, s in enumerate(sec):
        z, yc, w, t = s[:4]; b = s[4] if len(s) > 4 else 0; x = w * f(np.cos(a)); y = yc + t * f(np.sin(a)); y = y + np.where(np.sin(a) > .2, b * (np.abs(x) / max(w, .01)) ** 3, 0); P[:, j] = np.stack([x, y, np.full(n + 1, z)], 1)
    m.grid(P, mat, np.stack([P[..., 0] * 2 + .5, 1 - P[..., 2] * 2], -1) if uv is None else uv(P), closed_u=True)
# high back of a line coach seat with the head part
BACK = [(-.02, 0, .200, .040, .0), (.06, .004, .214, .050, .012), (.22, .010, .218, .046, .020), (.40, .006, .214, .042, .020), (.50, .002, .210, .040, .016), (.60, .002, .204, .038, .012), (.70, .006, .196, .040, .010), (.78, .010, .186, .038), (.84, .010, .168, .030), (.862, .008, .130, .020), (.870, .008, .06, .006)]
SHELL = [(-.06, -.040, .205, .012), (.02, -.052, .222, .016), (.40, -.052, .222, .016), (.60, -.048, .214, .016), (.72, -.042, .204, .016), (.80, -.036, .192, .015), (.858, -.028, .160, .012), (.875, -.022, .09, .005)]
SEATS = []
def seat(x, y, z=FLOOR + .43, panca=False):
    o1, o2 = (x * 7.31 + y * 3.77) % 1, (y * 5.13 - x * 2.9) % 1; m = Mesh('t'); b = Mesh('b')          # every seat cut from another piece of cloth
    loft(b, BACK, SE, 16, 3.0, lambda P: np.stack([P[..., 0] * 1.6 + .5 + o1, 1 - P[..., 2] * 1.6 + o2], -1)); loft(b, SHELL, GU, 12, 4.0)
    if abs(x) < .6 and not panca:                                           # grab handle on the aisle corner of the back
        s = 1 if x > 0 else -1; b.tube(crom([(-s * .200, -.050, .70), (-s * .215, -.075, .80), (-s * .190, -.080, .878), (-s * .120, -.060, .880)], 9), .011, GU, 6)
    P, Nn = rbox(0, .035, -.035, .435, .455, .125, p=4.5, n=5, m=4); P[..., 2] += .018 * np.clip((P[..., 1] - .12) / .14, 0, 1); m.grid(P, SE, np.stack([P[..., 0] * 1.6 + .5 + o2, P[..., 1] * 1.6 - P[..., 2] * 1.6 + o1], -1), Nn)
    m.box((-.185, -.17, -.125), (.185, .19, -.092), NP, skip='+z'); g_ = 1 if x < 0 else -1
    if not panca and .3 < abs(x) < .6:                                      # leg on the aisle side, the other end hangs on the wall rail
        m.box((g_ * .150 - .02, -.15, FLOOR - z), (g_ * .150 + .02, .13, -.12), NP, skip='-z +z'); m.box((g_ * .150 - .03, -.20, FLOOR - z), (g_ * .150 + .03, .20, FLOOR - z + .02), NP, skip='-z')
        P, Nn = rbox(g_ * .238, .055, .205, .042, .34, .038, p=4, n=4, m=3); m.grid(P, NP, N=Nn); m.box((g_ * .238 - .012, -.13, -.06), (g_ * .238 + .012, -.06, .20), GU)
    if panca: m.box((-.23, -.20, FLOOR - z), (.23, .20, -.10), MT, skip='-z +z -y')
    m.merge(b, mv(0, -.215, .015) @ rot('x', 16)); M('sedili' if y > 1.9 else 'sedili_b' if y > -.6 else 'sedili_c' if y > -3.4 else 'sedili_d').merge(m, mv(x, y, z)); SEATS.append((x, y - .07, z + .06, .48, 0))
# 11 rows on the left, 6 + 4 on the right (none at the middle door), rear bench of 5 = 47
YL = [round(3.70 - k * .836, 3) for k in range(11)]; YR_ = [round(4.06 - k * .836, 3) for k in range(6)]; YRb = [-2.32, -3.10, -3.88, -4.66]
for y in YL:
    for x in (-.955, -.51): seat(x, y)
for y in YR_ + YRb:
    for x in (.51, .955): seat(x, y)
for x in (-.94, -.47, 0, .47, .94): seat(x, -5.42, panca=True)
it.box((-1.14, -5.90, 1.98), (1.14, -5.64, 2.02), MT)                         # shelf behind the last row, under the rear window
# ---------------------------------------------------------------- luggage racks: perforated bottoms, reading lamps and vents on the inner edge
XR = .665; LI = M('luci_interne'); RZ_ = .13
def rack(sx, a, b):
    ra = Mesh('ra'); la = Mesh('la'); xo = round(xmur(2.585 + RZ_, .050), 3); prof = [(xo, 2.585), (xo - .085, 2.540), (.95, 2.505), (XR + .06, 2.470), (XR + .015, 2.470), (XR - .004, 2.485), (XR - .010, 2.530), (XR - .004, 2.600)]; P = np.array([[(sx * x, a, z), (sx * x, b, z)] for x, z in prof]); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))]
    uv_ = np.stack([np.repeat([[a, b]], 4, 0), np.repeat(L_[:4, None], 2, 1) / L_[3]], -1); ra.grid(P[:4], 'ec_cappelliera.dds', uv_, flip=sx < 0); ra.grid(P[3:], GR, flip=sx < 0); ra.grid(P + [0, 0, .010], MT, flip=sx > 0)
    ra.tube([(sx * (XR + .006), a + .01, 2.615), (sx * (XR + .006), b - .01, 2.615)], .012, GR, 8); xa, xb = sorted((sx * (XR - .012), sx * (xo - .012)))
    for e, f in ((a, 1), (b, -1)):                                            # end caps
        c = np.array([sx * .93, e, 2.56]); q = [np.array([sx * x, e, z]) for x, z in prof] + [np.array([sx * (XR + .03), e, 2.640]), np.array([sx * (xo - .012), e, 2.665])]
        for k in range(len(q)): ra.quad(c, q[k], q[(k + 1) % len(q)], c, MT, ((0, 0),) * 4, two=True)
        ra.box((xa, min(e, e + f * .03), 2.60), (xb, max(e, e + f * .03), 2.665), MT)
    for y in np.arange(a + .75, b - .3, 1.47): ra.box((xa, y - .012, 2.49), (xb, y + .012, 2.60), MT)
    t = np.linspace(-pi * .95, pi * .12, 9); cx = sx * (XR - .030); G_ = np.zeros((2, 9, 3))
    for i, y in enumerate((a + .12, b - .12)): G_[i] = np.stack([cx - sx * .026 * np.cos(t), np.full(9, y), 2.505 + .026 * np.sin(t)], 1)
    la.grid(G_, 'ec_plafoniera.dds', np.stack(np.meshgrid([0, 8], np.linspace(0, 1, 9), indexing='ij'), -1), flip=sx > 0)
    for y0, y1 in ((a + .06, a + .12), (b - .12, b - .06)): ra.tube([(cx, y0, 2.508), (cx, y1, 2.508)], .028, GU, 8)
    for y in (YL if sx < 0 else YR_ + YRb):                                    # service unit over each row: two reading lamps and two air nozzles
        if not a + .1 < y < b - .1: continue
        ra.box((sx * .78 - .07, y - .10, 2.455), (sx * .78 + .07, y + .10, 2.475), GU, skip='+z')
        for dx in (-.035, .035): ra.lathe([(-.010, 0), (-.010, .016), (0, .018)], (sx * .78 + dx, y + .045, 2.455), NP, 10, axis='z'); la.box((sx * .78 + dx - .012, y - .062, 2.452), (sx * .78 + dx + .012, y - .038, 2.4555), 'ec_plafoniera.dds')
    it.merge(ra, mv(0, 0, RZ_)); LI.merge(la, mv(0, 0, RZ_))
rack(-1, -5.62, YP - .020); rack(1, -5.62, D1[0] - .08)
# air duct at the back with its black grille, ceiling vent, header over the partition, door gear covers
it.box((-.60, -5.79, 2.72), (.60, -4.62, 2.93), PLG, skip='+z'); it.quad((.30, -4.618, 2.76), (-.30, -4.618, 2.76), (-.30, -4.618, 2.92), (.30, -4.618, 2.92), 'ec_bocchetta.dds')
it.box((-.15, -3.40, 2.905), (.15, -2.95, 2.97), PLG, skip='+z'); it.quad((-.12, -3.36, 2.904), (-.12, -2.99, 2.904), (.12, -2.99, 2.904), (.12, -3.36, 2.904), 'ec_bocchetta.dds')
for D, z_ in ((D1, 2.62), (D2, 2.70)): it.box((1.00, D[0] + .01, z_), (float(wz(2.78)) - .016, yside(D[1], A(2.78)) - .01, 2.78), MT)
LI.quad((-.30, 4.45, 2.945), (-.30, 5.0, 2.945), (-.12, 5.0, 2.945), (-.12, 4.45, 2.945), 'ec_plafoniera.dds', two=True)
for y, h_, z_ in ((3.0, .45, 2.966), (.6, .45, 2.966), (-1.8, .45, 2.966), (-4.35, .20, 2.888)): LI.quad((-.16, y - h_, z_), (-.16, y + h_, z_), (.16, y + h_, z_), (.16, y - h_, z_), 'ec_plafoniera.dds', two=True)       # ceiling lamps along the middle
# ---------------------------------------------------------------- roof hatches (the roof is open under them): they tilt about the rear edge
HZ_ = .085
for k, yh in enumerate(YBOT):
    m = M(f'botola_{k}'); P, Nn = rbox(0, yh, A(2.975) + HZ_, .86, .62, .075, p=8, n=5, m=3); m.grid(P, 'ec_bianco_op.dds', N=Nn); m.box((-.34, yh - .28, 2.822 + HZ_), (.34, yh + .28, 2.838 + HZ_), PLG); m.box((-.07, yh + .18, 2.800 + HZ_), (.07, yh + .205, 2.812 + HZ_), NP)
    for x in (-.06, .06): m.box((x - .01, yh + .18, 2.80 + HZ_), (x + .01, yh + .205, 2.83 + HZ_), NP)
    ctrl(f'botola_{k}', ('Botola_anteriore', 'Botola_posteriore')[k], [('rot', f'botola_{k}', 13)], (0, yh - .30, A(2.90) + HZ_), (1, 0, 0))
    for x0, y0, x1, y1 in ((-.40, yh - .34, .40, yh - .30), (-.40, yh + .30, .40, yh + .34), (-.40, yh - .30, -.36, yh + .30), (.36, yh - .30, .40, yh + .30)): it.box((x0, y0, 2.935), (x1, y1, 3.035), GR)
# luggage doors on the sides (hinged at the top) and the opening button beside the front door
for n_, c_ in VANO.items(): s_ = 1 if c_[0] > 0 else -1; ctrl(n_, 'Vano_bagagli_' + {'sx': 'sinistro', 'dx': 'destro'}[n_[10:12]] + '_' + {'ant': 'anteriore', 'post': 'posteriore', 'cen': 'centrale'}[n_[13:]], [('rot', n_, -82 * s_)], c_, (0, 1, 0))
xp = float(wz(A(1.12))); m = ctrl('pulsante_est', 'bus_doorfront0_external', [('tra', 'pt_est', -.004)], (xp, 4.615, A(1.12)), (1, 0, 0)); m.lathe([(xp + .012, 0), (xp + .011, .016), (xp, .018)], (0, 4.615, A(1.12)), RO, 14, axis='x'); M('pulsante_est_base').lathe([(xp + .006, .019), (xp + .006, .027), (xp - .002, .030)], (0, 4.615, A(1.12)), GR, 16, axis='x')
# ---------------------------------------------------------------- hand rails of the steps, poles, stop buttons, hammers, emergency valves
def palo(p, r=.018, mat=HR): it.tube(p, r, mat, 8)
RB = (D2[0] - .055, D2[1] + .055, D1[0] - .055)
for y, top, x_ in ((RB[0], FLOOR, SW), (RB[1], FLOOR, SW), (RB[2], PL, SW + .245)):     # rail rising with the steps, post at the top of the stairwell
    palo([(1.12, y, .36), (1.12, y, 1.25), (x_ + .05, y, top + .90), (x_ + .01, y, top + .90)], .018, GU); palo([(x_ + .01, y, top), (x_ + .01, y, 2.78)])
FB = []                                                     # one mesh per button, each with its own centre: the game places a switch at its mesh's centre
for sx, y in [(-1, y) for y in (2.12, -.69, -3.44)] + [(1, y) for y in (2.10, -3.48)]: lo, hi = sorted((sx * 1.150, sx * 1.180)); T_m = muro(sx, y, 2.06); FE = ctrl(f'pulsanti_fermata_{len(FB)}', 'door_haltewunsch', (), (T_m @ [sx * 1.165, y, 2.06, 1])[:3], (1, 0, 0)); FB.append(FE); t_ = Mesh('t'); t_.box((lo, y - .028, 2.00), (hi, y + .028, 2.12), NP, scale=None, mats={'-x' if sx > 0 else '+x': 'ec_fermata.dds'}); FE.merge(t_, T_m)
for y, x_, z_ in ((RB[0], SW, FLOOR), (RB[1], SW, FLOOR), (RB[2], SW + .245, PL)): FE = ctrl(f'pulsanti_fermata_{len(FB)}', 'door_haltewunsch', (), (x_ - .021, y, z_ + .82), (1, 0, 0)); FB.append(FE); FE.box((x_ - .030, y - .03, z_ + .76), (x_ - .012, y + .03, z_ + .88), NP, scale=None, mats={'-x': 'ec_fermata.dds'})
def scritta(sx, x, y, z, w, h, k, x1=None): x1 = x if x1 is None else x1; q = [(x, y - w, z), (x, y + w, z), (x1, y + w, z + h), (x1, y - w, z + h)]; it.quad(*(q if sx < 0 else [q[1], q[0], q[3], q[2]]), 'ec_targhette.dds', tile(k, 4, 2))     # sticker on a side, read from inside
for sx, y in ((-1, 2.12), (-1, -3.44), (1, 2.10), (1, -3.48), (-1, -.69)):     # emergency hammers on the pillars
    lo, hi = sorted((sx * 1.172, sx * 1.150)); t_ = Mesh('t'); t_.box((lo, y - .035, 2.28), (hi, y + .035, 2.46), RO); t_.tube([(sx * 1.140, y, 2.29), (sx * 1.140, y, 2.45)], .010, NP, 6); t_.box((sx * 1.140 - .012, y - .03, 2.425), (sx * 1.140 + .012, y + .03, 2.45), GR); it.merge(t_, muro(sx, y, 2.37))
for sx, y, k in ((-1, .80, 0), (1, .70, 0), (-1, 3.20, 1), (1, 3.20, 1), (-1, -2.60, 1), (1, -2.60, 1)): scritta(sx, sx * xmur(1.86, .028), y, 1.86, .10, .10, k, sx * xmur(1.96, .028))
it.quad((.10, -5.80, 1.70), (-.10, -5.80, 1.70), (-.10, -5.80, 1.80), (.10, -5.80, 1.80), 'ec_targhette.dds', tile(0, 4, 2))
for k, (D, nm) in enumerate(((D1, 'anteriore'), (D2, 'centrale'))):            # emergency opening valves beside the doors
    y = D[0] - .10; T_m = muro(1, y, 2.355); t_ = Mesh('t'); t_.box((1.150, y - .055, 2.30), (1.167, y + .055, 2.41), GI); it.merge(t_, T_m); scritta(1, xmur(2.30, .086), y - .20, 2.30, .08, .08, 2, xmur(2.38, .086))
    m = ctrl(f'valvola_{k}', f'Emergenza_porta_{nm}', [('rot', f'valvola_{k}', 80)], (T_m @ [1.150, y, 2.355, 1])[:3], (-1, 0, 0)); t_ = Mesh('t'); t_.lathe([(1.132, 0), (1.132, .016), (1.150, .020)], (0, y, 2.355), NP, 12, axis='x'); t_.box((1.120, y - .010, 2.315), (1.135, y + .010, 2.395), RO); m.merge(t_, T_m)
# ticket validator at the top of the front steps
palo([(.40, 4.62, PL), (.40, 4.62, PL + .66)], .02); VB = M('obliteratrice'); P, Nn = rbox(.40, 4.64, PL + .80, .17, .12, .30, p=7, n=5, m=5); VB.grid(P, GR, N=Nn); VB.quad((.475, 4.7015, PL + .675), (.325, 4.7015, PL + .675), (.325, 4.7015, PL + .925), (.475, 4.7015, PL + .925), 'ec_obliteratrice.dds'); ctrl('obliteratrice', 'Obliteratrice')
# ---------------------------------------------------------------- partition behind the driver
it.box((-1.20, YP - .015, PL), (-.36, YP + .015, FLOOR + .88), PLG, skip='-z')
zs_ = [FLOOR + .88] + [z for z in ZW_ if FLOOR + .88 + 1e-4 < z < 2.86] + [2.86]; xo_ = [-xmur(min(z, ZT), .045 + (.03 if z > ZT else 0)) for z in zs_]        # upper part: its outer edge leans with the side
for k_ in range(len(zs_) - 1):
    for y, f in ((YP - .015, -1), (YP + .015, 1)): q = [(xo_[k_], y, zs_[k_]), (-.36, y, zs_[k_]), (-.36, y, zs_[k_ + 1]), (xo_[k_ + 1], y, zs_[k_ + 1])]; qo(it, q, (0, f, 0), 'ec_soffitto.dds', [(p_[0], p_[2]) for p_ in q])
qo(it, [(-.36, YP - .015, FLOOR + .88), (-.36, YP + .015, FLOOR + .88), (-.36, YP + .015, 2.86), (-.36, YP - .015, 2.86)], (1, 0, 0), 'ec_soffitto.dds')
it.box((-1.20, YP - .020, FLOOR + .865), (-.36, YP + .020, FLOOR + .89), MT); palo([(-.345, YP, PL), (-.345, YP, 2.90)], .022, GU)
it.quad((-.72, YP - .018, FLOOR + 1.09), (-.51, YP - .018, FLOOR + 1.09), (-.51, YP - .018, FLOOR + 1.39), (-.72, YP - .018, FLOOR + 1.39), 'ec_avvisi.dds', ((0, 0), (.5, 0), (.5, 1), (0, 1))); it.quad((-1.02, YP - .018, FLOOR + 1.16), (-.81, YP - .018, FLOOR + 1.16), (-.81, YP - .018, FLOOR + 1.31), (-1.02, YP - .018, FLOOR + 1.31), 'ec_avvisi.dds', ((.5, .5), (1, .5), (1, 1), (.5, 1)))
it.box((-.46, YP + .015, FLOOR + .64), (-.37, YP + .11, FLOOR + 1.06), NP); it.box((-.45, YP + .11, FLOOR + .70), (-.38, YP + .135, FLOOR + .88), GR); it.tube([(-1.02, YP + .08, PL + .02), (-1.02, YP + .08, PL + .40), (-1.02, YP + .08, PL + .46)], [.062, .062, .022], RO, 12); it.tube([(-1.02, YP + .08, PL + .46), (-1.02, YP + .08, PL + .52)], .018, NP, 8)
