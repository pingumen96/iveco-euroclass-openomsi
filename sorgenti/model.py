"""Iveco 380 EuroClass H 12 m (linea) - model built from scratch. Writes Model/*.o3d"""
import sys, os
from geo import *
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
D1 = (4.87, 5.72); D2 = (-1.90, -.95); DZ = (A(.30), A(2.62))
ZTOP, PX = 3.30, 320                                                   # livery atlas: top of the picture, pixels per metre
def lerp(z, *kv): return np.interp(z + Z0, [k for k, _ in kv], [v for _, v in kv])
def wz(z): return lerp(z, (.30, 1.235), (.42, 1.25), (1.83, 1.25), (2.80, 1.215), (2.86, 1.21))
def yfz(z): return lerp(z, (.30, 5.90), (.36, 5.975), (.45, 6.0), (.84, 6.0), (.88, 5.975), (1.02, 5.968), (1.28, 5.962), (1.45, 5.95), (1.57, 5.935), (2.20, 5.80), (2.86, 5.64))
def yrz(z): return lerp(z, (.30, -5.91), (.36, -5.975), (.45, -6.0), (.62, -6.0), (.66, -5.975), (1.30, -5.968), (2.86, -5.95))
def front_y(x, w, yf, d=DF): return yf - d * (1 - (1 - min(1, abs(x) / w) ** PF) ** (1 / PF))
def rear_y(x, w, yr, d=DR): return yr + d * (1 - (1 - min(1, abs(x) / w) ** PR) ** (1 / PR))
def smooth(t): t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)

WINL = [(-5.70, -4.77), (-4.69, -3.48), (-3.40, -2.17), (-2.09, -.73), (-.65, .80), (.88, 2.08), (2.16, 3.63)]      # left (driver's side)
WINR = [(-5.70, -4.96), (-4.88, -3.60), (-3.52, -2.26), (-2.18, -1.98), (-.87, -.66), (-.58, .68), (.76, 2.06), (2.14, 3.62)]     # right
WPAN = (3.72, 4.80); WIND = (4.93, 5.58)      # big window above the front wheel (both sides), glass of the driver's door
ZW = (A(1.83), A(2.80)); ZH = (A(2.50), A(2.53)); ZD = (A(1.83), A(2.62)); ZT = A(2.86)
def warp(z, y):
    """the band between the belt and the window sill drops towards the front: curved sill of the big window, low glass of the doors"""
    s = smooth((y - 3.74) / .70) * (1 - smooth((y - 5.62) / .18))
    return z if not (A(1.28) < z <= A(1.83) + 1e-6) else A(1.28) + (z - A(1.28)) * (1 - s * .31 / .55)
xf = [W * v for v in (0, .12, .25, .40, .55, .68, .78, .86, .92, .950, .975, .988, .996)]
xr = [W * v for v in (0, .2, .4, .6, .75, .847, .90, .94, .97, .985, .995)]
ys = {-5.85, 5.80, -5.0, -4.2, 4.30, 4.55, 5.20, 5.62}
VANI = {('L', 0): (-2.08, -.46), ('L', 1): (-.44, 1.16), ('L', 2): (1.18, 2.78), ('R', 0): (-.86, .94), ('R', 1): (.96, 2.78)}; ZV = A(1.15)
for a, b in WINL + WINR + [WPAN, WIND, D1, D2] + list(VANI.values()): ys |= {a, b}
for ax in (AX0, AX1):
    ys |= {ax - RA, ax + RA, ax - RA * .9995, ax + RA * .9995} | {ax + RA * cos(radians(t)) for t in range(12, 180, 12)}
ys |= set(np.arange(3.80, 4.80, .10))
ys = np.array(sorted(ys)); keep = [0]
for i in range(1, len(ys)):
    if ys[i] - ys[keep[-1]] > 2e-4: keep.append(i)
ys = ys[keep]
NR, NS, NF = len(xr), len(ys), len(xf); NH = NR + NS + NF
zl = [A(v) for v in (.30, .36, .45, .62, .66, .84, .88, 1.02, 1.15, 1.22, 1.28, 1.42, 1.57, 1.70, 1.83, 2.00, 2.20, 2.38, 2.50, 2.53, 2.62, 2.72, 2.80, 2.86)]; NZ = len(zl)
th = [radians(t) for t in (12, 24, 36, 48, 60, 72, 82, 90)]; RF = .75; RI, RH = .20, .20     # roof: rounding over the windscreen (the front dome), width and height of the side rounding
def dome(y): return float(np.interp(y, (-4.10, -3.60, 3.55, 4.35), (.105, RH, RH, .29)))      # lower where the raised tail covers it, higher over the driver
def domei(y): return float(np.interp(y, (-4.10, -3.60, 4.20, 5.20), (.10, .16, .16, .24)))      # ceiling
def archz(y):
    for ax in (AX0, AX1):
        if abs(y - ax) < RA * .9998: return ZCB + sqrt(max(0, RA ** 2 - (y - ax) ** 2))
    return zl[0] + .16 * float(np.clip((-4.6 - y) / 1.4, 0, 1)) + .05 * float(np.clip((y - 4.3) / 1.7, 0, 1))      # departure and approach angles (8 degrees)
