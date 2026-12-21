"""does the game see my wiper blades? same search as openOMSI's (strip of 1.5 cm radius), on the generated meshes"""
import struct, sys, numpy as np
def leggi(p):
    b = open(p, 'rb').read(); n = struct.unpack_from('<H', b, 4)[0]; return np.frombuffer(b, '<f4', n * 8, 6).reshape(-1, 8)[:, [0, 2, 1]].astype(float)
def capi(P):
    c = P.mean(0); D = P - c; ax = D[np.argmax((D ** 2).sum(1))]; ax = ax / np.linalg.norm(ax)
    for _ in range(8): ax = (D * (D @ ax)[:, None]).sum(0); ax /= np.linalg.norm(ax)
    t = D @ ax; return c + ax * t.min(), c + ax * t.max()
def cerca(P):
    n = len(P); best = (0, None)
    for i in range(64):
        a, b = P[i * n // 64], P[(i * 811 + n // 2) % n]
        if ((a - b) ** 2).sum() < .09: continue
        ax = (b - a) / np.linalg.norm(b - a); d = P - a; k = (np.cross(d, ax) ** 2).sum(1) < .015 ** 2; t = (d @ ax)[k]
        s = k.sum() * np.ptp(t) ** 2
        if s > best[0]: best = (s, k)
    return capi(P[best[1]]) if best[1] is not None else None
for p in sys.argv[1:]:
    P = leggi(p); q = cerca(P); print(p.split('/')[-1], len(P), 'punti; gomma', np.round(q[0], 3), np.round(q[1], 3), 'lunga', round(float(np.linalg.norm(q[0] - q[1])), 3))
