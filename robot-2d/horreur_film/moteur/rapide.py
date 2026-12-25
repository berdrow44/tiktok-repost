# rapide.py : grands flous calcules en petit puis agrandis (image quasi identique, beaucoup moins de calcul).
# Charge par compoe.py. Pour revenir a l'ancien calcul : variable d'environnement LENT=1
import cv2, numpy as np
_G = cv2.GaussianBlur
def flou(a, k, sigmaX=0, sigmaY=0, *r, **kw):
    s = sigmaX
    if tuple(k) != (0, 0) or s < 5 or (sigmaY and sigmaY != s) or r or kw or min(a.shape[:2]) < 48: return _G(a, k, sigmaX, sigmaY=sigmaY, *r, **kw)
    f = min(int(s / 2.4), 16, min(a.shape[:2]) // 12)
    if f < 2: return _G(a, k, sigmaX)
    h, w = a.shape[:2]; b = cv2.resize(a, (max(1, round(w / f)), max(1, round(h / f))), interpolation=cv2.INTER_AREA); s2 = (max(s * s - f * f / 6., 1.)) ** .5 / f       # la reduction floute deja un peu
    return cv2.resize(_G(b, (0, 0), s2), (w, h), interpolation=cv2.INTER_LINEAR)
def desfoca(a, z, F, ab, e, folga=.10):
    """meme objectif que lente.desfoca ; les niveaux flous sont calcules en entier a la taille reduite"""
    import lente as L
    H, W = a.shape[:2]; c = L.coc(z, F, ab * e).astype(np.float32); c = np.sign(c) * np.maximum(np.abs(c) - folga * ab * e, 0); fr = np.clip(-c, 0, 34 * e); fu = np.clip(c, 0, 34 * e)
    lin = cv2.pow(np.maximum(a, 0).astype(np.float32), 2.2); y = cv2.transform(lin, np.array([[.3, .59, .11]], np.float32)); lin = lin * (1 + 2.2 * np.clip((y - .62) / .38, 0, 1) ** 2)[..., None]; out = lin.copy(); R = [r * e for r in (1.6, 3.2, 6, 10.5, 17, 27)]
    P = {1: (lin, fu, fr)}
    def niv(f):
        if f not in P: g = lambda x: cv2.resize(x, (W // f, H // f), interpolation=cv2.INTER_AREA); P[f] = (g(lin), g(fu), g(fr))
        return P[f]
    def conv(l, w, r, f): n = cv2.filter2D(cv2.merge([l[..., 0] * w, l[..., 1] * w, l[..., 2] * w, w]), -1, L._disco(r / f), borderType=cv2.BORDER_REPLICATE); return n
    up = lambda x: x if x.shape[:2] == (H, W) else cv2.resize(x, (W, H), interpolation=cv2.INTER_LINEAR)
    def melange(out, g, k): k3 = cv2.merge([k, k, k]); return out + (g - out) * k3
    m = fu.max()
    for i, r in enumerate(R):
        ant = R[i - 1] if i else 0.
        if m <= ant * 1.02: break
        f = 1 if r < 3 else 2 if r < 14 else 4; l, u, _ = niv(f); w = np.clip((u - ant * .45) / (r * .35 + 1e-3), 0, 1) + 1e-4; n = conv(l, w, r, f); g = up(n[..., :3] / n[..., 3:]); out = melange(out, g, np.clip((fu - ant) / (r - ant), 0, 1))
    if fr.max() > 1.2 * e:
        for lo, r in ((1.2, 5.), (6., 12.), (13., 24.)):
            f = 2 if r < 14 else 4; l, _, v = niv(f); w = np.clip((v - lo * e) / (2.5 * e), 0, 1) * (np.clip((r * 1.9 * e - v) / (3 * e), 0, 1) if r < 20 else 1)
            if w.max() < .02: continue
            n = conv(l, w, r * e, f); al = n[..., 3]; g = up(n[..., :3] / np.maximum(n[..., 3:], 1e-3)); out = melange(out, g, up(np.clip(al * 1.15, 0, 1)))
    s = cv2.pow(np.maximum(out, 0), 1 / 2.2); return np.where(s > .92, .92 + .08 * (1 - np.exp(-(s - .92) / .08)), s).astype(np.float32)
def active():
    import lente; cv2.GaussianBlur = flou; lente.desfoca = desfoca