ZR0, ZF0 = A(.46), A(.35)
def half(j, RI=RI, dome=dome):
    """right half outline, rear centre -> front centre, at level j"""
    if j < NZ: z = zl[j]; k = kf = 0; zz = z
    else: t = th[j - NZ]; k = RI * (1 - cos(t)); kf = RF * (1 - cos(t)); zz = ZT; z = None
    w, f, r = wz(zz) - k, yfz(zz) - kf * 1.25, yrz(zz); out = []; sc = w / W; hz = (lambda y: z) if j < NZ else (lambda y: ZT + dome(y) * sin(t))
    lift = lambda zq, z0: zq if zq >= A(1.28) else z0 + (zq - zl[0]) / (A(1.28) - zl[0]) * (A(1.28) - z0)
    for x in xr: out.append((x * sc, rear_y(x * sc, w, r), lift(z, ZR0) if j < NZ else hz(-5.9)))
    for y in ys:
        yy = float(np.clip(y, r + DR + .002, f - DF - .002)) if j >= NZ else y; zb = archz(y)
        zv = hz(yy) if j >= NZ else warp(z, y) if z >= A(1.28) else zb + (z - zl[0]) / (A(1.28) - zl[0]) * (A(1.28) - zb)
        out.append((wz(zv) if j < NZ else w, yy, zv))
    for x in xf[::-1]: out.append((x * sc, front_y(x * sc, w, f), lift(z, ZF0) if j < NZ else hz(5.9)))
    return out
J = NZ + len(th)
def anello(**k):
    """full ring of points, closed at rear centre, with its normals"""
    H = np.array([half(j, **k) for j in range(J)]).transpose(1, 0, 2); G = np.concatenate([H, (H * [-1, 1, 1])[::-1][1:]]); n = len(G)          # [i, j, 3]
    di = np.gradient(G, axis=0); di[0] = di[-1] = G[1] - G[-2]; dj = np.gradient(G, axis=1); dj[:, NZ - 1] = G[:, NZ] - G[:, NZ - 2]; N = np.cross(di, dj)
    for i in range(n):                                       # arch columns: use the plain side normal
        if NR <= (i if i < NH else n - 1 - i) < NR + NS: N[i, :NZ] = [(1 if i < NH else -1, 0, .02)] * NZ
    return H, G, N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
H, G, N = anello(); NI = len(G); _, GI, NN_ = anello(RI=.30, dome=domei)         # outside, ceiling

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
def cell(i, j):
    """what a cell of the shell is: body / glass name / door hole / hopper bar"""
    k, n, right = zone(i)
    if j >= NZ - 1: return 'body'
    z0, z1 = zl[j], zl[j + 1]
    if k == 'side':
        y0, y1 = ys[n], ys[n + 1]
        for (q, m), R_ in VANI.items():
            if (q == 'R') == right and inr(y0, y1, R_) and inr(z0, z1, (A(.30), ZV)): return f'vano_{q}{m}'
        if right:
            for D in (D1, D2):
                if inr(y0, y1, D) and inr(z0, z1, DZ): return 'door'
        for w in (WINR if right else WINL):
            if inr(y0, y1, w) and inr(z0, z1, ZW): return 'bar' if inr(z0, z1, ZH) else 'gside'
        if inr(y0, y1, WPAN) and inr(z0, z1, ZW): return 'gside'
        if not right and inr(y0, y1, WIND) and inr(z0, z1, ZD): return 'gscorre' if y0 < 5.20 - 1e-3 else 'gside'
    if k == 'front' and n <= 7 and inr(z0, z1, (A(1.57), A(2.86))): return 'gfront'
    if k == 'rear' and n <= 4 and inr(z0, z1, (A(2.00), A(2.72))): return 'grear'
    return 'body'
C = [[cell(i, j) for j in range(J - 1)] for i in range(NI - 1)]
T_ = .055; Q = GI - NN_ * T_; Q[..., 2] = np.where(GI[..., 2] > ZT + .001, GI[..., 2] - .045, GI[..., 2])
def emit(mesh, cells, surf, nrm, uvf, mat, flip=False):
    """shared-vertex patch from grid cells"""
    idx = {}; P = []; Nn = []; T = []
    for i, j in cells:
        q = []
        for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
            if (a, b) not in idx: idx[a, b] = len(P); P.append(surf[a, b]); Nn.append(nrm[a, b])
            q.append(idx[a, b])
        T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    if not P: return
    P = np.array(P); Nn = np.array(Nn); T = np.array(T)
    if flip: T = T[:, ::-1]; Nn = -Nn
    mesh.add(P, Nn, uvf(P), T, mat)
allc = [(i, j) for i in range(NI - 1) for j in range(J - 1)]
def sect(i):
    k, n, r = zone(i)
    if k == 'front' and n >= NF - 5: return 'side', r
    if k == 'rear' and n >= NR - 3: return 'side', r
    return k, r
def group(test):
    g = {}
    for i, j in allc:
        if test(i, j): k, r = sect(i); g.setdefault('roof' if j >= NZ + 2 else (k + ('R' if r else 'L') if k == 'side' else k), []).append((i, j))
    return g
