# farbwurf.py v0.3 · 30.11.2026
# Skizze "geschleuderte Farbe" von oben, reines numpy (ohne Blender):
# Farbteilchen fliegen ballistisch aus dem Schlagpunkt, werden als Dichtefeld mit
# Schwelle gezeichnet (zusammenhaengende Lappen, Faeden, Tropfen) und faerben das
# Papier dort, wo sie landen. Fenster = gepraegtes Quadrat (Passepartout am Quadrat).
import os, sys, numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 else "out/farbwurf"
S = int(os.environ.get("S", 720))
FPS = 24
NF = int(os.environ.get("NF", 96))
SEED = int(os.environ.get("SEED", 7))
SPRAY = float(os.environ.get("SPRAY", 1.0))  # 1 = wie v0.2, 2..3 = viel Spritzer
WET = float(os.environ.get("WET", 0.6))  # 0 pastos-staubig .. 1 feucht-fluessig
rng = np.random.default_rng(SEED)
os.makedirs(OUT, exist_ok=True)

PAPER = np.array([0.955, 0.955, 0.945])
COL = {"gelb": np.array([0xE3, 0xA2, 0x1A]) / 255, "blau": np.array([0x2F, 0x8F, 0xC4]) / 255}
# Schlaege: Bild, Ort (-1..1, y nach oben), Farbe
HITS = [(6, (-0.50, 0.42), "gelb"), (32, (0.47, -0.36), "blau")]

yy, xx = np.mgrid[0:S, 0:S] / (S - 1)
# Rillen des L (Naeherung): Rahmen, senkrechter und waagerechter Spalt
g = 0.018
groove = (xx < 0.045) | (xx > 0.955) | (yy < 0.045) | (yy > 0.955)
groove |= (np.abs(xx - 0.275) < g) & (yy < 0.735)
groove |= (np.abs(yy - 0.720) < g) & (xx > 0.275)
land = (~groove).astype(float)
land_soft = gaussian_filter(land, 1.2)
paper_grain = gaussian_filter(rng.normal(0, 1, (S, S)), 0.8) * 0.5 + gaussian_filter(rng.normal(0, 1, (S, S)), 6) * 2.0


def emit(center, n):
    cx, cy = (center[0] + 1) / 2, (1 - center[1]) / 2
    nfil = int(rng.integers(16, 24) * SPRAY ** 0.6)
    ang = rng.uniform(0, 2 * np.pi, nfil)
    wj = rng.pareto(1.2, nfil) + 0.25
    wj /= wj.sum()
    j = rng.choice(nfil, n, p=wj)
    reach = rng.uniform(0.18, 0.62, nfil) * (0.6 + 2.2 * wj / wj.max()) ** 0.5
    curve = rng.normal(0, 0.5, nfil)
    width = rng.uniform(0.003, 0.010, nfil) * (0.7 + 1.5 * wj / wj.max())
    u = rng.random(n) ** 0.7
    # Tropfenbildung: Teilchen ziehen sich entlang des Fadens zu Clustern zusammen
    cent = np.sort(rng.random((nfil, 9)) ** 1.3, axis=1)  # unregelmaessige Tropfenabstaende
    cent[:, rng.integers(3, 9):] = 2.0
    uc = cent[j, np.argmin(np.abs(cent[j] - u[:, None]), axis=1)]
    uc = np.where(uc > 1.5, u, uc) + rng.normal(0, 0.012, n)
    a = ang[j]
    sp = reach[j] * (0.08 + 0.92 * u) * 2.3
    off = rng.normal(0, 1, n) * width[j]
    core = rng.random(n) < 0.42
    sp[core] = rng.lognormal(-2.0, 0.75, core.sum()) * (1 + 0.5 * np.cos(rng.integers(5, 9) * rng.uniform(0, 2 * np.pi, core.sum()))); a[core] = rng.uniform(0, 2 * np.pi, core.sum())
    spat = rng.random(n) < min(0.03 * SPRAY, 0.30)
    ns = int(spat.sum())
    # Spritzer als Tropfengruppen: gleiche Bahn, kleine Streuung -> runde Tropfen unterschiedlicher Groesse
    ng = max(12, int(70 * SPRAY))
    gw = rng.pareto(1.1, ng) + 0.2; gw /= gw.sum()
    gi = rng.choice(ng, ns, p=gw)
    gsp = rng.uniform(0.25, 1.9, ng) * (0.7 + 0.6 * rng.random(ng))
    gang = rng.uniform(0, 2 * np.pi, ng)
    sp[spat] = gsp[gi] + rng.normal(0, 0.004, ns); a[spat] = gang[gi] + rng.normal(0, 0.004, ns)
    vz = 0.35 + 0.75 * u + rng.normal(0, 0.03, n)
    vz[core] = rng.uniform(0.05, 0.4, core.sum())
    vz[spat] = rng.uniform(0.25, 0.9, ns)[gi] if ns else vz[spat]
    m = rng.lognormal(0, 0.5, n)
    m[spat] *= 0.9
    return dict(x=np.full(n, cx), y=np.full(n, cy), vx=np.cos(a) * sp, vy=np.sin(a) * sp,
                z=np.full(n, 0.002), vz=vz, m=m, air=np.ones(n, bool), u=u, uc=uc, off=off,
                ca=np.cos(a), sa=np.sin(a), curve=curve[j], core=core | spat, t=0.0, c0=(cx, cy))


