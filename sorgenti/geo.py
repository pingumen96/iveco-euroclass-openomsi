"""Mesh toolkit + .o3d writer. Frame: x right, y forward, z up (metres), CCW = outward."""
import numpy as np, struct
from math import *

class Mesh:
    def __init__(s, name, pivot=None):
        s.name, s.pivot, s.V, s.T, s.mats, s.n = name, pivot, [], [], [], 0
    def mat(s, t):
        if t not in s.mats: s.mats.append(t)
        return s.mats.index(t)
    def add(s, P, N, UV, T, mat):
        P = np.asarray(P, float).reshape(-1, 3); N = np.asarray(N, float).reshape(-1, 3)
        UV = np.asarray(UV, float).reshape(-1, 2); T = np.asarray(T, int).reshape(-1, 3)
        if not len(T): return s
        ln = np.linalg.norm(N, axis=1, keepdims=True); N = N / np.where(ln < 1e-9, 1, ln)
        s.V.append(np.hstack([P, N, UV])); m = s.mat(mat)
        s.T.append(np.hstack([T + s.n, np.full((len(T), 1), m)])); s.n += len(P)
        return s
    def quad(s, a, b, c, d, mat, uv=((0, 0), (1, 0), (1, 1), (0, 1)), two=False):
        """a b c d counter-clockwise seen from outside; uv v=0 is the bottom (flipped for D3D)"""
        P = np.array([a, b, c, d], float); n = np.cross(P[1] - P[0], P[2] - P[0])
        if np.linalg.norm(n) < 1e-12: n = np.cross(P[2] - P[0], P[3] - P[0])
        UV = [(u, 1 - v) for u, v in uv]
        s.add(P, [n] * 4, UV, [(0, 1, 2), (0, 2, 3)], mat)
        if two: s.add(P, [-n] * 4, UV, [(0, 2, 1), (0, 3, 2)], mat)
        return s
    def box(s, lo, hi, mat, scale=1.0, skip='', M=None, mats=None, uv=None):
        x0, y0, z0 = lo; x1, y1, z1 = hi; uv0 = uv
        F = {'-x': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], '+x': [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
             '-y': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], '+y': [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
             '-z': [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], '+z': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]}
        for k, q in F.items():
            if k in skip.split(): continue
            q = np.array(q, float); w = np.linalg.norm(q[1] - q[0]); h = np.linalg.norm(q[2] - q[1])
            if M is not None: q = q @ M[:3, :3].T + M[:3, 3]
            m = (mats or {}).get(k, mat)
            uv = ((0, 0), (1, 0), (1, 1), (0, 1)) if scale is None or (mats and k in mats) else ((0, 0), (w / scale, 0), (w / scale, h / scale), (0, h / scale))
            s.quad(*q, m, uv0 or uv)
        return s
    def grid(s, P, mat, UV=None, N=None, flip=False, smooth=True, closed_u=False):
        """P[i,j,3]; outward = dP/di x dP/dj"""
        P = np.asarray(P, float); n, m = P.shape[:2]
        if N is None:
            di = np.gradient(P, axis=0); dj = np.gradient(P, axis=1)
            if closed_u: di[0] = di[-1] = P[1] - P[-2]
            N = np.cross(di, dj); N = -N if flip else N
        if UV is None:
            UV = np.stack(np.meshgrid(np.linspace(0, 1, n), np.linspace(1, 0, m), indexing='ij'), -1)
        I = np.arange(n * m).reshape(n, m)
        a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()
        T = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
        if flip: T = T[:, ::-1]
        return s.add(P.reshape(-1, 3), N.reshape(-1, 3), np.asarray(UV).reshape(-1, 2), T, mat)
    def tube(s, pts, r, mat, n=10, caps=True, uvl=1.0):
        pts = np.asarray(pts, float); k = len(pts); d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
        up = np.array([0, 0, 1.0]) if abs(d[0][2]) < .9 else np.array([1.0, 0, 0]); rings = []; L = 0; UV = []
        u = np.cross(d[0], up); u /= np.linalg.norm(u)
        a = np.linspace(0, 2 * pi, n + 1)
        for i in range(k):
            u = u - d[i] * (u @ d[i]); u /= np.linalg.norm(u); v = np.cross(d[i], u)
            if i: L += np.linalg.norm(pts[i] - pts[i - 1])
            rr = r[i] if np.ndim(r) else r
            rings.append(pts[i] + rr * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v)); UV.append(np.stack([a / 2 / pi, np.full(n + 1, L / uvl)], 1))
        G = np.array(rings).transpose(1, 0, 2); s.grid(G, mat, np.array(UV).transpose(1, 0, 2), closed_u=True)
        if caps:
            for i, sg in ((0, -1), (k - 1, 1)):
                P = np.vstack([pts[i], rings[i][:-1]]); T = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
                if sg < 0: T = [t[::-1] for t in T]
                s.add(P, [sg * d[i]] * len(P), np.full((len(P), 2), .5), T, mat)
        return s
    def lathe(s, prof, c, mat, n=32, axis='x', uv='planar', rad=None, flip=False):
        """prof: list of (a, r) along the axis; planar uv = disc mapping"""
        prof = np.array(prof, float); t = np.linspace(0, 2 * pi, n + 1); c = np.array(c, float); rad = rad or prof[:, 1].max()
        G = np.zeros((n + 1, len(prof), 3)); UV = np.zeros((n + 1, len(prof), 2)); ax = 'xyz'.index(axis); o = [(1, 2), (2, 0), (0, 1)][ax]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
        for j, (a, r) in enumerate(prof):
            G[:, j, ax] = a; G[:, j, o[0]] = r * np.cos(t); G[:, j, o[1]] = r * np.sin(t)
            UV[:, j] = np.stack([.5 + .5 * r / rad * np.cos(t), .5 - .5 * r / rad * np.sin(t)], 1) if uv == 'planar' else np.stack([t / 2 / pi * 6, np.full(n + 1, L[j] / L[-1])], 1)
        # facet normals per profile segment keep the creases crisp
        for j in range(len(prof) - 1):
            da, dr = prof[j + 1] - prof[j];
            if hypot(da, dr) < 1e-9: continue
            N = np.zeros((n + 1, 2, 3)); N[:, :, ax] = -dr; N[:, :, o[0]] = (da * np.cos(t))[:, None]; N[:, :, o[1]] = (da * np.sin(t))[:, None]
            s.grid(G[:, j:j + 2] + c, mat, UV[:, j:j + 2], N if not flip else -N, flip=flip)
        return s
    def xform(s, M):
        M = np.asarray(M, float)
        for v in s.V: v[:, :3] = v[:, :3] @ M[:3, :3].T + M[:3, 3]; v[:, 3:6] = v[:, 3:6] @ M[:3, :3].T
        return s
    def merge(s, o, M=None):
        for v, t in zip(o.V, o.T):
            base = 0
        off = 0
        for v, t in zip(o.V, o.T):
            P, N = v[:, :3], v[:, 3:6]
            if M is not None: P = P @ M[:3, :3].T + M[:3, 3]; N = N @ M[:3, :3].T
            s.add(P, N, v[:, 6:], t[:, :3] - off, o.mats[t[0, 3]]); off += len(v)
        return s
    def write(s, path):
        V = np.vstack(s.V); T = np.vstack(s.T); p = V[:, :3]
        a = np.linalg.norm(np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]), axis=1); T = T[a > 1e-9]
        assert np.isfinite(V).all(), s.name; assert len(V) < 65535 and len(T) < 65535, (s.name, len(V), len(T))
        o = V[:, [0, 2, 1, 3, 5, 4, 6, 7]].astype('<f4'); t = T[:, [0, 2, 1, 3]].astype('<u2')
        b = b'\x84\x19\x01\x17' + struct.pack('<H', len(o)) + o.tobytes() + b'\x49' + struct.pack('<H', len(t)) + t.tobytes()
        b += b'\x26' + struct.pack('<H', len(s.mats))
        for m in s.mats: b += struct.pack('<11f', 1, 1, 1, 1, .25, .25, .25, 0, 0, 0, 20) + bytes([len(m)]) + m.encode('latin-1')
        M = np.eye(4) if s.pivot is None else np.asarray(s.pivot, float)
        b += b'\x79' + M.astype('<f4').tobytes()
        open(path, 'wb').write(b); return len(V), len(T)