UVF = {'sideR': lambda p: uv_side(p, True), 'sideL': lambda p: uv_side(p, False), 'front': lambda p: uv_end(p, True), 'rear': lambda p: uv_end(p, False), 'roof': uv_roof}
# the ring runs rear -> right -> front: di x dj points outward
for g, c in group(lambda i, j: C[i][j] in ('body', 'bar')).items(): emit(M('carrozzeria'), c, G, N, UVF[g], BODY)
VANO = {}; NOMI_VANO = {('L', 0): 'sx_post', ('L', 1): 'sx_cen', ('L', 2): 'sx_ant', ('R', 0): 'dx_post', ('R', 1): 'dx_ant'}
for (q, m), R_ in VANI.items():                                  # door with its inner face, and the dark bay behind it (under the floor, across the bus)
    c = [(i, j) for i, j in allc if C[i][j] == f'vano_{q}{m}']; n_ = 'sportello_' + NOMI_VANO[q, m]; emit(M(n_), c, G, N, UVF['side' + q], BODY); emit(M(n_), c, G - N * .022, N, lambda p: p[..., 1:] * 2, 'ec_grigio.dds', flip=True); sx = 1 if q == 'R' else -1; x_ = sx * float(wz(ZV)); VANO[n_] = (x_, sum(R_) / 2, ZV)
    xa, xb, ya, yb, za, zb_ = sorted((sx * .02, sx * 1.235)) + list(R_) + [A(.33), A(1.13)]
    for P_ in (((xa, ya, za), (xb, ya, za), (xb, yb, za), (xa, yb, za)), ((xa, yb, zb_), (xb, yb, zb_), (xb, ya, zb_), (xa, ya, zb_)), ((xa, ya, za), (xa, ya, zb_), (xb, ya, zb_), (xb, ya, za)), ((xa, yb, za), (xb, yb, za), (xb, yb, zb_), (xa, yb, zb_)), *([((xa, ya, za), (xa, yb, za), (xa, yb, zb_), (xa, ya, zb_))] if sx > 0 else [((xb, yb, za), (xb, ya, za), (xb, ya, zb_), (xb, yb, zb_))])): M('vani').quad(*P_, 'ec_montante.dds', two=True)
    for yv in (R_[0] + .30, R_[1] - .30): M('vani').box((xa, yv - .012, za), (xb, yv + .012, za + .008), 'ec_grigio.dds', skip='-z')
iw = lambda p: np.stack([p[..., 1] + p[..., 0], 1 - p[..., 2]], -1); ic = lambda p: np.stack([p[..., 1], p[..., 0]], -1)
for tx_, te_ in ((INT, lambda i, j: zl[j] < A(1.80) and C[i][j] == 'body'), ('ec_montante.dds', lambda i, j: zl[j] >= A(1.80) or C[i][j] == 'bar')): emit(M('interno'), [(i, j) for i, j in allc if C[i][j] in ('body', 'bar') and .90 < zl[min(j, NZ - 1)] < ZT - .001 and zone(i)[0] != 'front' and te_(i, j)], Q, N, iw, tx_, flip=True)
emit(M('interno'), [(i, j) for i, j in allc if zone(i)[0] == 'front' and C[i][j] == 'body' and .90 < zl[min(j, NZ - 1)] < ZT - .001], Q, N, iw, BLK, flip=True)
emit(M('interno'), [(i, j) for i, j in allc if j >= NZ - 1 and C[i][j] == 'body'], Q, N, ic, 'ec_soffitto.dds', flip=True)
gin = G - N * .006; pg = lambda p: np.stack([(1.30 - p[..., 0]) / 2.60, (A(2.95) - p[..., 2]) / 1.44], -1); pl = lambda p: np.stack([p[..., 1] * .4 + p[..., 0] * .4, 1 - p[..., 2] * .4], -1)
for g, mname in (('gside', 'vetri'), ('gscorre', 'finestrino'), ('gfront', 'parabrezza'), ('grear', 'vetri')):
    c = [(i, j) for i, j in allc if C[i][j] == g]
    tx = 'ec_vetro_ant.dds' if g == 'gfront' else 'ec_vetro.dds'
    off_ = .014 if g == 'gscorre' else 0; emit(M(mname + '_est'), c, gin - N * off_, N, pg if g == 'gfront' else pl, tx); emit(M(mname + '_int'), c, G - N * (.012 + off_), N, pl, 'ec_vetro_int.dds', flip=True)
# rain: a film on each side of the bus, both faces of the glass in one mesh (the scripts fade it in, the game draws its own drops on it)
FILM = lambda p: np.stack([p[..., 1] + p[..., 0], 2 - p[..., 2]], -1)
for nm, te_ in (('pioggia_ant', lambda i, j: C[i][j] == 'gfront'), ('pioggia_fin', lambda i, j: C[i][j] == 'gscorre'), ('pioggia_post', lambda i, j: C[i][j] == 'grear'), ('pioggia_sx', lambda i, j: C[i][j] == 'gside' and not zone(i)[2]), ('pioggia_dx', lambda i, j: C[i][j] == 'gside' and zone(i)[2])):
    c = [(i, j) for i, j in allc if te_(i, j)]; off_ = .014 if nm == 'pioggia_fin' else 0; t_ = 'ec_pioggia.dds'
    emit(M(nm), c, G - N * (off_ - (.004 if off_ else .003)), N, FILM, t_); emit(M(nm), c, G - N * (.016 + off_), N, FILM, t_, flip=True)
# reveals between outer and inner skins
hole = lambda i, j: C[i][j] not in ('body', 'bar')
for i, j in allc:
    if not hole(i, j): continue
    for (di_, dj_), (a, b) in {(-1, 0): ((i, j), (i, j + 1)), (1, 0): ((i + 1, j + 1), (i + 1, j)), (0, -1): ((i + 1, j), (i, j)), (0, 1): ((i, j + 1), (i + 1, j + 1))}.items():
        ni, nj = (i + di_) % (NI - 1), j + dj_
        if nj < 0 or (nj < J - 1 and hole(ni, nj) and C[ni][nj] == C[i][j]): continue
        M('interno').quad(G[a], G[b], Q[b], Q[a], BLK)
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
P, ap = cap(top, .02); capgrid(M('carrozzeria'), P, ap, BODY, uv_roof(P), -(np.broadcast_to(np.array([0, 0, 1.0]), P.shape) + P * [.12, 0, 0]), True)
P, ap = cap(topi, .0); capgrid(M('interno'), P, ap, 'ec_soffitto.dds', ic(P), np.broadcast_to(np.array([0, 0, -1.0]), P.shape))

