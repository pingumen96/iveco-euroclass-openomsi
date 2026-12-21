"""What the bus sounds like: levels measured on recordings of real EuroClasses inside and MyWays outside, same 8460 engine (numbers only), turned into layers.
One layer per engine order, pitched with the engine over its whole range: no cross-fades between tonal loops."""
import json, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(D + '/suoni_misure.json')); RPM = np.array(J['rpm'], float); SX = np.array(J['sesti']); ORD = list(J['ordini'])
REF = 1200.                                                      # revs at which the tone loops are made
IN0, OUT0 = -21.0, -18.0                                         # dBFS of the 315-2000 Hz noise at 1475 rpm, pulling: cab / street at 9 m
g = lambda *a: np.interp(RPM, a[::2], a[1::2])
def tab(k, w): return np.array(J[k][w])
# ------------------------------------------------------------ inside
# the averages above lose a little of the higher orders (tracking error): corrected comparing game and recordings at the same revs
FIXI = {1.5: -7, 3.5: -2, 4: -.5, 4.5: -1, 5: 0, 5.5: 1, 6: 1.8, 7.5: 3.2, 9: 3.2, 10: 1.5, 10.5: 3, 12: 2, 13.5: 2, 15: 3}; FIXO = {1.5: -3.5, 3: 2.2, 3.5: -1, 4: 0, 4.5: 2.5, 5: 1, 5.5: 1, 6: 2, 7: 2, 7.5: 3, 8: 2, 9: 2.2, 10.5: 2, 12: 2.2, 13.5: 2, 15: 2}
OI = [1.5, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 7.5, 9, 10, 10.5, 12, 13.5, 15]
LOW = {1.5: g(560, -10, 1475, -5, 1925, 0), 2.5: g(560, -6, 1400, -2, 1900, 0)}      # what the road puts there is not engine
# response of the cabin, mean of six recordings (dB at these frequencies)
HF = [40, 57, 67, 80, 95, 113, 135, 160, 190, 226, 269, 320, 381, 453, 600]; HD = [1.2, -3, -1.5, 1.5, -1, .8, 3.2, -1.2, -2, -.8, 0, 1.6, .2, -.2, 0]
cab = lambda f: np.interp(np.log(np.maximum(f, 20)), np.log(HF), HD)
def tones_in():
    c, r = tab('dentro_c', 'o'), tab('dentro_r', 'o'); L = []
    for o in OI:
        k = ORD.index(o); y = c[:, k] + cab(o * RPM / 60) * .8 + LOW.get(o, 0) + FIXI.get(o, 0); d = float(np.clip(np.mean((r - c)[2:, k]), -6, 0)) - (1.5 if o == 3 else 0); L.append((o, y + IN0, d))
    return L
# ------------------------------------------------------------ outside
OO = [1.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 7, 7.5, 8, 9, 10.5, 12, 13.5, 15]
LAW = g(560, -10, 725, -7.5, 875, -5.5, 1025, -4, 1175, -2.5, 1325, -1, 1475, 0, 1775, 1.8, 2075, 3.2, 2240, 4)      # louder with the revs; lifting off -5 dB
def mixo(a, b): return 10 * np.log10(.6 * 10 ** (a / 10) + .4 * 10 ** (b / 10))
def tones_out():
    c, r = mixo(tab('fuori_c', 'o'), tab('vicino_c', 'o')), mixo(tab('fuori_r', 'o'), tab('vicino_r', 'o')); L = []
    for o in OO:
        k = ORD.index(o); f = o * RPM / 60; phone = np.interp(f, [25, 60, 110], [7, 4, 0]); L.append((o, c[:, k] + LAW + OUT0 + phone + FIXO.get(o, 0), float(np.clip(np.mean((r - c)[2:, k]), -6, 0)) - 5))
    return L