def rot(axis, deg):
    c, s_ = cos(radians(deg)), sin(radians(deg)); M = np.eye(4); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[axis]
    M[i, i] = M[j, j] = c; M[i, j] = -s_; M[j, i] = s_; return M
def mv(x, y, z): M = np.eye(4); M[:3, 3] = x, y, z; return M

def rbox(cx, cy, cz, lx, ly, lz, p=4.0, n=10, m=6):
    """rounded box (superellipsoid) grid"""
    u = np.linspace(-pi, pi, 4 * n + 1); v = np.linspace(-pi / 2, pi / 2, 2 * m + 1); f = lambda w, e: np.sign(w) * np.abs(w) ** e; e = 2 / p
    U, V = np.meshgrid(u, v, indexing='ij'); P = np.stack([lx / 2 * f(np.cos(V), e) * f(np.cos(U), e), ly / 2 * f(np.cos(V), e) * f(np.sin(U), e), lz / 2 * f(np.sin(V), e)], -1)
    N = np.stack([f(np.cos(V), 2 - e) * f(np.cos(U), 2 - e) / lx, f(np.cos(V), 2 - e) * f(np.sin(U), 2 - e) / ly, f(np.sin(V), 2 - e) / lz], -1)
    return P + np.array([cx, cy, cz]), N