# ---------------------------------------------------------------- helpers on the surface
def S(side, a, z, off=0.0):
    """point + normal: side 'F'/'B' a=x, 'R'/'L' a=y"""
    w, yf, yr = wz(z), yfz(z), yrz(z)
    if side in 'FB':
        f = (lambda x: front_y(x, w, yf)) if side == 'F' else (lambda x: rear_y(x, w, yr))
        e = 1e-3; t = (f(min(a + e, w - 1e-4)) - f(max(a - e, 1e-4 - w))) / (min(a + e, w - 1e-4) - max(a - e, 1e-4 - w)); g = 1 if side == 'F' else -1
        n = np.array([-t * g, g, 0.0]); n /= np.linalg.norm(n); p = np.array([a, f(a), z])
    else: n = np.array([1.0 if side == 'R' else -1.0, 0, 0]); p = np.array([n[0] * w, a, z])
    return p + n * off, n
def patch(mesh, side, a0, a1, z0, z1, off, mat, uv=None, n=8, m=2, edge=True):
    """curved sticker; u runs left->right as seen from outside"""
    if side in 'FL': a0, a1 = a1, a0
    P = np.zeros((n + 1, m + 1, 3)); Nn = np.zeros_like(P); al = np.linspace(a0, a1, n + 1)
    if side in 'FB':
        fa = np.linspace(a0, a1, 400); q = np.array([S(side, a, (z0 + z1) / 2)[0][:2] for a in fa]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; al = np.interp(np.linspace(0, L[-1], n + 1), L, fa)
    for i, a in enumerate(al):
        for j, z in enumerate(np.linspace(z0, z1, m + 1)): P[i, j], Nn[i, j] = S(side, a, z, off)
    u0, v0, u1, v1 = uv or (0, 0, 1, 1)
    UV = np.stack(np.meshgrid(np.linspace(u0, u1, n + 1), np.linspace(v1, v0, m + 1), indexing='ij'), -1)
    mesh.grid(P, mat, UV, Nn)
    if edge and off > .004:
        for Ae, B in ((P[:, 0], 1), (P[:, -1], -1)):
            b = Ae - Nn[:, 0] * off
            for i in range(n): q = (Ae[i], b[i], b[i + 1], Ae[i + 1]); mesh.quad(*(q if B > 0 else q[::-1]), BLK)
        for A_, Nk, B in ((P[0], Nn[0], 1), (P[-1], Nn[-1], -1)):
            b = A_ - Nk * off
            for j in range(m): q = (b[j], A_[j], A_[j + 1], b[j + 1]); mesh.quad(*(q if B < 0 else q[::-1])[::-1], BLK)
# outline of the black windscreen surround (right half, bottom to top) for the paint: the glass area of the shell grown by 3 cm
_e = xf[8] + .03
BOCCA = [(x, front_y(x, float(wz(A(1.54))), float(yfz(A(1.54)))), A(1.54)) for x in np.linspace(0, _e, 6)] + [(float(wz(A(z))) * _e / W, front_y(float(wz(A(z))) * _e / W, float(wz(A(z))), float(yfz(A(z)))), A(z)) for z in np.linspace(1.54, 2.89, 8)] + [(x, front_y(x, float(wz(A(2.89))), float(yfz(A(2.89)))), A(2.89)) for x in np.linspace(_e, 0, 6)]
# ---------------------------------------------------------------- exterior details
ext = M('esterni')
# headlamps: rectangular unit in the panel above the bumper (lamp inside, indicator outside), fog lamp recesses in the bumper, rear clusters 3 x 2 at the bumper
# measured on the photo of Cotral 5042 (scale from the 2.50 m of the bumper): unit .83-1.01 m above ground, lamp .80-1.06 m from the axis, indicator 1.06-1.20 m
HX = (.800, 1.200); HZ = (A(.830), A(1.010)); RX = (.640, 1.180); RZ = (A(.640), A(.920)); FGX = (.860, 1.050); FGZ = (A(.430), A(.520))
_fa = np.linspace(*HX, 600); _q = np.array([S('F', a, (HZ[0] + HZ[1]) / 2)[0][:2] for a in _fa]); _L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_q, axis=0), axis=1))]; LH = float(_L[-1]); SX = lambda x: float(np.interp(x, _fa, _L))
FARO = dict(L=LH, H=HZ[1] - HZ[0], z1=HZ[1] + Z0, **{k: SX(x) for k, x in dict(pan=.800, l0=.815, l1=1.050, i0=1.062, i1=1.190).items()})
FRONTI = {1: [(y, A(1.05)) for y in (4.30, 2.86, .00, -2.10, -5.40)], -1: [(y, A(1.05)) for y in (4.30, 2.86, -.10, -2.10, -5.40)]}        # amber side marker lamps along the belt
def HL(sx, x0, x1, z0, z1, mesh, off=.010, tex='ec_fari_ant_on.dds', n=10, edge=False):
    """piece of the headlamp unit between two distances from the axis; the picture is drawn in metres along the surface"""
    u0, u1 = SX(x0) / LH, SX(x1) / LH; v0, v1 = (HZ[1] - A(z1)) / (HZ[1] - HZ[0]) / 2, (HZ[1] - A(z0)) / (HZ[1] - HZ[0]) / 2
    patch(M(mesh), 'F', *sorted((sx * x0, sx * x1)), A(z0), A(z1), off, tex, (u0, v0, u1, v1) if sx < 0 else (u1, v0, u0, v1), n=n, edge=edge)
