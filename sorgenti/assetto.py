"""Quote verticali nominali del 380.12.35.

Il bus del rilievo fotografico (rif/) e' seduto dietro: la cassa pende di 0.0088 rad attorno all'asse anteriore (y = 3.2), mentre
ruote e pavimento restano alle quote di scheda. Il modello e' stato costruito leggendo le altezze "come fotografate" (coda e fiancata
posteriore 6-8 cm piu' basse del vero, frontale 2 cm piu' alto) e, per la fascia dei finestrini e il tetto, dal disegno della scheda
(5-6 cm piu' bassi del vero). Qui sta la correzione che porta tutto alle quote nominali, controllata sulle otto foto del rilievo con
il modello inclinato come il bus (rif/sopra.py) e sulla scheda Iveco: altezza 3265 al tetto del gruppo clima, davanzale dei
finestrini 1.857, bordo alto della fascia 2.925, giunto degli sportelli 1.268, bordo inferiore 0.33 fra gli assi, 0.30 dietro
le ruote posteriori, 0.39 sotto il paraurti posteriore.

dz(y, z): quanto sale un punto della carrozzeria che il modello mette a (y, z); z e' l'altezza vera prima della correzione.
dzi(y, z): lo stesso per l'arredo: quello che poggia sul pavimento resta dov'e', quello che sta su pareti e soffitto segue la cassa.
pre(y, zn): l'altezza a cui disegnare (o modellare) cio' che deve finire a zn.
EC_ASSETTO=0 spegne la correzione (controlli in rif/ e fuori.py)."""
import os
import numpy as np
OFF = os.environ.get('EC_ASSETTO', '1') == '0'
PEND, PERNO, CODA = .0088, 3.2, .081
ZK = (.305, .335, 1.06, 1.28, 1.60, 1.80, 1.83, 2.80, 2.86, 3.075, 3.19)
def _u(y): return np.minimum(PEND * (PERNO - y), CODA)                  # cio' che e' stato letto come fotografato al suo y
def _r(y, a, b): return np.clip((y - a) / (b - a), 0, 1)                  # 0 fino ad a, 1 da b
def _prof(y):
    u = _u(y); I = lambda ys, vs: np.interp(y, ys, vs)
    # bordo inferiore: letto sulla foto di fianco e sulle due di tre quarti posteriori
    e = I((-5.75, -5.06, -4.34, -3.63, -3.36, -2.16, -1.9, 2.4, 2.85, 4.05, 4.74, 5.11, 5.48, 5.70), (CODA, 0, 0, .013, .026, .026, .028, .028, .020, .020, .004, -.016, -.020, -.025))
    # pannelli bassi: rigidi con la coda dietro la ruota posteriore e col frontale davanti a quella anteriore; i passaruota restano tondi
    b = 1 - _r(y, -3.38, -3.28); f = _r(y, 3.97, 4.07); m = I((-3.28, -2.16, -1.9, 2.4, 2.85, 3.97), (.026, .026, .028, .028, .020, .020)); lo = (b + f) * u + (1 - b - f) * m
    # giunto degli sportelli e fascia sotto i finestrini
    b = 1 - _r(y, -3.38, -2.16); f = _r(y, 3.49, 3.97); g = (b + f) * u + (1 - b - f) * -.012; c = (b + f) * u + (1 - b - f) * .028
    # finestrini e tetto: la coda (lunotto, cofano, fanali) sale tutta insieme, il frontale e' un pezzo a se' dal giunto nel montante largo
    b = 1 - _r(y, -5.90, -5.82); f = _r(y, 3.49, 3.60); t = _r(y, 3.528, 3.542); p = 1 - _r(y, -4.1, -3.5)
    k = lambda v, rv, w: b * rv + (1 - b) * (w * u + (1 - w) * v)
    # la fascia nera va da 1.857 a 2.925, il vetro da 1.915 a 2.87: sotto il vetro c'e' un profilo di 6 cm (tre quarti posteriori del rilievo)
    return [e, lo, lo, g, c, k(.057, CODA, f), k(.085, CODA, f), k(.070, CODA, f), k(.065, CODA, t), k(.060 + .008 * p, .078, t), k(.0627 + .0123 * p, .075, t)]
def dz(y, z):
    y = np.asarray(y, float); z = np.asarray(z, float)
    if OFF: return np.zeros(np.broadcast(y, z).shape)
    V = _prof(y); out = np.where(z <= ZK[0], V[0], V[-1]) + 0 * z
    for i in range(len(ZK) - 1):
        t = (z - ZK[i]) / (ZK[i + 1] - ZK[i]); out = np.where((z > ZK[i]) & (z <= ZK[i + 1]), V[i] + t * (V[i + 1] - V[i]), out)
    return out
def dzi(y, z):
    t = np.clip((np.asarray(z, float) - 1.30) / .48, 0, 1); return dz(y, z) * t * t * (3 - 2 * t)
def pre(y, zn):
    """inverse of z -> z + dz(y, z) (monotone)"""
    a, b = zn - .2, zn + .2
    for _ in range(40):
        c = (a + b) / 2
        if c + float(dz(y, c)) < zn: a = c
        else: b = c
    return (a + b) / 2
if __name__ == '__main__':
    for y in (-6.0, -5.7, -5.0, -3.6, -3.33, -2.76, 0, 3.0, 3.45, 3.55, 4.5, 5.5, 6.0):
        print('%6.2f' % y, ' '.join('%5.1f' % (100 * float(dz(y, z))) for z in (.30, .42, 1.06, 1.16, 1.28, 1.60, 1.80, 2.83, 2.86, 3.075, 3.19)))