def pos(p):
    """Zeichenposition: Faden kruemmt sich, Teilchen ziehen sich zu Tropfen zusammen."""
    k = float(np.clip((p["t"] - 0.08) / 0.5, 0, 1)) * 0.85 * (~p["core"]) * (p["u"] > 0.25)
    r = np.hypot(p["x"] - p["c0"][0], p["y"] - p["c0"][1])
    r2 = r * (1 + k * (p["uc"] - p["u"]) / np.maximum(p["u"], 0.1))
    bend = p["curve"] * r2 * r2 * 1.2
    px = p["c0"][0] + p["ca"] * r2 - p["sa"] * (p["off"] * (1 - 0.6 * k) + bend)
    py = p["c0"][1] + p["sa"] * r2 + p["ca"] * (p["off"] * (1 - 0.6 * k) + bend)
    return np.where(p["core"], p["x"], px), np.where(p["core"], p["y"], py)


def splat(x, y, w):
    ix = np.clip((x * (S - 1)).astype(int), 0, S - 1)
    iy = np.clip((y * (S - 1)).astype(int), 0, S - 1)
    ok = (x > -0.02) & (x < 1.02) & (y > -0.02) & (y < 1.02)
    f = np.zeros((S, S))
    np.add.at(f, (iy[ok], ix[ok]), w[ok])
    return f


groups = []
stain = {k: np.zeros((S, S)) for k in COL}
wetmap = np.zeros((S, S))
DT, G, DRAG = 1 / FPS * 0.42, 3.2, 1.6  # Zeitlupe
N = int(os.environ.get("N", 220000))
KST = 0.9 * (S / 720) ** 2 * 220000 / N

for f in range(NF):
    for hf, c, name in HITS:
        if f == hf:
            groups.append((name, emit(c, N)))
    img = np.broadcast_to(PAPER, (S, S, 3)).copy()
    air_layers = []
    for name, p in groups:
        a = p["air"]
        p["vx"][a] *= (1 - DRAG * DT); p["vy"][a] *= (1 - DRAG * DT)
        p["x"][a] += p["vx"][a] * DT; p["y"][a] += p["vy"][a] * DT
        p["vz"][a] -= G * DT; p["z"][a] += p["vz"][a] * DT
        p["t"] += DT
        PX, PY = pos(p)
        hit = a & (p["z"] <= 0)
        if hit.any():
            d = splat(PX[hit], PY[hit], p["m"][hit])
            d = gaussian_filter(d, 1.6) * 0.75 + gaussian_filter(d, 4.5) * 0.25
            stain[name] += d * land_soft
            wetmap += d
            p["air"][hit] = False
        a = p["air"]
        if a.any():
            # Parallaxe: hoehere Farbe erscheint etwas weiter aussen/groesser
            dens = splat(PX[a], PY[a], p["m"][a] * (1 + 1.2 * p["z"][a]))
            zmean = splat(PX[a], PY[a], p["m"][a] * p["z"][a])
            air_layers.append((name, dens, zmean))
    wetmap *= 0.93
    # Papierfaerbung: lasierend bis satt, Trocknungsrand, Papierkoernung
    for name in COL:
        d = stain[name]
        k = 1 - np.exp(-d * KST)
        edge = np.clip(k - gaussian_filter(k, 5), 0, 1) * 0.9
        k = np.clip(k * (1 + 0.06 * paper_grain) + edge * 0.35, 0, 1) * land_soft
        tone = COL[name] * (1 - 0.10 * edge[..., None]) * (1 - 0.10 * np.clip(wetmap * 0.02, 0, 1))[..., None]
        img = img * (1 - k[..., None]) + tone * k[..., None]
    # Farbe in der Luft: Schatten, dann Koerper mit weicher Schwelle
    for name, dens, zmean in air_layers:
        b = gaussian_filter(dens, 1.5 + 0.8 * WET)
        body = np.clip((b * (720 / S) ** 2 * 220000 / N - 0.30) / 0.45, 0, 1)
        body = body * body * (3 - 2 * body)
        haze = np.clip(gaussian_filter(dens, 5) * 0.05 * (1 - WET), 0, 0.35)
        h = gaussian_filter(zmean, 3) / (gaussian_filter(dens, 3) + 1e-3)
        off = int(6 + 14 * float(np.clip(h[body > 0.3].mean() if (body > 0.3).any() else 0, 0, 1)))
        sh = np.roll(np.roll(gaussian_filter(body, 5), off, 0), off // 2, 1) * 0.16
        img *= (1 - sh[..., None])
        thick = np.clip(gaussian_filter(dens, 2.5) * 0.12, 0, 1)
        gy, gx = np.gradient(gaussian_filter(b, 1.5))
        light = np.clip(-(gx + gy) * 0.9, -0.12, 0.2) * (0.3 + 0.7 * WET)
        tone = COL[name] * (1.0 - 0.07 * thick[..., None]) + light[..., None] * 0.6
        al = np.clip(body * (0.80 + 0.2 * thick) + haze, 0, 1)
        img = img * (1 - al[..., None]) + np.clip(tone, 0, 1) * al[..., None]
    # Praegung andeuten
    img *= (1 - 0.05 * (land_soft < 0.5))[..., None]
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/f{f:04d}.png")
print("fertig", OUT)