MX, MXZ = {1: (4.62, A(1.12)), -1: (4.62, A(1.12))}, .045
for sx in (-1, 1):
    HL(sx, *HX, .830, 1.010, 'esterni', .008, 'ec_fari_ant.dds', 20, True)
    patch(ext, 'F', *sorted((sx * FGX[0], sx * FGX[1])), *FGZ, .002, 'ec_fari_ant.dds', (0, .5, .4, 1) if sx < 0 else (.4, .5, 0, 1), n=6, edge=False)
    patch(ext, 'B', *sorted((sx * RX[0], sx * RX[1])), *RZ, .010, 'ec_fari.dds', (.75, .5, .5, 1) if sx < 0 else (.75, .5, 1.0, 1), n=10)
    for y, z in FRONTI[sx]: patch(ext, 'R' if sx > 0 else 'L', y - .04, y + .04, z - .018, z + .018, .022, 'ec_fari.dds', (.76, .01, .99, .09), n=1, m=1)
    y, z = MX[sx]; patch(ext, 'R' if sx > 0 else 'L', y - MXZ, y + MXZ, z - .022, z + .022, .022, 'ec_fari.dds', (.76, .01, .99, .09), n=1, m=1)
def RL(sx, c0, c1, r0, r1, mesh):
    """lit cells of a rear cluster: columns c0..c1 of 3 from the inside, rows r0..r1 of 2 from the bottom"""
    xa, xb = RX[0] + (RX[1] - RX[0]) * c0 / 3, RX[0] + (RX[1] - RX[0]) * c1 / 3; za, zb = RZ[0] + (RZ[1] - RZ[0]) * r0 / 2, RZ[0] + (RZ[1] - RZ[0]) * r1 / 2
    b_ = .5 if sx < 0 else .75; ua, ub = b_ + .25 * c0 / 3, b_ + .25 * c1 / 3; va, vb = 1 - .5 * r1 / 2, 1 - .5 * r0 / 2
    patch(M(mesh), 'B', *sorted((sx * xa, sx * xb)), za, zb, .013, 'ec_fari_on.dds', (ub, va, ua, vb) if sx < 0 else (ua, va, ub, vb), n=4, edge=False)
for sx, q in ((-1, 'sx'), (1, 'dx')):
    HL(sx, .815, 1.050, .845, .995, 'luce_anabb'); HL(sx, .815, .925, .845, .995, 'luce_fern', .012); HL(sx, .945, 1.040, .848, .875, 'luce_pos', .013, n=3); HL(sx, 1.062, 1.190, .845, .995, 'luce_freccia_' + q, n=6)
    RL(sx, 2, 3, 0, 2, 'luce_freccia_' + q); RL(sx, 1, 2, 1, 2, 'luce_stop'); RL(sx, 0, 1, 1, 2, 'luce_pos'); RL(sx, 1, 2, 0, 1, 'luce_pos')       # amber outside / brake / tail / tail
    RL(sx, 0, 1, 0, 1, 'luce_retro' if sx > 0 else 'luce_nebbia')
    for y, z in FRONTI[sx]: patch(M('luce_pos'), 'R' if sx > 0 else 'L', y - .04, y + .04, z - .018, z + .018, .025, 'ec_fari_on.dds', (.76, .01, .99, .09), n=1, m=1, edge=False)
    y, z = MX[sx]; patch(M('luce_freccia_' + q), 'R' if sx > 0 else 'L', y - MXZ, y + MXZ, z - .022, z + .022, .025, 'ec_fari_on.dds', (.76, .01, .99, .09), n=1, m=1, edge=False)
# roof marker lamps over the windscreen
_rp = np.concatenate([G[:, NZ - 1:].reshape(-1, 3), cap(top, .02)[0].reshape(-1, 3)]); roofz = lambda x, y: float(_rp[np.hypot(_rp[:, 0] - x, _rp[:, 1] - y).argsort()[:3], 2].mean())
for x in (-.90, .90): z_ = roofz(x, 5.05); ext.box((x - .032, 5.025, z_ - .02), (x + .032, 5.075, z_ + .026), BLK)
# plates: 360 x 110 mm in front (low on the bumper), 520 x 110 mm behind between the lamps; the coloured bands sit in the picture of the marks
for sd, k, hw, tw in (('F', A(.395), .180, .128), ('B', A(.780), .260, .213)):
    patch(ext, sd, -hw - .006, hw + .006, k - .061, k + .061, .006, BLK, n=4); u = (0, .0, 1, .5) if sd == 'F' else (0, .5, 1, 1)
    patch(M('targa'), sd, -hw, hw, k - .055, k + .055, .010, 'ec_targa.dds', u, n=4, edge=False)
    patch(M('targa_txt_' + sd.lower()), sd, -tw, tw, k - .042, k + .042, .013, 'ec_testo.dds', n=4, edge=False)
# marks: one picture per livery (4096 x 2048), drawn in metres on these areas
DEC = {'F': ('F', -1.15, 1.15, .860, 1.560, 0, 0, 2000, 609, .0035, 24, 16), 'B': ('B', -1.15, 1.15, .950, 1.980, 2060, 0, 3968, 855, .004, 12, 3),
       'R': ('R', -.95, 4.80, 1.29, 1.83, 0, 870, 4050, 1275, .004, 1, 1), 'L': ('L', -.95, 4.80, 1.29, 1.83, 0, 1285, 4050, 1690, .004, 1, 1),
       'TR': ('R', -5.80, -.97, 1.29, 1.83, 0, 1700, 2020, 1910, .004, 1, 1), 'TL': ('L', -5.80, -.97, 1.29, 1.83, 2040, 1700, 4060, 1910, .004, 1, 1),
       'PF': ('F', -.180, .180, .340, .450, 0, 1922, 392, 2042, .0115, 4, 2), 'PB': ('B', -.260, .260, .725, .835, 420, 1922, 987, 2042, .0115, 4, 2)}
