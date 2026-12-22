# run it from the sorgenti folder: python strumenti/fuori.py scratch_folder
# which inside pieces stick out through the roof or the sides
import os, sys; sys.path.insert(0, os.getcwd()); os.environ['EC_ASSETTO'] = '0'      # checked on the model as built, before assetto.py puts the heights right (walls and ceiling move with what hangs from them)
src = open('model.py', encoding='utf-8').read(); i = src.rindex("json.dump("); i = src.rfind('\n', 0, i) + 1
ns = {'__file__': 'model.py', '__name__': 'x'}; exec(compile(src[:i], 'model.py', 'exec'), ns)
import numpy as np
MS, wz, ZT, RI, dome = ns['MS'], ns['wz'], ns['ZT'], ns['RI'], ns['dome']
def prof(y):
    a = np.linspace(np.radians(1), np.pi / 2, 90); return wz(ZT) - RI * (1 - np.cos(a)), ZT + dome(y) * np.sin(a)
for n, m in sorted(MS.items()):
    if not m.V: continue
    V = np.vstack(m.V)[:, :3]; out = []
    for x, y, z in V:
        z -= ns['Z0']
        if abs(y) > 5.6: continue
        if z <= ZT: e = abs(x) - float(wz(z))
        else:
            px, pz = prof(y); e = z - float(np.interp(abs(x), px[::-1], pz[::-1])) if abs(x) < px[0] else abs(x) - px[0]
        if e > .0005: out.append((round(e * 1000, 1), round(float(x), 3), round(float(y), 3), round(float(z), 3)))
    if out: out.sort(reverse=True); print(n, len(out), out[:3])
