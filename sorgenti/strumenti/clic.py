"""(load the paths first: . ../percorsi.sh)  Clicks every switch of the bus where the game says it is, and checks that the right one answers."""
import subprocess, re, sys, os
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__))); G = os.environ['OPENOMSI']; S = os.path.abspath('shots'); os.makedirs(S, exist_ok=True); S = S.replace('\\', '/'); BUS = sys.argv[1] if len(sys.argv) > 1 else 'EuroClass'
env = dict(os.environ, OMSI_NO_PRESENCE='1', OMSI_NO_UPDATE='1')
def run(tag, view, click=None):
    c = [G + '/openomsi.exe', '--root', os.environ['OMSI2'], '--map', 'maps/Grundorf/global.cfg', '--bus', f'Vehicles/Iveco_EuroClass/{BUS}.bus', '--date', '2012-06-12', '--time', '11:00', '--size', '1280x720', *view, '--click', click or '640,360', '--offscreen', f'{S}/k_{tag}.png']
    for _ in range(2):
        try: return subprocess.run(c, cwd=G, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=45).stdout.decode('utf-8', 'replace')
        except subprocess.TimeoutExpired: print('  bloccato', tag, click, flush=True)
    return ''
cam = lambda *a: ['--view', 'free', '--cam', subprocess.run([sys.executable, 'cam.py', *map(str, a)], capture_output=True, text=True).stdout.strip()]
D = lambda y, p: ['--view', 'driver', f'--look={y},{p}']
V = {'d1': D(0, -30), 'd2': D(30, -32), 'd3': D(50, -40), 'd4': D(-45, -35), 'd5': D(10, -50), 'd6': D(60, -25), 'd7': D(0, 5), 'd8': D(-70, -10), 'd9': D(30, -60), 's1': cam(.1, 3.0, 2.1, .2, 2.1, 2.8), 's2': cam(.1, -.4, 2.1, .2, -1.3, 2.8), 's3': cam(0, 4.6, 2.2, .95, 4.9, 2.5), 's4': cam(.1, -1.3, 2.2, .95, -1.5, 2.5), 's5': cam(.5, 5.2, 1.9, .5, 4.6, 1.6), 's6': cam(.2, 4.7, 1.7, .8, 5.5, 1.1), 'o1': cam(4.2, 3.2, 1.6, 1.2, 1.9, .8), 'o2': cam(-4.2, .6, 1.6, -1.2, 1.4, .8), 'o3': cam(2.6, 4.9, 1.5, 1.2, 4.6, 1.1), 's7': cam(.1, 1.2, 2.1, -1.1, .14, 1.75)}
P = lambda y, p: ['--view', 'pax', f'--look={y},{p}']
V = V | {'d10': D(-65, -55), 'd11': D(-50, -60), 'd12': D(75, -35), 'p1': P(0, 0), 'p2': P(90, 0), 'p3': P(-90, 0), 'p4': P(180, -10), 'p5': P(20, 25), 'p6': P(60, -10), 'u1': ['--view', 'outside', '--look=90,-5'], 'u2': ['--view', 'outside', '--look=-90,-5'], 'u3': ['--view', 'outside', '--look=130,-5']}
SOLO = sys.argv[2].split(',') if len(sys.argv) > 2 else None
SALA = ('Botola', 'Emergenza', 'Obliteratrice', 'door_haltewunsch', 'Vano', 'bus_doorfront0_external')
pat = re.compile(r"switch '([^']+)' at screen \((-?\d+), (-?\d+)\)")
with ThreadPoolExecutor(3) as ex: O = dict(zip(V, ex.map(lambda k: pat.findall(run(k, V[k])), V)))
for k in [k for k in V if not O[k]]: O[k] = pat.findall(run(k, V[k])); print('inquadratura ripetuta', k, len(O[k]), flush=True)
best = {}
for k, L in O.items():
    for e, x, y in L:
        x, y = int(x), int(y)
        if 20 < x < 1260 and 20 < y < 700 and not (x < 320 and y > 460) and (x, y) not in [b[3:] for b in best.get(e, [])]: best.setdefault(e, []).append(((k[0] == 'd') == e.startswith(SALA), abs(x - 640) + abs(y - 360), k, x, y))
tutti = {e for L in O.values() for e, _, _ in L}; SOLO and tutti.intersection_update(SOLO)
def prova(e):
    esito = 'mai in vista'
    for _, _, k, x, y in sorted(best.get(e, []))[:5]:
        t = run('c', V[k], f'{x},{y}'.replace(' ', '')) if False else run(f'c{abs(hash(e)) % 10**6}', V[k], f'{x},{y}'); ev = re.findall(r'mouse event (\S+)', t); hit = re.findall(r"hit mesh \d+ '([^']+)'", t)
        print(e, 'ok' if e in ev else 'NO', k, x, y, hit, flush=True)
        if e in ev: return e, True, f'{k} ({x},{y}) {hit}'
        esito = f'{k} ({x},{y}) risponde {ev} {hit}'
    return e, False, esito
with ThreadPoolExecutor(3) as ex: R = list(ex.map(prova, sorted(tutti)))
print(len(tutti), 'comandi; giusti', sum(r[1] for r in R))
for e, ok, d in R:
    if not ok: print('NO', e, d)