for k, (sd, a0, a1, z0, z1, x0, y0, x1, y1, of, n, m) in DEC.items(): patch(M('decalc'), sd, a0, a1, A(z0), A(z1), of, 'ec_decal.dds', (x0 / 4096, y0 / 2048, x1 / 4096, y1 / 2048), n=n, m=m, edge=False)
# fleet number: place and colour follow the livery (variable ec_num_pos)
NUM = {'0': (.64, .98, 1.060, 1.180), '1': (-.98, -.64, 1.060, 1.180), '2': (-.98, -.64, 1.060, 1.180), '3': (.70, 1.00, 1.080, 1.170), '4': (.64, .98, 1.060, 1.180), '5': (.24, .58, .450, .530)}      # x > 0 is on the left as seen from the front
for k, (x0, x1, z0, z1) in NUM.items(): patch(M('numero_' + k), 'F', x0, x1, A(z0), A(z1), .006, 'ec_testo.dds', n=6, m=3, edge=False)
for k in '01234': patch(M('numero_' + k), 'B', .48, .92, A(1.580), A(1.700), .006, 'ec_testo.dds', n=3, edge=False)
# three slots under the windscreen, engine air on the left of the tail, louvre band at the back of the raised tail
for x0 in (-.48, -.12, .24): patch(ext, 'F', x0, x0 + .21, A(1.272), A(1.322), .002, BLK, n=3, m=1, edge=False)
for z0, z1 in ((.70, .88), (1.00, 1.18)): patch(ext, 'L', -5.70, -4.75, A(z0), A(z1), .004, 'ec_griglia.dds', (0, 0, 1, .75), n=1, m=1)
# raised rear roof (cooling pod), height 3.265 m, full width, louvres across its back
def wp(z): t = np.clip((z - ZT) / .405, 0, 1); return float(wz(ZT)) - .16 * (1 - sqrt(1 - t ** 3.6))
ZP = [A(v) for v in (2.86, 2.92, 2.98, 3.03, 3.08, 3.13, 3.18, 3.22, 3.245, 3.26, 3.265)]
YP = lambda z: lerp(z, (2.86, -3.40), (3.00, -3.45), (3.05, -3.58), (3.10, -3.72), (3.18, -3.88), (3.24, -3.99), (3.265, -4.06))
xp = [0, .25, .5, .7, .82, .90, .95, .98, .995]; sy = np.linspace(0, 1, 14)
def podring(z):
    w, yr = wp(z), float(yrz(ZT)) + .06 * (1 - sqrt(max(0, 1 - np.clip((z - A(3.18)) / .085, 0, 1) ** 2))); yf = YP(z); o = [(x * w, rear_y(x * w, w, yr) - .006 * (1 - x ** 6), z) for x in xp]; a, b = yr + DR + .01, yf - .13
    o += [(w, a + (b - a) * t, z) for t in sy]; o += [(x * w, yf - .12 * (1 - (1 - x ** 3) ** (1 / 3)), z) for x in xp[::-1]]; return o
Hp = np.array([podring(z) for z in ZP]).transpose(1, 0, 2); Gp = np.concatenate([Hp, (Hp * [-1, 1, 1])[::-1][1:]]); ni = len(Gp); di = np.gradient(Gp, axis=0); di[0] = di[-1] = Gp[1] - Gp[-2]; Np = np.cross(di, np.gradient(Gp, axis=1)); Np /= np.maximum(np.linalg.norm(Np, axis=2, keepdims=True), 1e-9); nh = len(Hp)
g = {}
for i in range(ni - 1):
    ih = i if i < nh - 1 else ni - 2 - i; r_ = i < nh - 1
    for j in range(len(ZP) - 1):
        if j < 2 and ih >= len(xp) + len(sy) + 2: continue                   # under the roof skin: would show below the ceiling
        k = 'rear' if ih < 6 else 'roof' if ih >= len(xp) + len(sy) - 1 or j >= 7 else 'sideR' if r_ else 'sideL'; g.setdefault(k, []).append((i, j))
for k, c in g.items(): emit(M('carrozzeria'), c, Gp, Np, UVF[k], BODY)
K_ = 8; s_ = np.linspace(-1, 1, K_ + 1); P = np.zeros((nh, K_ + 1, 3))
for i in range(nh): P[i, :, 0] = Hp[i, -1, 0] * s_; P[i, :, 1] = Hp[i, -1, 1]; P[i, :, 2] = Hp[i, -1, 2]
M('carrozzeria').grid(P, BODY, uv_roof(P), N=np.broadcast_to(np.array([0, 0, 1.0]), P.shape), flip=True)
yb_ = float(yrz(ZT)) - .014; xl = .98
for k in range(7):                                                       # louvre band: seven dark slats leaning out at the bottom, over a black opening
    zt = A(3.17) - k * .058; zb = zt - .040; ext.quad((xl, yb_ - .028, zb), (-xl, yb_ - .028, zb), (-xl, yb_, zt), (xl, yb_, zt), 'ec_plastica_nera.dds', two=True)
