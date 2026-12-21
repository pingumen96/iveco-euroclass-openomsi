"""drive tests from the game traces: python misura.py brake b1 [b2..] | python misura.py turn t1"""
import csv, os, sys, numpy as np
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots') + '/'
def rows(n): return [r for r in csv.DictReader(open(S + n + '.csv')) if r['wheel'] == '0']
if sys.argv[1] == 'brake':
    for n in sys.argv[2:]:
        n, tb = (n.split('@')[0], float(n.split('@')[1])) if '@' in n else (n, None); R = rows(n); T = np.array([float(r['t']) for r in R]); V = np.array([float(r['kmh']) for r in R]) / 3.6
        k0 = np.argmax(V > .3); t30 = T[np.argmax(V >= 30 / 3.6)] - T[k0]; t50 = T[np.argmax(V >= 50 / 3.6)] - T[k0] if V.max() > 50 / 3.6 else float('nan')
        kmax = np.argmax(V) if tb is None else np.argmax(T >= tb); b = np.arange(len(V)) > kmax; s = b & (V > 1.0)          # n@t: the brake goes down at t
        if s.sum() > 5:
            seg = (V < V[kmax] - 1.0) & (V > 2.0) & b; a = np.polyfit(T[seg], V[seg], 1)[0] if seg.sum() > 3 else float('nan')
            Z = np.array([float(r['z']) for r in R]); S_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array([[float(r['x']), float(r['y'])] for r in R]), axis=0), axis=1))]
            g_ = np.polyfit(S_[seg], Z[seg], 1)[0] if seg.sum() > 3 else 0; a += 9.81 * g_          # uphill helps the brakes: on a level road it would be this
            P = np.array([[float(r['x']), float(r['y'])] for r in R]); kb = np.argmax(b & (V < V[kmax] - .3)); ks = np.argmax(b & (V < .1)); d = np.linalg.norm(np.diff(P[kb:ks], axis=0), axis=1).sum()
        else: a = d = g_ = float('nan')
        seg2 = b & (T < T[kmax] + 4); print('   ', ' '.join(f'{t_:.1f}:{v_ * 3.6:.0f}' for t_, v_ in zip(T[seg2][::5], V[seg2][::5])))
        print(f'{n}: 0-30 km/h {t30:.1f} s, 0-50 {t50:.1f} s, massima {V.max() * 3.6:.0f} km/h, frenata {-a:.2f} m/s2 in piano (pendenza {g_ * 100:+.1f}%), spazio {d:.1f} m da {V[kmax] * 3.6:.0f} km/h')
else:
    for n in sys.argv[2:]:
        R = [r for r in csv.DictReader(open(S + n + '.csv'))]; W = sorted({r['wheel'] for r in R})
        for w in W:
            Q = [r for r in R if r['wheel'] == w]; T = np.array([float(r['t']) for r in Q]); P = np.array([[float(r['x']), float(r['y'])] for r in Q]); m = T > T.max() - 4
            x, y = P[m].T; A = np.c_[2 * x, 2 * y, np.ones(len(x))]; c = np.linalg.lstsq(A, x ** 2 + y ** 2, rcond=None)[0]; Rr = np.sqrt(c[2] + c[0] ** 2 + c[1] ** 2)
            print(f'{n} ruota {w}: raggio {Rr:.2f} m')
