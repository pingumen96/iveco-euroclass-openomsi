"""All sounds of the bus, synthesised here. Only numbers measured on recordings of real buses are used (suoni_misure.json, eventi.json): the cabin of the EuroClass, outside and engine bay of the MyWay, which has the same 8460 engine."""
import sys, os, wave, json, numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import gaussian_filter1d
from suoni import *
BUS = sys.argv[1]; O = BUS + '/Sound'; os.makedirs(O, exist_ok=True); SR = 44100; rng = np.random.default_rng(8460)
db = lambda v: 10 ** (v / 20)
def save(n, x, sr=SR):
    x = np.atleast_2d(np.asarray(x, float)); x = x.T if x.shape[0] <= 2 else x; f = wave.open(f'{O}/{n}.wav', 'wb'); f.setnchannels(x.shape[1]); f.setsampwidth(2); f.setframerate(sr); f.writeframes(np.int16(np.clip(x + rng.uniform(-.5, .5, x.shape) / 32768, -1, 1) * 32767).tobytes()); f.close()
def soft(x, c=.80): a = np.abs(x); return np.where(a > c, np.sign(x) * (c + (1 - c) * np.tanh((a - c) / (1 - c))), x)        # rounds off the rare peaks
def loop(n, x, rms, sr=SR): x = np.atleast_2d(x); x = x - x.mean(1, keepdims=True); save(n, soft(x / np.sqrt(np.mean(x ** 2)) * db(rms)), sr)
def shot(n, x, lev=-12.0):
    """one-shot: loudest 50 ms at -12 dBFS, so that the volume in sound.cfg is the level"""
    x = np.asarray(x, float); w = int(.05 * SR); c = np.cumsum(np.r_[0, x ** 2]); x = x / np.sqrt(np.max(c[w:] - c[:-w]) / w) * db(lev); k = min(90, len(x) // 6); x[:k] *= np.linspace(0, 1, k); e = min(1200, len(x) // 5); x[-e:] *= np.linspace(1, 0, e) ** 2; save(n, soft(x))
T = lambda s: np.arange(int(s * SR)) / SR
def slow(n, dt, bw, k=1):
    """k slow random curves (std 1) that close on themselves"""
    f = np.fft.rfftfreq(n, dt); X = (rng.normal(0, 1, (k, len(f))) + 1j * rng.normal(0, 1, (k, len(f)))) * np.exp(-.5 * (f / bw) ** 2); X[:, 0] = 0; y = np.fft.irfft(X, n); return y / y.std(1, keepdims=True)
def shaped(n, fx, dB, ch=1, same=0.):
    """circular noise with the given spectrum (dB per constant fraction of octave at fx), ch channels sharing a part `same`"""
    f = np.fft.rfftfreq(n, 1 / SR); A = 10 ** (np.interp(np.log(np.maximum(f, 5)), np.log(fx), dB, left=-90, right=-90) / 20) / np.sqrt(np.maximum(f, 5)); A[f < 25] = 0; w = [rng.normal(0, 1, (2, len(f))) for _ in range(ch + 1)]; cx = lambda a: a[0] + 1j * a[1]
    return np.array([np.fft.irfft((np.sqrt(same) * cx(w[0]) + np.sqrt(1 - same) * cx(w[c + 1])) * A, n) for c in range(ch)])
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'bandpass', fs=SR, output='sos'), x)
# ------------------------------------------------------------------ loops
def tone(q):
    o = q['o']; f = o * REF / 60; n = 10 * SR; ch = 2 if STEREO(q) else 1; t = np.arange(n) / SR; m = 1000; dt = 10 / m; sd = {1.5: 2.6, 3: 1.1, 6: 1.7, 4.5: 2.1}.get(o, 2.9); up = lambda y: np.interp(t, np.arange(m + 1) * dt, np.r_[y, y[0]])
    A = slow(m, dt, .9, ch + 1) * sd; P_ = slow(m, dt, .9, ch + 1) * min(.12 * o, 1.1); mix = min(1, (f / 500)) * .8; y = []; dph = rng.uniform(-1, 1) * np.pi * min(1, f / 260)
    for c in range(ch): a = np.sqrt(1 - mix ** 2) * A[0] + mix * A[c + 1]; p = np.sqrt(1 - mix ** 2) * P_[0] + mix * P_[c + 1]; y.append(db(up(a) + (c * 2 - 1) * rng.uniform(-.8, .8) * (ch > 1)) * np.cos(2 * np.pi * f * t + up(p) + c * dph))
    loop(q['f'], np.array(y)[:, ::2], CLIP['tone'], SR // 2)                              # up to 600 Hz: half the rate is plenty
def prof(view, r): c, _ = noise(view == 2); k = np.array([np.interp(r, RPM, c[:, j]) for j in range(len(SX))]); return k
def band(q):
    a, b = BANDS[q['band']]; n = int((9 + .37 * q['band']) * SR) // 2 * 2; ch = 2 if STEREO(q) else 1; s = np.mean([prof(q['view'], r) for r in (725, 1175, 1625, 2075)], 0); fx = np.r_[SX, 14000.]; s = np.r_[s, s[-1] - 5]; e = np.minimum(np.log2(fx / (a / 2 ** (1 / 12))), np.log2(b * 2 ** (1 / 12) / fx)) * 6; fine = np.exp(np.linspace(np.log(30), np.log(16000), 900)); lv = np.interp(np.log(fine), np.log(fx), s); ed = np.minimum(np.log2(fine / a), np.log2(b / fine)) * 12
    lv = np.where(ed > -1, lv + np.where(ed < 1, 10 * np.log10(np.clip((ed + 1) / 2, 1e-4, 1)), 0), -200); y = shaped(n, fine, lv, ch, .6 if b < 220 else .25 if b < 600 else .08); m = 600; g_ = slow(m, n / SR / m, 1.2, ch) * (1.0 if b < 900 else .6); t = np.arange(n) / n * m
    y *= db(np.array([np.interp(t, np.arange(m + 1), np.r_[v, v[0]]) for v in g_])); h = 2 if b <= 5000 else 1; loop(q['f'], y[:, ::h], CLIP['band'], SR // h)
CYL = np.random.default_rng(393); CYL_A = np.array([.2, -1.9, 1.5, .6, -1.5, 1.1]); CYL_T = np.array([.1, -.5, .6, .2, -.7, .3]); CYL_C = CYL.normal(0, 1, (6, 5))      # no two cylinders alike: loudness, moment, colour
def knock(q):
    """diesel knock: every ignition is a burst of its own; cylinders differ, and so does each turn (measured: +-.6 dB inside, +-1.2 outside, mixed with the steady noise)"""
    r = q['rpm']; revs = {600: 150, 1000: 220, 1600: 340}[r] // 2 * 2; n = int(round(revs * 60 / r * SR)); out = q['view'] == 5; ch = 2 if STEREO(q) else 1; per = n / (revs * 3); N = revs * 3; tau = {600: .0085, 1000: .0062, 1600: .0045}[r] * SR; s = prof(q['view'], r); fl = {600: .16, 1000: .24, 1600: .38}[r] * (1 if out else 1.5)
    k = np.arange(N); walk = lambda bw: slow(N, 1., bw)[0]; pos = k * per + (CYL_T[k % 6] * .9 + rng.normal(0, .45, N)) * .001 * SR + np.cumsum(rng.normal(0, 1, N)) * 0
    bands = [(380, 760), (760, 1500), (1500, 2700), (2700, 4700), (4700, 9000)]; y = np.zeros((ch, n)); base = CYL_A * (1.5 if out else 1.0)
    common = rng.normal(0, 1.2, N) + walk(.06) * .9
    for j, (a, b) in enumerate(bands):
        lv = base[k % 6] + CYL_C[k % 6, j] * (2.2 if out else 1.6) + common + rng.normal(0, 1.9, N) + walk(.05) * .8; tk = tau * np.exp(rng.normal(0, .28, N)) * (1.25, 1.1, 1, .85, .7)[j]; at = rng.uniform(.06, .22, N) * tk; env = np.zeros(n); u = np.arange(int(tau * 14))
        for p, l, t_, c in zip(pos, lv, tk, at): np.add.at(env, (int(p) + u) % n, 10 ** (l / 10) * np.exp(-u / t_) * np.minimum(u / c, 1))
        env = np.sqrt(env / env.mean() + fl * (1.5, 1.2, 1, 1, 1)[j]); lo = np.where((SX > a * .97) & (SX <= b * 1.03), s, -140); y += shaped(n, SX, lo, ch, .5 if ch > 1 else 0) * env
    loop(q['f'], y, CLIP['knock'])
def wander(n, base, amt, bw, parts):
    m = 800; d = slow(m, n / SR / m, bw)[0] * amt; d -= d.mean(); f = base * (1 + np.interp(np.arange(n) / n * m, np.arange(m + 1), np.r_[d, d[0]])); ph = np.cumsum(f) / SR; ph *= np.round(ph[-1]) / ph[-1]; a = slow(m, n / SR / m, 2., len(parts)); t = np.arange(n) / n * m
    return sum(db(L + sd * np.interp(t, np.arange(m + 1), np.r_[a[i], a[i][0]])) * np.sin(2 * np.pi * ph * k + i) for i, (k, L, sd) in enumerate(parts))
def body(secs):
    """seats, panels, hatches, luggage racks: they answer to bumps, in loose groups; soft noisy knocks of 15-40 ms, no two alike, nothing that ticks"""
    n = secs * SR; y = np.zeros((2, n)); t = 0.
    def put(p, x, pan, a): ix = (int(p * SR) + np.arange(len(x))) % n; y[0, ix] += a * x * np.sqrt(1 - pan); y[1, ix] += a * x * np.sqrt(pan)
    def burst(f, bw, d, rise): m = int(d * 7 * SR) + 200; v = np.arange(m) / SR; x = bp(rng.normal(0, 1, m + 400), f / bw, f * bw, 1)[400:]; return x / x.std() * np.exp(-v / d) * np.minimum(v / rise, 1)
    while t < secs:
        strong = rng.random() ** 2; pan0 = rng.uniform(.2, .8)
        for _ in range(1 + rng.poisson(1.2 + 3.5 * strong)):
            p = t + abs(rng.normal(0, .13)); kind = rng.random(); pan = np.clip(pan0 + rng.normal(0, .2), .05, .95); a = (.25 + .75 * strong) * db(rng.normal(0, 3.5))
            if kind < .42: put(p, burst(rng.uniform(70, 190), 1.5, rng.uniform(.018, .045), .003) + .35 * burst(rng.uniform(300, 700), 1.6, rng.uniform(.010, .022), .002)[:200].sum() * 0, pan, a * 1.0); put(p + rng.uniform(0, .004), burst(rng.uniform(320, 800), 1.8, rng.uniform(.009, .020), .0015), pan, a * .30)
            elif kind < .86:                                    # plastic on metal: a small flurry with uneven gaps, dying away
                f = rng.uniform(700, 2400); g_ = rng.uniform(.018, .05); w_ = p; b_ = a * .20
                for _h in range(rng.integers(1, 5)): put(w_, burst(f * rng.uniform(.75, 1.3), 1.9, rng.uniform(.006, .013), rng.uniform(.0008, .003)), pan, b_ * db(rng.normal(0, 3))); w_ += g_ * np.exp(rng.normal(0, .55)); b_ *= rng.uniform(.45, .9)
            else:                                               # a panel that creaks: rough, gliding, quiet
                d = rng.uniform(.10, .32); m = int(d * SR); v = np.arange(m) / SR; fr = rng.uniform(38, 80) * np.exp(np.interp(v, np.linspace(0, d, 6), np.cumsum(rng.normal(0, .16, 6)))); ph = np.cumsum(fr) / SR; x = bp((np.maximum(0, 1 - 9 * (ph % 1)) + .25 * rng.random(m)) * rng.normal(0, 1, m), rng.uniform(450, 800), rng.uniform(1500, 2600), 1); put(p, x / (x.std() + 1e-9) * np.sin(np.pi * v / d) ** .7, pan, a * .07)
        t += rng.exponential(1.05) + .10
    y = np.array([bp(np.r_[c, c], 42, 7000, 1)[n:] for c in y]); z = shaped(n, [300, 800, 2000, 5000, 9000], [-8, -2, 0, -6, -16], 2); g_ = slow(600, secs / 600, .5, 2); tt = np.arange(n) / n * 600
    z *= db(np.array([np.interp(tt, np.arange(601), np.r_[v, v[0]]) for v in g_]) * 2.5); return y + .10 * y.std() * z / z.std()
def special(q):
    k = q['kind']; st = STEREO(q); n = int(12 * SR)
    if k == 'fan': y = wander(n, 10 * REF / 60, .0007, .5, [(1, 0, 1.3), (2, -8, 3), (3, -13, 3), (4, -16, 3)]); y = y / y.std() + .5 * shaped(n, [150, 300, 1200, 4000], [-6, 0, -2, -12])[0] / 1e0 / max(shaped(n, [150, 300, 1200, 4000], [-6, 0, -2, -12])[0].std(), 1e-9)
    elif k == 'turbo':
        pr = [(1, 0, 4), (2, -7, 4), (3, -20, 3)] if st else [(1, -8, 3), (2, 0, 2.2), (4, -13, 3)]; y = wander(n, 1000., .004, 1.2, pr); sk = wander(n, 1000., .022, 9., pr); y = y / y.std() + (.9 if st else .45) * sk / sk.std()
        if st: z = wander(n, 1000., .004, 1.2, pr); y = np.array([y, .6 * y + .6 * z / z.std()])
    elif k == 'road': fx = [26, 34, 50, 63, 90, 130, 200, 315, 500, 800, 1250, 2000, 4000, 8000]; y = shaped(n, fx, [-3, 1, -1, -2, -1, -1, -2, -4, -8, -10, -14, -20, -30, -42] if st else [-40, -30, -16, -12, -9, -7, -6, -5, -3, 0, -1, -5, -14, -26], 2 if st else 1, .35)
    elif k == 'wind': y = shaped(n, [100, 250, 500, 1000, 2000, 4000, 8000], [-8, -3, 0, -1, -4, -10, -20], 2, .1)
    elif k == 'vent': y = shaped(n, [80, 160, 315, 630, 1250, 2500, 5000, 9000], [-6, -2, 0, -2, -5, -10, -17, -28], 2, .2) + .0
    elif k == 'axle': y = wander(n, 300 / 60 * 3.36 * 17, .003, .8, [(1, 0, 2), (2, -9, 3), (.5, -14, 3)]); y = np.array([y, np.roll(y, int(.0009 * SR))])
    elif k == 'body': y = body(q['secs'])
    loop(q['f'], y, CLIP[k])
for q in layers(): {'tone': tone, 'band': band, 'knock': knock}.get(q['kind'], special)(q)
# ------------------------------------------------------------------ air, from the measured envelopes
EV = json.load(open(D + '/eventi.json')); FE = np.array(EV['freq'])
def air(k, length=None, hp=0, top=1.0):
    E = np.array(EV[k], float); hi = FE > 7500; b = int(np.argmax(hi)); ref = np.where(E[:, b - 3:b] > -50, E[:, b - 3:b], -60).max(1)
    for j in np.where(hi)[0]: E[:, j] = np.maximum(E[:, j], np.where(ref > -50, ref - 2.2 * (j - b + 1), -60))       # recordings stop at 8 kHz, real air does not
    P_ = gaussian_filter1d(np.where(E > -50, 10 ** (E / 10), 0), 1.0, axis=0); n = int(len(E) * .01 * SR) + 400; t = np.arange(n) / SR / .01; y = np.zeros(n)
    for j, f in enumerate(FE):
        if f < hp: continue
        a = np.sqrt(np.interp(t, np.arange(len(P_)), P_[:, j], left=0, right=0)); z = shaped(n, [f / 1.2, f / 1.1, f * 1.1, f * 1.2], [-25, 0, 0, -25])[0]; y += a * z / z.std()
    if length: m = int(length * SR); y = np.r_[y, np.zeros(max(m - len(y), 0))][:m]
    return y / np.abs(y).max()
def modes(s, fs, at=0., noise_=.3, nd=140.):
    n = int(s * SR); t = np.arange(n) / SR - at; u = np.maximum(t, 0); y = sum(a * np.sin(2 * np.pi * f * u + rng.uniform(0, .6)) * np.exp(-u * d) for f, a, d in fs) + noise_ * bp(rng.normal(0, 1, n), 250, 3500) * np.exp(-u * nd); return y * (t >= 0)
def add(s, *p):
    y = np.zeros(int(s * SR))
    for at, a, x in p: i = int(at * SR); m = min(len(x), len(y) - i); y[i:i + m] += a * x[:m] / np.abs(x).max()
    return y
CLACK = lambda s=.35, k=1.: modes(s, [(92 * k, 1, 34), (165 * k, .7, 48), (310 * k, .45, 70), (720 * k, .25, 120), (1350 * k, .14, 190)], noise_=.35, nd=170)
THUD = lambda s=.5: modes(s, [(58, 1, 17), (96, .8, 24), (143, .45, 36), (260, .25, 60), (540, .12, 100)], noise_=.2, nd=90)
slide = lambda s: shaped(int(s * SR), [120, 250, 600, 1500, 3500], [-6, 0, -3, -10, -22])[0] * np.sin(np.pi * np.arange(int(s * SR)) / (s * SR)) ** .8
shot('porta_apre', add(2.5, (0, .5, CLACK(.3, 1.5)), (.02, .55, air('porta_int_a', hp=300)), (.04, .35, air('sfiato_breve', hp=700)), (.25, .13, slide(1.7)), (1.86, .8, THUD()), (1.90, .3, CLACK(.3, 1.2))))
shot('porta_chiude', add(2.6, (0, .35, CLACK(.3, 1.6)), (.03, .4, air('sfiato_medio', hp=500)), (.25, .16, slide(1.65)), (.85, .35, air('porta_int_b', hp=300)), (1.88, 1., THUD()), (1.90, .5, CLACK(.4, .9)), (2.02, .28, air('cambio_b', hp=500))))
shot('freno_mano_ins', add(1.5, (0, .7, CLACK(.25, 2.1)), (.015, 1., air('dentro_a', hp=250)), (.06, .5, air('scarico', hp=700)))); shot('freno_mano_dis', add(.8, (0, .9, CLACK(.25, 1.8)), (.02, .6, air('cambio_c', hp=400)), (.12, .25, THUD(.4))))
shot('freno_mano_ins_est', add(1.7, (0, 1., air('sfiato_lungo')), (0, .25, CLACK()))); shot('freno_mano_dis_est', add(.9, (0, 1., air('sfiato_breve')), (.1, .3, THUD(.4))))
def fischio(s=6.0, f0=2180.0):
    """disc brake squeal (no recording of it: estimated): a few modes of the disc, wavering slowly, a little noise. The loop closes on itself"""
    n = int(s * SR); t = np.arange(n) / SR; m = 600; up = lambda y: np.interp(t, np.arange(m + 1) * s / m, np.r_[y, y[0]]); y = np.zeros(n)
    fm = up(slow(m, s / m, 1.4)[0]) * .006 + up(slow(m, s / m, 7.0)[0]) * .0015; am = db(up(slow(m, s / m, 1.1)[0]) * 3.5)
    for r, a in ((1.0, 1.0), (2.0, .30), (3.0, .10), (1.47, .16), (2.94, .05)):
        f = f0 * r * (1 + fm); tot = f.sum() / SR; f *= round(tot) / tot; ph = 2 * np.pi * np.cumsum(f) / SR; y += a * np.sin(ph + rng.uniform(0, 6.3)) * db(up(slow(m, s / m, 2.0)[0]) * 1.5)
    nz = bp(np.tile(rng.normal(0, 1, n), 2), f0 * .8, f0 * 1.3)[n:]; return (y + nz / nz.std() * .05) * am
loop('freno_fischio', fischio(), -16)
def vary(x): r = np.exp(rng.normal(0, .07)); m = int(len(x) / r); z = np.interp(np.arange(m) * r, np.arange(len(x)), x); t = np.arange(m) / SR; return z * db(1.6 * np.interp(t, np.linspace(0, t[-1], 7), rng.normal(0, 1, 7)))         # same gesture, never the same take
for k in (0, 1, 2):
    shot(f'freno_rilascio_{k}', add(1.0, (0, 1., vary(air('cambio_a', hp=300))), (.07 + .03 * k, (.6, .35, .8)[k], vary(air('rilascio', hp=300))))); shot(f'freno_rilascio_est_{k}', add(1.1, (0, 1., vary(air('rilascio', hp=250))), (.02 + .02 * k, (.6, .8, .4)[k], vary(air('sfiato_medio', hp=800)))))
    u = .66 + (.0, .05, -.04)[k]; shot(f'cambiata_{k}', add(1.35, (.02, .30 * db(rng.normal(0, 2)), CLACK(.25, rng.uniform(1.5, 1.9))), (.04, .16 * db(rng.normal(0, 3)), vary(air('cambio_a', hp=500))), (u, 1., CLACK(.4, rng.uniform(.78, .95))), (u + rng.uniform(.02, .06), .5 * db(rng.normal(0, 2)), THUD(.4)), (u + .08, .12 * db(rng.normal(0, 3)), vary(air('cambio_c', hp=500)))))
    shot(f'cambiata_est_{k}', add(1.35, (.02, .8 * db(rng.normal(0, 2)), vary(air('cambio_a'))), (u, .35, CLACK(.3, rng.uniform(.9, 1.1))), (u + rng.uniform(.02, .06), 1., vary(air('cambio_b', hp=300)))))
shot('scarico_aria', add(2.2, (0, .5, CLACK(.2, 1.4)), (0, 1., air('scarico'))))

# ------------------------------------------------------------------ starter, first ignitions, last turns
n = SR * 2; t = np.arange(n) / SR; w9 = 2 * np.pi * 9 * t; fm = 2 * np.pi * 415 * t + 2.2 * np.sin(w9); am = 1 - .55 * (.5 + .5 * np.sin(w9 + .8)) ** 1.5; y = (np.sin(fm) + .55 * np.sin(2 * fm + 1) + .35 * np.sin(3 * fm) + .18 * np.sin(5 * fm)) * am * .6 + .5 * np.sin(2 * np.pi * 138 * t + .7 * np.sin(w9)) * am
z = shaped(n, [80, 200, 600, 1800, 5000, 11000], [-4, 0, -2, -4, -14, -34])[0]; y += .55 * z / z.std() * am + .7 * np.abs(np.sin(w9 / 2)) ** 9 * np.sin(2 * np.pi * 74 * t); loop('motorino', y, -16.)
s = 1.8; y = np.zeros(int(s * SR)); p = .0; r = 240.; v = np.arange(int(.12 * SR)) / SR
while p < 1.55:
    k = int(p * SR); a = min(1, .55 + p) * np.exp(-max(p - .5, 0) * 2.6) * db(rng.normal(0, 1.8)); h = sum(c * np.sin(2 * np.pi * f * v) * np.exp(-v * d) for f, c, d in ((62, 1, 26), (105, .7, 36), (190, .5, 52), (420, .25, 90))) + .55 * bp(rng.normal(0, 1, len(v)), 500, 5000) * np.exp(-v * 150); m = min(len(v), len(y) - k); y[k:k + m] += a * h[:m]; p += 20 / r; r = min(r + 46, 620)
shot('accensione', y)
y = np.zeros(int(1.9 * SR)); p = .02; r = 560.
while r > 90: k = int(p * SR); w_ = rng.uniform(.8, 1.2, 3); h = modes(.25, [(36 * w_[0], 1, 16), (61 * w_[1], .7, 24), (118 * w_[2], .35, 40)], noise_=.16, nd=60); a = (1.15 - r / 800) * np.exp(-max(p - .9, 0) * 2.5); m = min(len(h), len(y) - k); y[k:k + m] += a * h[:m]; p += 20 / r; r -= 27
shot('spegnimento', y + add(1.9, (1.25, .25 * np.abs(y).max(), CLACK(.3, .7))))
# ------------------------------------------------------------------ cab and bodywork
def hiss(s, a, b, d, atk=.02): t = T(s); return bp(rng.normal(0, 1, len(t)), a, b) * np.minimum(t / atk, 1) * np.exp(-t * d)
n = 8 * SR; x = shaped(n, [700, 1500, 4000, 9000, 14000], [-8, -2, 0, -3, -8], 2, .1); e = np.zeros(n); rain = np.array([rng.normal(0, 1, n) * (rng.random(n) < 260 / SR) for _ in range(2)]); rain = np.array([bp(np.r_[c, c], 900, 7000)[n:] for c in rain]); loop('pioggia', x / x.std() + 1.1 * rain / rain.std(), -17.)
n = 5 * SR; y = shaped(n, [120, 220, 450, 900, 2200, 5000], [-8, 0, -1, -6, -14, -26], 2, .3); w_ = wander(n, 310, .004, 1., [(1, 0, 2), (2, -6, 3), (3, -12, 3)]); loop('rallentatore', y / y.std() + .55 * w_ / w_.std(), -17.)
t = T(.05); ck = lambda f, d: (np.sin(2 * np.pi * f * t) + .5 * rng.normal(0, 1, len(t))) * np.exp(-t * d)
shot('tic', ck(1900, 190) + .3 * ck(700, 120), -20); shot('tac', ck(1350, 200) + .3 * ck(520, 130), -20); shot('interruttore', np.concatenate([ck(950, 160), np.zeros(700), .5 * ck(1500, 220)]), -20); shot('tasto', ck(1200, 210), -20)
t = T(.9); shot('campanello', sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((1318, 1, 5), (2640, .5, 7), (3990, .25, 10), (1322, .5, 5))), -12)
t = T(.09); shot('avm_bip', np.sin(2 * np.pi * 2100 * t), -16); t = T(.35); shot('avm_errore', np.sign(np.sin(2 * np.pi * 420 * t)), -18); t = T(.16); shot('avs_bip', np.sin(2 * np.pi * 1650 * t), -18)
t = T(1.0); loop('clacson', sum(np.tanh(2.2 * np.sin(2 * np.pi * f * t)) for f in (392, 494)) + .3 * np.sin(2 * np.pi * 1176 * t), -9.)
loop('retromarcia', np.sin(2 * np.pi * 1250 * t) * (t < .5) * np.minimum(1, np.minimum(t, np.maximum(.5 - t, 0)) * 200), -12.); t = T(.5); loop('cicalino', np.sin(2 * np.pi * 900 * t) + .3 * np.sin(2 * np.pi * 2700 * t), -12.)
wipe = lambda s: shaped(int(s * SR), [150, 400, 1200, 3500], [-3, 0, -8, -20])[0] * np.sin(np.pi * np.arange(int(s * SR)) / (s * SR)) ** 1.2
shot('tergi', add(1.45, (0, 1, wipe(.68)), (.66, .5, CLACK(.2, 1.1)), (.72, .85, wipe(.68)), (1.38, .4, CLACK(.06, 1.1)))); t = T(.06); ck2 = lambda f, d: (np.sin(2 * np.pi * f * t) + .5 * rng.normal(0, 1, len(t))) * np.exp(-t * d); shot('leva_avs', ck2(820, 130) + .6 * ck2(2100, 260), -18)
t = T(.05); shot('chiave', add(.22, (0, .5, ck2(2600, 240)), (.055, 1, ck2(1750, 170)), (.075, .5, ck2(3900, 300))), -18); shot('sportello', add(.40, (0, .35, ck2(1900, 220)), (.03, .18, wipe(.26)), (.27, 1, CLACK(.12, 1.9))), -18); shot('fungo', add(.25, (0, 1, CLACK(.2, 2.4)), (.012, .5, ck2(1500, 170))), -18)
shot('finestrino', add(1.45, (0, .6, CLACK(.1, 2.6)), (.05, .55, shaped(int(1.15 * SR), [150, 400, 1200, 3500, 7000], [-8, -2, 0, -6, -18])[0] * np.sin(np.pi * np.arange(int(1.15 * SR)) / (1.15 * SR)) ** .5), (1.18, 1, CLACK(.25, 1.5))), -18)
m = int(1.5 * SR); v = np.arange(m) / SR; mot = np.sin(2 * np.pi * 210 * v + .8 * np.sin(2 * np.pi * 35 * v)) + .5 * np.sin(2 * np.pi * 420 * v + 1) + .25 * np.sin(2 * np.pi * 1050 * v); mot = (mot + .7 * shaped(m, [200, 700, 2500, 6000], [-6, 0, -6, -20])[0] / 1.) * np.minimum(1, np.minimum(v / .06, np.maximum(1.5 - v, 0) / .08)); shot('tendina', add(1.6, (0, 1, mot), (1.48, .5, CLACK(.1, 2))), -18)
shot('vano', add(1.7, (0, .7, CLACK(.15, 1.6)), (.10, .10, slide(1.1)), (1.25, 1, THUD(.4)), (1.27, .4, CLACK(.2, .8)))); shot('botola', add(1.7, (0, .6, CLACK(.12, 2)), (.06, .5, air('cambio_c', hp=500)), (.1, .35, slide(1.2)), (1.35, .8, THUD(.3))), -18); t = T(.30); shot('oblit', np.sin(2 * np.pi * 2350 * t) * (t < .10) + np.sin(2 * np.pi * 2950 * t) * ((t > .14) & (t < .28)), -18)
t = T(1.7); shot('gong', sum(a * np.sin(2 * np.pi * f * np.maximum(t - at, 0)) * np.exp(-np.maximum(t - at, 0) * d) for at in (0,) for f, a, d in ((784, 1, 3.4), (1568, .35, 5), (2352, .12, 8))) * (t < .55) + sum(a * np.sin(2 * np.pi * f * np.maximum(t - .55, 0)) * np.exp(-np.maximum(t - .55, 0) * d) for f, a, d in ((622, 1, 2.8), (1244, .35, 4.5), (1866, .12, 7))) * (t >= .55), -18)
n = 9 * SR; y = shaped(n, [90, 180, 360, 800, 1800, 4000, 8000], [-5, 0, -1, -3, -7, -14, -26], 2, .2); w_ = wander(n, 265., .003, 1., [(1, 0, 2), (2, -8, 3), (3, -13, 3)]); loop('int_ventola_clima', y / y.std() + .16 * w_ / w_.std(), -18.)
for k in range(3): shot(f'passo_{k + 1}', add(.3, (0, 1, modes(.25, [(82 + 11 * k, 1, 40), (170 + 20 * k, .5, 60), (420, .2, 90)], noise_=.25)), (.01, .25, hiss(.2, 700, 4000, 34, .004))), -18)
print('file', len(os.listdir(O)), 'MB', round(sum(os.path.getsize(f'{O}/{f}') for f in os.listdir(O)) / 1e6, 1))