ext.quad((xl, yb_ + .006, A(2.75)), (-xl, yb_ + .006, A(2.75)), (-xl, yb_ + .006, A(3.20)), (xl, yb_ + .006, A(3.20)), BLK)
for sx in (-1, 1): lo, hi = sorted((sx * xl, sx * (xl + .02))); ext.box((lo, yb_ - .03, A(2.75)), (hi, yb_ + .01, A(3.20)), BLK)
for sx in (-1, 1):                                                       # red marker lamps on the upper rear corners
    xm = wp(A(3.12)); lo, hi = sorted((sx * (xm - .03), sx * (xm + .004))); ext.box((lo, -5.94, A(3.10)), (hi, -5.87, A(3.15)), BLK)
    for m_, t_, e_ in ((ext, 'ec_fari.dds', .020), (M('luce_pos'), 'ec_fari_on.dds', .022)):
        lo, hi = sorted((sx * (xm + .002), sx * (xm + e_))); i_ = e_ - .020; m_.box((lo, -5.933 - i_, A(3.104) - i_), (hi, -5.877 + i_, A(3.146) + i_), t_, scale=None, uv=((.78, .275), (.97, .275), (.97, .325), (.78, .325)))
# underbody, bumpers' inside, arch liners
XB = {AX0: .62, AX1: .52}                                 # inner side of the wheel houses
for a, b in ((-5.70, AX1 - RA), (AX1 + RA, AX0 - RA), (AX0 + RA, 5.70)): ext.box((-1.2, a, A(.32)), (1.2, b, A(.38)), BLK, skip='+z')
for ax in (AX0, AX1):
    for sx in (-1, 1):
        t = np.linspace(-.28, pi + .28, 25); L = np.zeros((25, 2, 3))
        for i, a in enumerate(t): L[i, 0] = (sx * 1.24, ax + RA * cos(a), ZCB + RA * sin(a)); L[i, 1] = (sx * XB[ax], ax + RA * cos(a), ZCB + RA * sin(a))
        ext.grid(L, BLK, flip=sx < 0); c = np.array([sx * XB[ax], ax, ZCB]); ext.tube([(sx * 1.254, ax + (RA + .006) * cos(a), ZCB + (RA + .006) * sin(a)) for a in np.linspace(-.32, pi + .32, 29)], .013, BLK, 6); ext.box((min(sx * .80, sx * 1.22), ax - RA - .03, A(.16)), (max(sx * .80, sx * 1.22), ax - RA - .015, A(.50)), BLK)
        for i in range(24): ext.quad(c, *((L[i, 1], L[i + 1, 1]) if sx > 0 else (L[i + 1, 1], L[i, 1])), c, BLK, two=True)
    ext.tube([(-.95, ax, ZCB), (.95, ax, ZCB)], .09, BLK, 10); ext.box((-.5, ax - RA, 1.0), (.5, ax + RA, 1.05), BLK)
ext.tube([(.72, -5.4, .35), (.72, -5.9, .34), (.72, -6.02, .33)], .055, BLK, 12)
import math
EYE = np.array([-.67, 4.58, 2.08]); MIR = {-1: (np.array([-1.43, 6.06, A(2.27)]), (.24, .10, .42), (-.17, -1, -.10)), 1: (np.array([1.43, 6.06, A(2.27)]), (.24, .10, .42), (.15, -1, -.10))}; MYAW = {}
for sx, (c, sz, tg) in MIR.items():
    d = c - EYE; d /= np.linalg.norm(d); r = np.array(tg, float); r /= np.linalg.norm(r); n = r - d; n /= np.linalg.norm(n); yaw = math.degrees(atan2(n[0], n[1])) % 360; MYAW[sx] = (yaw, math.degrees(asin(n[2]))); yd = 180 - yaw
    ext.tube([(sx * 1.06, 5.52, A(2.99)), (sx * 1.25, 5.80, A(2.93)), (sx * 1.39, 6.00, A(2.80)), (sx * 1.43, 6.05, A(2.62)), (sx * 1.43, 6.06, A(2.50))], [.034, .032, .030, .028, .026], 'ec_plastica_nera.dds', 12)       # arm hanging from the corner of the roof
    h_ = Mesh('h'); P, Nn = rbox(0, 0, 0, *sz, p=6, n=8, m=8); h_.grid(P, 'ec_plastica_nera.dds', N=Nn); ext.merge(h_, mv(*c) @ rot('z', yd)); ry = radians(yd); rr = np.array([cos(ry), sin(ry), 0]); b = np.array([sin(ry), -cos(ry), 0])
    w = sz[0] / 2 - .020; h = sz[2] / 2 - .024; o = c + b * (sz[1] / 2 + .004); t = np.linspace(0, 2 * pi, 49)[:-1]; e_ = lambda v: np.sign(v) * np.abs(v) ** .34      # glass with rounded corners in a black rim
    R = lambda k, dy: np.array([o + b * dy + rr * (w + k) * e_(np.cos(a)) + np.array([0, 0, (h + k) * e_(np.sin(a))]) for a in t]); G_ = R(0, 0); fan = [(48, k, (k + 1) % 48) for k in range(48)]
    M('specchio_sx' if sx < 0 else 'specchio_dx').add(np.vstack([G_, o]), [b] * 49, [((1 - e_(np.cos(a))) / 2, (1 - e_(np.sin(a))) / 2) for a in t] + [(.5, .5)], fan, 'reflexion0.bmp' if sx < 0 else 'reflexion1.bmp')
    rim = np.stack([R(.007, -.030), R(.007, .001), R(0, .001)], 1); ext.grid(np.vstack([rim, rim[:1]]), 'ec_plastica_nera.dds', closed_u=True, smooth=False)
