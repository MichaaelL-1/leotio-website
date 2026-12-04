# Leotio Studios Flow-Farbe v0.5 · 04.12.2026: v0.5: Fehler im Endbild behoben (Boden-Ebenen der Schlaege lagen deckungsgleich, Gelb ging verloren: jetzt versetzt; Alpha nie negativ), Flaechigkeit FLA und Spritzer SPR (Startwerte 1,4 und 2,5, aus der Vorschau-Seite), weichere Rillenkante; v0.4: v0.4: Mesh-Glaettung (Blur Position), schmale zerrissene Zungen mit Tropfen, eigene Blau-Form, Rillen weich (Farbe zieht an der Kante zurueck, Rand satter), lasierend-unregelmaessige Faerbung, Staubhauch aus Spritzern; v0.3: v0.3: Wurfrichtung (THROW), gestreckter Klecks mit Zungen ohne Loch, feinere Oberflaeche (14000 Kern-Blobs), gebogene unregelmaessig reissende Faeden, Rille nur beim Einziehen frei, Rand ausgefranst; v0.2: v0.2: Material per Set-Material-Knoten (v0.1 war weiss), unregelmaessiger Klecks, gebogene gerichtete Faecher, weniger Perlen; v0.1: geschleuderte feuchte Farbe: Straenge (Ligamente) aus Blobs, die per Points-to-Volume/Volume-to-Mesh zu zusammenhaengenden Faeden und Tropfen verschmelzen; Klecks mit Kranz, Satellitentropfen; Boden-Faerbung aus den gelandeten Spuren derselben Farbe, kein Materialwechsel. Aufruf: blender -b --python flow_farbe.py -- AUSGABEORDNER
import bpy, math, os, sys, time, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene
from mathutils import Vector
import numpy as np
E = os.environ.get
OUT = os.path.abspath(sys.argv[sys.argv.index('--') + 1]); os.makedirs(OUT, exist_ok=True)
TF = int(E('TF', '100')); RX, RY = int(E('RX', '640')), int(E('RY', '360'))
sc, cam = scene.build(28.0, (RX, RY), int(E('SPP', '16')))
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = TF
if E('WINDOW') == '1':   # Passepartout am Quadrat: nur das Fenster rendern (Border + Crop), Rest wird verdeckt
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x = 680 / 1920, 1240 / 1920; sc.render.border_min_y, sc.render.border_max_y = (1080 - 820) / 1080, (1080 - 260) / 1080
SIM = E('SIM', '')
def lin3(h): return [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
FA = int(E('FA', '4')); GAP = int(E('GAP', '26')); OFF = 30 - FA   # Filmbild = Bild + OFF (Schlag 1 liegt im Film bei Bild 30)
PA = float(E('PASTEL', '0.25'))
Y = lin3('E3A21A'); Bl = lin3('2F8FC4')
YEFF = [l * k for l, k in zip(Y, [float(v) for v in E('YCM', '1,1.2,1.6').split(',')])]      # Indischgelb ohne Gruen-/Ocker-Kippen
BEFF = [l * (1 - PA) + PA * 0.8 for l in Bl]                                                     # Coelinblau, pastelliger
HITS = [dict(f=FA, p=(-0.5, 0.42), col=YEFF, sz=1.0), dict(f=FA + GAP, p=(0.47, -0.36), col=BEFF, sz=float(E('SZ2', '1.0')))]

# --- Licht, Kamera
for o_ in bpy.data.objects:
    if o_.type == 'LIGHT':
        el, az = math.radians(float(E('SUNEL', '30'))), math.radians(135)
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        o_.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o_.data.energy = float(E('SUNE', '4.5')); o_.data.angle = math.radians(float(E('SUNA', '25'))); o_.data.color = (1, 1, 1)
wn = sc.world.node_tree.nodes['Background']; wn.inputs['Color'].default_value = (0.95, 0.95, 0.95, 1)
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = cam.location.z; cam.data.dof.aperture_fstop = float(E('DOFN', '0.2'))
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = float(E('MBLUR', '1.2'))
sc.cycles.transparent_max_bounces = int(E('TBOUNCE', '64'))   # dichte Lagen teiltransparenter Koerner: bei zu wenigen Bounces wird der Strahl abgebrochen und das Bild dunkel
sc.cycles.volume_bounces = 8; sc.cycles.max_bounces = max(sc.cycles.max_bounces, 8)


import gzip, struct
FXMIN = 0.0
HUSE = [int(v) for v in E('HITS', '0,1').split(',') if v.strip()]
VOX = float(E('VOX', '0.0022')); GRAV = 9.81; KDRAG = float(E('KDRAG', '0.9'))
TSOAK0, TSOAK1, TDRY0, TDRY1 = float(E('TS0', '1.1')), float(E('TS1', '1.6')), float(E('TD0', '1.4')), float(E('TD1', '2.2'))
def sstep(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
# --- Boden-Maske (nur Quadrat, Rillen frei)
GE = 1.15; NBD = int(E('NBD', '768'))
_gi = (np.arange(NBD) + 0.5) / NBD * 2 * GE - GE; GXg, GYg = np.meshgrid(_gi, _gi)
def gblur(A, s):
    F = np.fft.rfft2(A); fy = np.fft.fftfreq(A.shape[0])[:, None]; fx = np.fft.rfftfreq(A.shape[1])[None, :]
    return np.fft.irfft2(F * np.exp(-2 * np.pi ** 2 * s ** 2 * (fx ** 2 + fy ** 2)), s=A.shape)
_ug, _vg = (GXg + 1.0) / 0.01, (1.0 - GYg) / 0.01; _W = 7.881; _m = 0.2
_grd = ((_ug < _W + _m) | (_ug > 200 - _W - _m) | (_vg < _W + _m) | (_vg > 200 - _W - _m) | ((_ug > 54.638 - _m) & (_ug < 62.519 + _m) & (_vg < 145.362 + _m)) | ((_vg > 137.481 - _m) & (_vg < 145.362 + _m) & (_ug > 54.638 - _m)))
BMASK = np.clip(1.0 - gblur(_grd.astype(np.float32), 3.5), 0, 1) * ((np.abs(GXg) < 1.0) & (np.abs(GYg) < 1.0))
GSOFT = np.clip(gblur(_grd.astype(np.float32), 5.0) * 1.5, 0, 1)
def groove_soft(x, y):   # 0 = weit weg von der Rille, 1 = in der Rille (weicher Uebergang ueber ~1 cm)
    ix = np.clip(((x + GE) / (2 * GE) * NBD).astype(np.int32), 0, NBD - 1); iy = np.clip(((y + GE) / (2 * GE) * NBD).astype(np.int32), 0, NBD - 1); return GSOFT[iy, ix]
def in_groove(x, y):   # Rillenmaske fuer Punkte (Logo-Einheiten)
    u, v = (x + 1.0) / 0.01, (1.0 - y) / 0.01
    return (u < _W + 0.5) | (u > 200 - _W - 0.5) | (v < _W + 0.5) | (v > 200 - _W - 0.5) | ((u > 54.638 - 0.5) & (u < 62.519 + 0.5) & (v < 145.362 + 0.5)) | ((v > 137.481 - 0.5) & (v < 145.362 + 0.5) & (u > 54.638 - 0.5))
LFN = gblur(np.random.default_rng(11).standard_normal((NBD, NBD)).astype(np.float32), 14.0); LFN = LFN / max(float(LFN.std()), 1e-6)   # grosse Flecken: lasierend bis satt
FLA = float(E('FLA', '1.4')); SPRM = float(E('SPR', '2.5'))   # Flaechigkeit und Spritzer (Vorschau-Seite, Version 2)
FRN = gblur(np.random.default_rng(9).standard_normal((NBD, NBD)).astype(np.float32), 2.2); FRN = FRN / max(float(FRN.std()), 1e-6)   # ausgefranster Rand
PGR = gblur(np.random.default_rng(5).standard_normal((NBD, NBD)).astype(np.float32), 0.8); PGR = PGR / max(float(PGR.std()), 1e-6)

class Wurf:
    """Alle Spuren eines Schlags: Schwall (gestreckt, schraeg), Kern-Klecks mit Zungen, Straenge (gebogen, reissen in ungleiche Tropfen), Spritzer."""
    def __init__(self, hi, h):
        rng = np.random.default_rng(300 + hi); self.h = h; self.hi = hi; px, py = h['p']
        THR = [float(v) for v in E('THROW', '-0.65,-2.2').split(',')]; TH0 = THR[hi % len(THR)]; self.TH0 = TH0; PHI = [dict(fan=0.40, stretch=0.9, rfin=0.23, nt=7, nth=12), dict(fan=0.85, stretch=1.55, rfin=0.27, nt=9, nth=16)][hi % 2]; FANW = float(E('FAN', PHI['fan']))
        def pick_th():
            u = rng.random()
            if u < float(E('BACKP', '0.10')): return TH0 + np.pi + rng.normal(0, 0.6)   # wenige entgegen
            return TH0 + rng.normal(0, FANW)
        S = []; g = 0
        def add_strand(th, el, v, r0, dtau):
            sp = float(E('SPC', '0.5')) * r0; npnt = int(np.clip(v * np.cos(el) * dtau / sp, 12, 420)); u = np.linspace(0, 1, npnt); idx = np.arange(npnt)
            return dict(curv=np.full(npnt, rng.normal(0, float(E('CURVF', '1.6')))), th=np.full(npnt, th), el=np.full(npnt, el), v=v * (1 + float(E('VSPR', '0.22')) * (u - 0.5)), r0=np.full(npnt, r0), tau=dtau * u,
                        grp=np.full(npnt, g), idx=idx, lam1=np.full(npnt, rng.uniform(2.5, 9)), lam2=np.full(npnt, rng.uniform(9, 26)), ph1=np.full(npnt, rng.uniform(0, 6.3)), ph2=np.full(npnt, rng.uniform(0, 6.3)), kind=np.zeros(npnt, np.int8))
        NG = int(E('NGRP', round(5 * max(1.0, FLA ** 0.6)))); NS = int(E('NSNG', round(14 * SPRM ** 0.7)))
        for gi in range(NG):   # Zungen/Lappen: 2-3 benachbarte dicke Straenge
            th0 = pick_th(); nn = rng.integers(2, 4); el0 = np.radians(rng.uniform(8, 35)); v0 = float(np.exp(rng.normal(np.log(float(E('VTON', '3.8'))), 0.35)))
            for k in range(nn):
                S.append(add_strand(th0 + np.radians(rng.normal(0, 3.0)) * (k + 1) * 0.6, el0 + np.radians(rng.normal(0, 3)), v0 * rng.uniform(0.9, 1.1), rng.uniform(0.0045, 0.0095) * float(E('TH', '1.0')) * (0.7 + 0.5 * FLA) / 1.2, rng.uniform(0.07, 0.15))); g += 1
        for si in range(NS):   # einzelne ungleich duenne Faeden
            S.append(add_strand(pick_th(), np.radians(rng.uniform(6, 50)), float(np.exp(rng.normal(np.log(float(E('VSTR', '4.4'))), 0.45))), float(np.exp(rng.normal(np.log(0.0028), 0.35))) * float(E('TH', '1.0')) * (0.8 + 0.3 * FLA) / 1.1, rng.uniform(0.05, 0.12))); g += 1
        ND = int(E('NDRP', round(2200 * SPRM))); lr = np.exp(rng.normal(np.log(0.0020), 0.55, ND)).clip(0.0011, 0.012)   # Spritzer unterschiedlicher Groesse
        thd = np.array([pick_th() if rng.random() < 0.8 else rng.uniform(0, 6.3) for _ in range(ND)])
        S.append(dict(curv=rng.normal(0, 0.9, ND), th=thd, el=np.radians(rng.uniform(5, 65, ND)), v=np.exp(rng.normal(np.log(4.0), 0.5, ND)), r0=lr, tau=rng.uniform(0, 0.14, ND), grp=np.full(ND, g), idx=np.zeros(ND, int), lam1=np.full(ND, 5.0), lam2=np.full(ND, 12.0), ph1=np.zeros(ND), ph2=np.zeros(ND), kind=np.ones(ND, np.int8)))
        self.A = {k: np.concatenate([s_[k] for s_ in S]) for k in S[0]}; A = self.A; n = len(A['th'])
        r_launch = 0.10 + 0.05 * rng.random(n); self.x0 = px + np.cos(A['th']) * r_launch; self.y0 = py + np.sin(A['th']) * r_launch; self.z0 = 0.03 + 0.03 * rng.random(n)
        self.vh = A['v'] * np.cos(A['el']); self.vz = A['v'] * np.sin(A['el'])
        self.sl = (self.vz + np.sqrt(self.vz ** 2 + 2 * GRAV * (self.z0 - 0.003))) / GRAV
        # Kern-Klecks (gefuellt, in Wurfrichtung gestreckt) und Zungen
        NC = int(E('NCORE', round(min(30000, 14000 * FLA ** 1.2)))); u1 = rng.random(NC); ph = rng.uniform(0, 2 * np.pi, NC)
        hk = rng.integers(2, 9, 6); ha = rng.uniform(0.04, 0.12, 6) * float(E('RIRR', '1.4')); hp = rng.uniform(0, 6.3, 6)
        env = 1 + sum(ha[i] * np.sin(hk[i] * ph + hp[i]) for i in range(6)) + float(E('STRETCH', PHI['stretch'])) * np.clip(np.cos(ph - TH0), 0, 1) ** 2
        Rf = float(E('RFIN', PHI['rfin'])) * np.sqrt(FLA) * env * np.sqrt(u1)
        fx = px + Rf * np.cos(ph); fy = py + Rf * np.sin(ph); cr0 = 0.06 * np.sqrt(rng.random(NC)); sx = px + cr0 * np.cos(ph); sy = py + cr0 * np.sin(ph)
        crad = float(E('CRAD', '0.0085')) * (0.85 + 0.2 * FLA) * rng.uniform(0.8, 1.25, NC); tsc = np.full(NC, 1.0)
        NT = int(E('NTONG', PHI['nt'])); NPT = int(E('NPTONG', '1300')); NTH = int(E('NTHR', round(PHI['nth'] * SPRM ** 0.8))); TX, TY, TS, TR = [], [], [], []
        for k in range(NT):
            tht = TH0 + (np.pi + rng.normal(0, 0.5) if k >= NT - 2 else rng.normal(0, 0.5)); Lt = float(np.exp(rng.normal(np.log(0.55), 0.4))) * (0.35 if k >= NT - 2 else 1.0); wt = rng.uniform(0.013, 0.030) * FLA
            ss = Lt * rng.random(NPT) ** 0.8; lat = rng.normal(0, 1, NPT) * wt * (1 - ss / Lt) ** 0.7; d0 = 0.10 + ss
            TX.append(px + np.cos(tht) * d0 - np.sin(tht) * lat); TY.append(py + np.sin(tht) * d0 + np.cos(tht) * lat); TS.append(0.6 + 2.0 * Lt * (ss / Lt)); TR.append(float(E('CRAD', '0.0085')) * (0.45 + 0.55 * (1 - ss / Lt) ** 0.6) * rng.uniform(0.8, 1.2, NPT))
            # Tropfen an der Spitze: einzelne Blobs jenseits der Zunge, ungleich gross
            nd = int(rng.integers(6, 18) * max(1.0, SPRM ** 0.7)); sd = Lt * (1.05 + 0.9 * rng.random(nd)); ld = rng.normal(0, 0.012, nd)
            TX.append(px + np.cos(tht) * (0.10 + sd) - np.sin(tht) * ld); TY.append(py + np.sin(tht) * (0.10 + sd) + np.cos(tht) * ld); TS.append(0.6 + 2.0 * Lt * np.ones(nd)); TR.append(np.exp(rng.normal(np.log(0.0032), 0.45, nd)).clip(0.0016, 0.008))
        for k in range(NTH):   # feine Faeden am Klecksrand
            tht = TH0 + rng.normal(0, 0.9) + (np.pi if rng.random() < 0.15 else 0); Lt = float(np.exp(rng.normal(np.log(0.30), 0.45))); npt = 500; ss = Lt * rng.random(npt) ** 0.9; lat = rng.normal(0, 1, npt) * 0.0035 * (1 - ss / Lt)
            d0 = 0.09 + ss; hole = (np.sin(ss / Lt * rng.uniform(9, 22) + rng.uniform(0, 6.3)) > rng.uniform(-0.2, 0.6))   # unterbrochen: reisst in Stuecke
            TX.append((px + np.cos(tht) * d0 - np.sin(tht) * lat)[hole]); TY.append((py + np.sin(tht) * d0 + np.cos(tht) * lat)[hole]); TS.append((0.6 + 2.0 * Lt * (ss / Lt))[hole]); TR.append((0.0020 + 0.0016 * (1 - ss / Lt))[hole])
        TXa, TYa, TSa, TRa = [np.concatenate(v) for v in (TX, TY, TS, TR)]
        self.fx = np.concatenate([fx, TXa]); self.fy = np.concatenate([fy, TYa]); self.sx = np.concatenate([sx, px + 0.04 * rng.standard_normal(len(TXa))]); self.sy = np.concatenate([sy, py + 0.04 * rng.standard_normal(len(TXa))])
        self.crad = np.concatenate([crad, TRa]); self.tsc = np.concatenate([tsc, TSa]); self.fall0 = float(E('FALL', '0.09'))
    def state(self, f):
        hf = self.h['f']; t = (f - hf) / 24.0; A = self.A; TH0 = self.TH0; px, py = self.h['p']
        s = np.maximum(t - A['tau'], 0.0); on = (t - A['tau']) > 0
        d = self.vh * (1 - np.exp(-KDRAG * np.minimum(s, self.sl))) / KDRAG
        sf = np.minimum(s, self.sl); z = self.z0 + self.vz * sf - 0.5 * GRAV * sf ** 2; landed = s >= self.sl
        thd = A['th'] + A['curv'] * d * float(E('CURVD', '0.7')); x = self.x0 + np.cos(thd) * d; y = self.y0 + np.sin(thd) * d
        age = s; Amp = np.clip(age / float(E('TPINCH', '0.4')), 0, 1) * float(E('PINCH', '1.25')) * (A['kind'] == 0)
        nz = 0.6 * np.sin(2 * np.pi * A['idx'] / A['lam1'] + A['ph1']) + 0.8 * np.sin(2 * np.pi * A['idx'] / A['lam2'] + A['ph2'])   # unregelmaessig: zwei Wellenlaengen -> ungleiche Tropfen und Faeden
        r = A['r0'] * np.clip(1 + Amp * nz, 0.0, 1.7) / np.sqrt(1 + float(E('THIN', '0.9')) * age)
        z = np.where(landed, r * 0.55, np.maximum(z, r)); r = np.where(landed, r * float(E('SPREAD', '1.5')), r)
        ok = on & (r > 3e-4)
        gb = sstep((t - float(E('TG0', '1.4'))) / float(E('TG1', '0.8')))   # Rillen werden erst beim Einziehen frei
        gso = np.maximum(groove_soft(x, y), ((np.abs(x) > 1.0) | (np.abs(y) > 1.0)).astype(np.float32)); r = np.where(landed, r * (1 - gb * sstep(gso * 1.2) ** 1.5), r); ok &= r > 3e-4
        # Schwall/Kern: erst gestreckt schraeg einfliegend, dann Auftreffen und Zerfliessen zu Klecks mit Zungen
        impact = t >= 0; fall = np.clip(1 - (t + self.fall0) / self.fall0, 0, 1)
        dxu, dyu = np.cos(TH0), np.sin(TH0); relx, rely = self.sx - px, self.sy - py; al = relx * dxu + rely * dyu
        spr = 1 - np.exp(-3.2 * np.clip(t / (float(E('TSPL', '0.18')) * self.tsc), 0, 1))
        xs = self.sx + (-dxu * 0.5 * fall) + (al * 1.6 * fall) * dxu; ys = self.sy + (-dyu * 0.5 * fall) + (al * 1.6 * fall) * dyu
        xc = np.where(impact, self.sx + (self.fx - self.sx) * spr, xs); yc = np.where(impact, self.sy + (self.fy - self.sy) * spr, ys)
        rcd = self.crad * (1 + 0.8 * spr * impact); zc = np.where(impact, rcd * (0.75 - 0.3 * spr), 0.05 + 0.7 * fall ** 2 + self.crad)
        gsc = np.maximum(groove_soft(xc, yc), ((np.abs(xc) > 1.0) | (np.abs(yc) > 1.0)).astype(np.float32)); rcd = np.where(impact, rcd * (1 - gb * sstep(gsc * 1.2) ** 1.5), rcd)
        okc = (t > -self.fall0) & (rcd > 3e-4)
        P = np.concatenate([np.stack([x[ok], y[ok], z[ok]], 1), np.stack([xc[okc], yc[okc], zc[okc]], 1)]).astype(np.float32)
        R = np.concatenate([r[ok], rcd[okc]]).astype(np.float32)
        mL = landed & ok; mc = okc & impact
        sg = np.concatenate([np.stack([x[mL], y[mL]], 1), np.stack([xc[mc], yc[mc]], 1)]); sr = np.concatenate([r[mL] * 1.1, rcd[mc] * 1.4])
        return P, R, sg, sr, t
HITSW = [Wurf(i, HITS[i]) for i in HUSE]

# --- Zeichnen: je Schlag ein Mesh-Objekt (Punkte -> Volumen -> Mesh), eine Farbe, Material seidenmatt-feucht
def mk_obj(name, col):
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    gt = bpy.data.node_groups.new('Farbe_' + name, 'GeometryNodeTree')
    gt.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); gt.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    gi = gt.nodes.new('NodeGroupInput'); go = gt.nodes.new('NodeGroupOutput'); p2v = gt.nodes.new('GeometryNodePointsToVolume'); v2m = gt.nodes.new('GeometryNodeVolumeToMesh')
    sm = gt.nodes.new('GeometryNodeSetShadeSmooth'); bpos = gt.nodes.new('GeometryNodeInputPosition'); blr = gt.nodes.new('GeometryNodeBlurAttribute'); blr.data_type = 'FLOAT_VECTOR'; spos = gt.nodes.new('GeometryNodeSetPosition'); smat = gt.nodes.new('GeometryNodeSetMaterial'); na = gt.nodes.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'rad'
    p2v.inputs['Resolution Mode'].default_value = 'Size'; p2v.inputs['Voxel Size'].default_value = VOX; p2v.inputs['Density'].default_value = 1.0
    v2m.inputs['Resolution Mode'].default_value = 'Grid'; v2m.inputs['Threshold'].default_value = float(E('THR', '0.5')); v2m.inputs['Adaptivity'].default_value = 0.0
    gt.links.new(gi.outputs[0], p2v.inputs['Points']); gt.links.new(na.outputs['Attribute'], p2v.inputs['Radius']); gt.links.new(p2v.outputs[0], v2m.inputs['Volume']); blr.inputs['Iterations'].default_value = int(E('SMOOTH', '6')); gt.links.new(bpos.outputs[0], blr.inputs['Value']); gt.links.new(v2m.outputs[0], spos.inputs['Geometry']); gt.links.new(blr.outputs[0], spos.inputs['Position']); gt.links.new(spos.outputs[0], sm.inputs['Mesh']); gt.links.new(sm.outputs[0], smat.inputs['Geometry']); gt.links.new(smat.outputs[0], go.inputs[0])
    ob.modifiers.new('farbe', 'NODES').node_group = gt
    m = bpy.data.materials.new('F_' + name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = tuple(col) + (1,)
    b.inputs['Roughness'].default_value = float(E('ROUGH', '0.5')); 
    try: b.inputs['Specular IOR Level'].default_value = float(E('SPEC', '0.35'))
    except Exception: pass
    smat.inputs['Material'].default_value = m; return me, ob, b
BODZ = [0.0035, 0.0042]
def mk_boden(name, col, zb=0.0035):
    img = bpy.data.images.new('boden_' + name, NBD, NBD, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; img.alpha_mode = 'STRAIGHT'
    bpy.ops.mesh.primitive_plane_add(size=2 * GE, location=(0, 0, zb)); ob = bpy.context.active_object; ob.name = 'Boden_' + name
    m = bpy.data.materials.new('B_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img; ti.extension = 'CLIP'; nt.links.new(ti.outputs['Color'], b.inputs['Base Color']); nt.links.new(ti.outputs['Alpha'], b.inputs['Alpha']); b.inputs['Roughness'].default_value = 1.0
    try: b.inputs['Specular IOR Level'].default_value = 0.0
    except Exception: pass
    ob.data.materials.append(m); ob.visible_shadow = False; return img
OBJS = []
for W_ in HITSW:
    me, ob, bsdf = mk_obj('Schlag%d' % W_.hi, W_.h['col']); img = mk_boden('S%d' % W_.hi, W_.h['col'], BODZ[W_.hi % 2] if E('BODZ', '1') == '1' else 0.0035); OBJS.append((W_, me, ob, bsdf, img))
def update(f):
    for W_, me, ob, bsdf, img in OBJS:
        P, R, sg, sr, t = W_.state(f)
        me.clear_geometry(); n = len(P)
        if n:
            me.vertices.add(n); me.vertices.foreach_set('co', P.ravel()); a = me.attributes.new('rad', 'FLOAT', 'POINT'); a.data.foreach_set('value', R); me.update()
        soak = sstep((t - TSOAK0) / TSOAK1); ob.scale = (1, 1, 1 - 0.995 * soak); ob.hide_render = bool(soak > 0.97)   # am Ende bleibt nur die Faerbung (kein Z-Fight)
        dry = sstep((t - TDRY0) / TDRY1)
        bsdf.inputs['Roughness'].default_value = float(E('ROUGH', '0.5')) * (1 - dry) + 0.95 * dry
        try: bsdf.inputs['Specular IOR Level'].default_value = float(E('SPEC', '0.35')) * (1 - dry)
        except Exception: pass
        # Boden-Auftrag: Flaechen der gelandeten Spuren, sofort in Farbe der Masse
        Wt = np.zeros(NBD * NBD)
        if len(sg):
            ix = np.clip(((sg[:, 0] + GE) / (2 * GE) * NBD).astype(np.int32), 0, NBD - 1); iy = np.clip(((sg[:, 1] + GE) / (2 * GE) * NBD).astype(np.int32), 0, NBD - 1)
            Wt = np.bincount(iy * NBD + ix, weights=(sr ** 2 * 1e5), minlength=NBD * NBD)
        Wt = Wt.reshape(NBD, NBD).astype(np.float32); Wb = 0.6 * gblur(Wt, float(E('BS1', '1.6'))) + 0.4 * gblur(Wt, float(E('BS2', '5.0')))
        dryx = sstep((t - 0.6) / 1.2); gbl = sstep((t - float(E('TG0', '1.4'))) / float(E('TG1', '0.8'))); BMt = 1 - gbl * (1 - BMASK) * 1.0; BMt = np.where(np.abs(GXg) < 1.0, BMt, 0) * (np.abs(GYg) < 1.0)
        a_ = np.clip(1 + float(E('LASUR', '0.12')) * dryx * LFN, 0.55, 1.15) * float(E('BAM', '0.95')) * (1 - np.exp(-float(E('BK', '2.2')) * Wb * np.clip(1 + float(E('FRAY', '0.55')) * FRN, 0.35, 1.8))) * BMt
        col = np.array(W_.h['col'], np.float32); thin = float(E('BTHIN', '0.30')) * (1 - a_ / float(E('BAM', '0.95')))
        cols = [np.clip(col[c] * (1 - thin) + 0.93 * thin, 0, 1) for c in range(3)]
        if dry > 0:
            rim = np.clip((a_ - gblur(a_, 7.0)) * 5.0, 0, 1); gr = 1 + float(E('GRAN', '0.05')) * dry * PGR
            cols = [np.clip(cc * gr * (1 - float(E('RIMD', '0.10')) * dry * rim), 0, 1) for cc in cols]
        a_ = np.clip(a_, 0.0, 1.0); arr = np.stack(cols + [a_], -1).astype(np.float32); img.pixels.foreach_set(arr.ravel()); img.update()
        if E('DBG'): print('GROUND', W_.hi, f, 't', round(t, 2), 'Wt sum', float(Wt.sum()), 'n ground pts', len(sg), 'a max', float(a_.max()), 'a>0.5', float((a_ > 0.5).mean()), 'a<0', float((a_ < 0).mean()), 'dry', round(float(dry), 2), flush=True)
t0 = time.time()
FL = [int(v) for v in E('FRAMES').split(',') if v.strip()] if E('FRAMES') else list(range(1, TF + 1))
HDS = [int(v) for v in E('HDFRAME', '0').split(',') if v.strip() and v.strip() != '0']
os.makedirs(os.path.join(OUT, 'f'), exist_ok=True)
for f in sorted(set(FL) | set(HDS)):
    t1 = time.time(); sc.frame_set(f); update(f)
    if f in FL:
        sc.render.filepath = os.path.join(OUT, 'f', 'f_%04d.png' % f); bpy.ops.render.render(write_still=True); print('BILD', f, round(time.time() - t1, 1), 's', flush=True)
    if f in HDS:
        sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.cycles.samples = int(E('HDSPP', '64')); sc.render.filepath = os.path.join(OUT, 'hd_%04d.png' % f); bpy.ops.render.render(write_still=True); print('HD', f, round(time.time() - t1, 1), 's', flush=True)
        sc.render.resolution_x, sc.render.resolution_y = RX, RY; sc.cycles.samples = int(E('SPP', '16'))
json.dump({'einschlag_bilder': [h['f'] for h in HITS], 'fps': 24, 'film_offset': OFF}, open(os.path.join(OUT, 'timing.json'), 'w'))
print('GESAMT_SEKUNDEN', round(time.time() - t0, 1), flush=True)