def fan(): k = ORD.index(10); return mixo(tab('fuori_c', 'o')[:, k], tab('vicino_c', 'o')[:, k]) + LAW + OUT0 + 4.5
# ------------------------------------------------------------ noise: fixed resonances, so fixed pitch; only the level moves
BANDS = [(50, 80), (80, 125), (125, 200), (200, 315), (315, 500), (500, 800), (800, 1250), (1250, 2000), (2000, 3150), (3150, 5000), (5000, 8000), (8000, 14000)]
def noise(inside):
    """fine spectrum (dB per sixth of octave) per revs, pulling and lifting off"""
    if inside: low = np.interp(SX, [60, 75, 130, 170, 300, 450, 3000, 4000, 7000], [0, -2, -4.2, -2.5, -1, 1, 0, -1, -2.5]); c, r = tab('dentro_c', 'n') + low, tab('dentro_r', 'n') + low; return c + IN0, r + IN0
    c, r = mixo(tab('fuori_c', 'n'), tab('vicino_c', 'n')), mixo(tab('fuori_r', 'n'), tab('vicino_r', 'n')); m = (SX > 500) & (SX < 4500); low = np.interp(SX, [70, 90, 150, 200, 320, 400, 504, 640, 1200, 2500, 5000], [0, -2.8, -3.6, -1, -1, 0, -2, 0, 0, -2, -3])
    for M, s in ((c, 'fuori_c'), (r, 'fuori_r')): M[:, m] = tab(s, 'n')[:, m]; M += low                       # street recordings keep the two ridges at 1 and 2 kHz
    hi = SX > 5600; b = int(np.argmax(hi))
    for M in (c, r): M[:, hi] = np.minimum(M[:, hi], (M[:, b - 3:b].mean(1))[:, None] - 1.3 * np.arange(1, hi.sum() + 1)); M += np.interp(SX, [60, 80, 130], [6, 3.5, 0])[None]
    return c + LAW[:, None] + OUT0, r + LAW[:, None] + OUT0 - 5
def wide(M, a, b): m = (SX >= a * 2 ** (-1 / 24)) & (SX < b * 2 ** (-1 / 24)); return 10 * np.log10((10 ** (M[:, m] / 10)).sum(1)) if m.any() else M[:, -1] - 4
# share of the 400 Hz - 8 kHz noise that comes in beats, one per ignition (diesel knock), and the rest
KNOCK_IN = g(560, .42, 725, .38, 1025, .30, 1475, .20, 2240, .12); KNOCK_OUT = g(560, .80, 725, .66, 1025, .52, 1325, .40, 1625, .30, 2240, .22)
ANCH = [(600, [(0, 1), (740, 1), (800, .71), (870, 0)]), (1000, [(740, 0), (800, .71), (870, 1), (1220, 1), (1310, .71), (1400, 0)]), (1600, [(1220, 0), (1310, .71), (1400, 1), (2600, 1)])]
def curve(L, extra=()):
    """dB at RPM -> points of a volume curve, highest = 1, and its level; below the idle the engine turns on the starter or stops"""
    a = 10 ** (np.asarray(L, float) / 20); m = a.max(); p = [(0, 0), (90, a[0] / m * .06), (300, a[0] / m * .5)] + [(float(x), float(y / m)) for x, y in zip(RPM, a)] + [(2500, float(a[-1] / m))]; return p, 20 * np.log10(m)