# wipers (pivoted at their spindles under the glass, parked along its lower edge)
for k, (x, xe, b0, b1, of, zb_) in enumerate(((.84, .40, .80, -.35, .022, 1.64), (-.96, -.50, -.92, .30, .034, 1.72))):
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
    m = M(name); g = M(name + '_vetro'); F = .055; Y = [y0 + .006, y0 + F, y1 - F, y1 - .006]; Z = [A(.32), A(.38), A(1.38), A(1.45), A(2.55), A(2.615)]; TH = .038
    p = lambda y, z, d: np.array([wz(z) - .004 - d, y, z])
    for a in range(3):
        for b in range(5):
            pane = a == 1 and b == 3; q = [p(Y[a], Z[b], 0), p(Y[a + 1], Z[b], 0), p(Y[a + 1], Z[b + 1], 0), p(Y[a], Z[b + 1], 0)]; qi = [v - [TH, 0, 0] for v in q]
            if pane:
                qq = [v - [.008, 0, 0] for v in q]; uv = ((0, 0), (.4, 0), (.4, .6), (0, .6)); g.quad(*qq, 'ec_vetro.dds', uv); g.quad(*[v - [.004, 0, 0] for v in qq[::-1]], 'ec_vetro_int.dds', uv); fq = [(v[1], 2 - v[2]) for v in q]; g.quad(*[v - [.005, 0, 0] for v in q], 'ec_pioggia.dds', fq); g.quad(*[v - [.015, 0, 0] for v in q[::-1]], 'ec_pioggia.dds', fq[::-1])
                for k in range(4): m.quad(q[(k + 1) % 4], q[k], qi[k], qi[(k + 1) % 4], BLK)
            else:
                uu = uv_side(np.array(q), True); m.add(q, [(1, 0, 0)] * 4, uu, [(0, 1, 2), (0, 2, 3)], BODY if b < 3 else 'ec_plastica_nera.dds'); m.quad(*qi[::-1], 'ec_montante.dds')
    c = [p(Y[0], Z[0], 0), p(Y[-1], Z[0], 0), p(Y[-1], Z[-1], 0), p(Y[0], Z[-1], 0)]
    for k in range(4): a, b = c[k], c[(k + 1) % 4]; m.quad(b, a, a - [TH, 0, 0], b - [TH, 0, 0], 'ec_gomma_nera.dds')
    L, d_ = .016, TH + .002; g_ = 'ec_gomma_nera.dds'          # labbro
    for ya, yb in ((y0 - L, y0 + .02), (y1 - .02, y1 + L)):
        for za, zb in zip(Z[:-1], Z[1:]): m.quad(p(ya, za, d_), p(yb, za, d_), p(yb, zb, d_), p(ya, zb, d_), g_, two=True)
    for za, zb in ((Z[0] - L, Z[0] + .02), (Z[-1] - .02, Z[-1] + L)): m.quad(p(y0 - L, za, d_), p(y1 + L, za, d_), p(y1 + L, zb, d_), p(y0 - L, zb, d_), g_, two=True)
    yh = y0 + .16 if hinge_rear else y1 - .16; x = float(wz(A(1.6))) - .10
    m.tube([(x + .06, yh, 1.25), (x, yh, 1.30), (x, yh, 2.20), (x + .06, yh, 2.25)], .016, 'ec_corrimano.dds', 8)
leaf('porta_1', *D1, True); leaf('porta_2', *D2, False)

# ---------------------------------------------------------------- interior
for _f in ('interno_a.py', 'interno_b.py'): exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), _f), encoding='utf-8').read(), _f, 'exec'))
# shadow blob
M('ombra').quad((-1.55, -6.3, 0), (1.55, -6.3, 0), (1.55, 6.3, 0), (-1.55, 6.3, 0), 'ec_ombra.dds')

# ---------------------------------------------------------------- write
def pivot(p, ax):
    """o3d pivot matrix: row 0 = axis, row 3 = origin, in file axes (x, up, forward)"""
    f = lambda v: np.array([v[0], v[2], v[1]], float); a = f(ax) / np.linalg.norm(ax); h = np.array([0, 1., 0]) if abs(a[1]) < .9 else np.array([1., 0, 0]); c = np.cross(a, h); c /= np.linalg.norm(c); b = np.cross(c, a); o = np.eye(4); o[0, :3], o[1, :3], o[2, :3], o[3, :3] = a, b, c, f(p); return o
for n, m in MS.items():
    if n.startswith('ruota') or n == 'ombra': continue
    for v in m.V: v[:, 2] += Z0
    if hasattr(m, 'pv'): m.pv = np.array(m.pv, float) + [0, 0, Z0]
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
     gauges=GAUGES, ip=(IPW, IPH), console=(CW, CH), lu=[list(map(float, q)) for q in LU], lamps=LAMPS, meshes={n: m.mats for n, m in MS.items()}, AX0=AX0, AX1=AX1, ZC=ZC, Z0=Z0, RA=RA, YL=YL, YR=YR_ + YRb, D1=D1, D2=D2, FLOOR=FLOOR, WINL=WINL, WINR=WINR, WPAN=WPAN, PX=PX, ZTOP=ZTOP, WIND=WIND, XW=[XW[0], XW[1]], MYAW={str(k): v for k, v in MYAW.items()}, MIR={str(k): list(map(float, v[0])) for k, v in MIR.items()}, W=W, DF=DF, PF=PF, DR=DR, PR=PR, FARO=FARO, BOCCA=[list(map(float, q)) for q in BOCCA], ZTETTO=float(ZT + RH * sin(th[1])), DEC={k: v[:9] for k, v in DEC.items()}, NUM=list(NUM), VANI={f'{q}{m}': v for (q, m), v in VANI.items()}, RX=RX, RZ=[RZ[0] + Z0, RZ[1] + Z0], HX=HX, HZ=[HZ[0] + Z0, HZ[1] + Z0]), open(os.path.dirname(os.path.abspath(__file__)) + '/info.json', 'w'))