def gain(p, x): return np.interp(x, [a for a, _ in p], [b for _, b in p])
def layers():
    """-> list of dicts: file, view, level dBFS wanted at the top of its curves, curves, loop variable"""
    Q = []
    for view, TT in ((2, tones_in()), (5, tones_out())):
        for o, L, d in TT:
            p, top = curve(L); Q.append(dict(f=f"{'int' if view == 2 else 'est'}_ordine_{o:g}".replace('.', '_'), kind='tone', o=o, view=view, lev=top, var=('ec_giri_s', REF), curves=[('ec_giri_s', p), ('ec_carico_s', [(0, 10 ** (d / 20)), (.7, 1), (1, 1)])]))
        c, r = noise(view == 2); kn = KNOCK_IN if view == 2 else KNOCK_OUT; m = (SX > 400) & (SX < 9000)
        for k, (a, b) in enumerate(BANDS):
            L = wide(c, a, b); d = float(np.clip(np.mean((wide(r, a, b) - L)[2:]), -7, 0)); L = L + (10 * np.log10(1 - kn) if 400 < a < 8000 else 0) - (1.2 if view == 2 else 0)
            p, top = curve(L); Q.append(dict(f=f"{'int' if view == 2 else 'est'}_fruscio_{k + 1}", kind='band', band=k, view=view, lev=top, var=None, curves=[('ec_giri_s', p), ('ec_carico_s', [(0, 10 ** (d / 20)), (.7, 1), (1, 1)])]))
        for j, (ar, win) in enumerate(ANCH):
            L = 10 * np.log10((10 ** (c[:, m] / 10)).sum(1) * kn); p, top = curve(L); xs = sorted({x for x, _ in win if x} | {x for x, _ in p}); pts = [(x, float(gain(p, x) * gain(win, x))) for x in xs]; mx = max(y for _, y in pts)
            Q.append(dict(f=f"{'int' if view == 2 else 'est'}_battito_{ar}", kind='knock', rpm=ar, view=view, lev=top + 20 * np.log10(mx), var=('ec_giri_s', ar), curves=[('ec_giri_s', [(x, y / mx) for x, y in pts]), ('ec_carico_s', [(0, .85 if view == 2 else .62), (.7, 1), (1, 1)])]))
    p, top = curve(fan()); Q.append(dict(f='est_ventola', kind='fan', view=5, lev=top, var=('ec_giri_s', REF), curves=[('ec_giri_s', p)]))
    # turbocharger: ec_turbo is its speed in revs per second
    T_ = [(400, .0), (560, .10), (800, .22), (1100, .5), (1500, .85), (1900, 1)]
    Q.append(dict(f='est_turbina', kind='turbo', view=5, lev=OUT0 - 6.5, var=('ec_turbo', 1000.), curves=[('ec_turbo', T_), ('ec_giri_s', [(150, 0), (500, 1)])])); Q.append(dict(f='int_turbina', kind='turbo', view=2, lev=IN0 - 14, var=('ec_turbo', 1000.), curves=[('ec_turbo', T_), ('ec_giri_s', [(150, 0), (500, 1)])]))
    # road, wind, body
    V = lambda *a: [('Velocity', [(float(x), float(y)) for x, y in zip(a[::2], a[1::2])])]
    Q.append(dict(f='int_rotolamento', kind='road', view=2, lev=IN0 + 4, var=None, curves=V(0, 0, 8, .08, 20, .22, 40, .48, 60, .72, 80, .9, 100, 1))); Q.append(dict(f='est_rotolamento', kind='road', view=5, lev=OUT0 + 1, var=None, d3=(0, 0, .5, 7), curves=V(0, 0, 8, .05, 20, .18, 40, .42, 60, .68, 80, .88, 100, 1)))
    Q.append(dict(f='int_aria', kind='wind', view=2, lev=IN0 - 1, var=None, curves=V(0, 0, 30, .06, 50, .22, 70, .5, 100, 1))); [Q.append(dict(f=f'int_carrozzeria_{k}', kind='body', secs=t_, view=2, lev=IN0 - 10.5, var=None, curves=V(0, 0, 4, .06, 15, .40, 40, .8, 80, 1))) for k, t_ in enumerate((29, 37))]          # two loops of different length: together they repeat every 18 minutes
    Q.append(dict(f='int_ponte', kind='axle', view=2, lev=IN0 - 10, var=('n_Wheel', 300.), curves=V(0, 0, 12, .15, 30, .6, 60, 1, 100, 1) + [('ec_carico_s', [(0, .6), (1, 1)])])); Q.append(dict(f='int_ventilazione', kind='vent', view=2, lev=IN0 - 8, var=None, curves=[], cond=('elec_busbar_main', .5, 3)))
    return Q
STEREO = lambda q: q['view'] == 2
CLIP = {'tone': -9.0, 'band': -14.5, 'knock': -16.0, 'fan': -12.0, 'turbo': -11.0, 'road': -14.5, 'wind': -16.0, 'body': -23.0, 'axle': -11.0, 'vent': -18.0}        # rms of the files, dBFS
if __name__ == '__main__':
    for q in layers(): print(f"{q['f']:22s} {q['lev']:6.1f} dBFS  volume {10 ** ((q['lev'] - CLIP[q['kind']]) / 20):.3f}", *[f"{v}:{min(y for _, y in p):.2f}" for v, p in q['curves']])
