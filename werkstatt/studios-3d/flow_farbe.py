# Leotio Studios Flow-Farbe v0.2 · 30.11.2026: v0.2: Material per Set-Material-Knoten (v0.1 war weiss), unregelmaessiger Klecks, gebogene gerichtete Faecher, weniger Perlen; v0.1: geschleuderte feuchte Farbe: Straenge (Ligamente) aus Blobs, die per Points-to-Volume/Volume-to-Mesh zu zusammenhaengenden Faeden und Tropfen verschmelzen; Klecks mit Kranz, Satellitentropfen; Boden-Faerbung aus den gelandeten Spuren derselben Farbe, kein Materialwechsel. Aufruf: blender -b --python flow_farbe.py -- AUSGABEORDNER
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
BMASK = np.clip(1.0 - gblur(_grd.astype(np.float32), 1.0), 0, 1) * ((np.abs(GXg) < 1.0) & (np.abs(GYg) < 1.0))
def in_groove(x, y):   # Rillenmaske fuer Punkte (Logo-Einheiten)
    u, v = (x + 1.0) / 0.01, (1.0 - y) / 0.01
    return (u < _W + 0.5) | (u > 200 - _W - 0.5) | (v < _W + 0.5) | (v > 200 - _W - 0.5) | ((u > 54.638 - 0.5) & (u < 62.519 + 0.5) & (v < 145.362 + 0.5)) | ((v > 137.481 - 0.5) & (v < 145.362 + 0.5) & (u > 54.638 - 0.5))
PGR = gblur(np.random.default_rng(5).standard_normal((NBD, NBD)).astype(np.float32), 0.8); PGR = PGR / max(float(PGR.std()), 1e-6)

class Wurf:
    """Alle Spuren eines Schlags (Kern, Kranzstraenge, Zungen, Satelliten). pos(t) analytisch, Landung friert die Position ein."""
    def __init__(self, hi, h):
        rng = np.random.default_rng(300 + hi); self.h = h; self.hi = hi; px, py = h['p']
        PL = []   # Listen: (x0,y0,z0, vx,vy,vz, tau, r0, kind, groupid, idx, lam, phi, vspread)
        def add_strand(th, el, v, r0, dtau, group, lam, phi):
            sp = float(E('SPC', '0.5')) * r0; npnt = int(np.clip(v * np.cos(el) * dtau / sp, 12, 420)); u = np.sort(rng.random(npnt)) if False else np.linspace(0, 1, npnt)
            vi = v * (1 + float(E('VSPR', '0.22')) * (u - 0.5)); idx = np.arange(npnt)
            return dict(curv=np.full(npnt, rng.normal(0, float(E('CURVF', '0.9')))), th=np.full(npnt, th), el=np.full(npnt, el), v=vi, r0=np.full(npnt, r0), tau=dtau * u, grp=np.full(npnt, group), idx=idx, lam=np.full(npnt, lam), phi=np.full(npnt, phi), kind=np.zeros(npnt, np.int8))
        TH0 = rng.uniform(0, 2 * np.pi); FANW = float(E('FAN', '0.75')); FANP = float(E('FANP', '0.7'))
        def pick_th(): return TH0 + rng.normal(0, FANW) if rng.random() < FANP else rng.uniform(0, 2 * np.pi)
        S = []; g = 0; NG = int(E('NGRP', '16')); NS = int(E('NSNG', '44'))
        for gi in range(NG):   # Zungen/Lappen: 2-4 benachbarte dicke Straenge
            th0 = pick_th(); nn = rng.integers(2, 5); el0 = np.radians(rng.uniform(8, 40)); v0 = float(np.exp(rng.normal(np.log(float(E('VTON', '3.8'))), 0.35)))
            for k in range(nn):
                S.append(add_strand(th0 + np.radians(rng.normal(0, 2.2)) * (k + 1) * 0.6, el0 + np.radians(rng.normal(0, 3)), v0 * rng.uniform(0.92, 1.08), rng.uniform(0.0050, 0.0095) * float(E('TH', '1.0')), rng.uniform(0.07, 0.15), g, rng.uniform(3, 11), rng.uniform(0, 6.3))); g += 1
        for si in range(NS):   # einzelne duenne Faeden
            S.append(add_strand(pick_th(), np.radians(rng.uniform(6, 50)), float(np.exp(rng.normal(np.log(float(E('VSTR', '4.4'))), 0.4))), rng.uniform(0.0016, 0.0032) * float(E('TH', '1.0')), rng.uniform(0.05, 0.12), g, rng.uniform(3, 11), rng.uniform(0, 6.3))); g += 1
        # Satellitentropfen
        ND = int(E('NDRP', '900')); lr = np.exp(rng.normal(np.log(0.0028), 0.45, ND)).clip(0.0012, 0.012)
        S.append(dict(curv=rng.normal(0, 0.6, ND), th=rng.uniform(0, 2 * np.pi, ND), el=np.radians(rng.uniform(5, 70, ND)), v=np.exp(rng.normal(np.log(4.0), 0.5, ND)), r0=lr, tau=rng.uniform(0, 0.12, ND), grp=np.full(ND, g), idx=np.zeros(ND, int), lam=np.full(ND, 5.0), phi=np.zeros(ND), kind=np.ones(ND, np.int8)))
        self.A = {k: np.concatenate([s[k] for s in S]) for k in S[0]}; A = self.A; n = len(A['th'])
        r_launch = 0.10 + 0.04 * rng.random(n); self.x0 = px + np.cos(A['th']) * r_launch; self.y0 = py + np.sin(A['th']) * r_launch; self.z0 = 0.03 + 0.03 * rng.random(n)
        self.vh = A['v'] * np.cos(A['el']); self.vz = A['v'] * np.sin(A['el'])
        self.sl = (self.vz + np.sqrt(self.vz ** 2 + 2 * GRAV * (self.z0 - 0.003))) / GRAV   # Flugzeit bis zur Landung (ohne Luftwiderstand in z)
        # Kern: Schwall faellt von oben und zerfliesst zu einem Klecks mit Zacken
        NC = int(E('NCORE', '3200')); rr = 0.085 * np.sqrt(rng.random(NC)); ph = rng.uniform(0, 2 * np.pi, NC)
        self.cx = px + rr * np.cos(ph); self.cy = py + rr * np.sin(ph); self.cph = ph; self.cr0 = rr; self.cz = rng.uniform(0, 0.10, NC)
        lobes = 6 + rng.integers(0, 3); self.lobeph = rng.uniform(0, 6.3); self.lobes = lobes
        hk = rng.integers(2, 11, 6); ha = rng.uniform(0.04, 0.16, 6) * float(E('RIRR', '1.0')); hp = rng.uniform(0, 6.3, 6)
        env = 1 + sum(ha[i] * np.sin(hk[i] * ph + hp[i]) for i in range(6))
        self.Rf = float(E('RFIN', '0.30')) * env * (0.45 + 0.55 * np.sqrt(rng.random(NC))) * (1 + 0.25 * np.clip(np.cos(ph - TH0), 0, 1))   # Klecks in Wurfrichtung gestreckt
        self.crad = np.full(NC, float(E('CRAD', '0.016'))) * rng.uniform(0.8, 1.25, NC)
        self.fall0 = float(E('FALL', '0.16'))   # Fallzeit des Schwalls bis zum Auftreffen
    def state(self, f):
        """Punktzustand zum Bild f: Positionen, Radien, Landezeit (absolut, -1 = noch nicht), Gruppe/Art, Boden-Auftragsflaeche."""
        hf = self.h['f']; t = (f - hf) / 24.0; A = self.A
        s = np.maximum(t - A['tau'], 0.0); on = (t - A['tau']) > 0
        d = self.vh * (1 - np.exp(-KDRAG * np.minimum(s, self.sl))) / KDRAG
        sf = np.minimum(s, self.sl); z = self.z0 + self.vz * sf - 0.5 * GRAV * sf ** 2; landed = s >= self.sl
        thd = A['th'] + A['curv'] * d * float(E('CURVD', '0.5')); x = self.x0 + np.cos(thd) * d; y = self.y0 + np.sin(thd) * d   # leicht gebogene Bahn
        age = s; Amp = np.clip(age / float(E('TPINCH', '0.45')), 0, 1) * float(E('PINCH', '0.62')) * (A['kind'] == 0)
        r = A['r0'] * np.clip(1 + Amp * np.sin(2 * np.pi * A['idx'] / A['lam'] + A['phi']), 0.12, 1.5) / np.sqrt(1 + float(E('THIN', '0.9')) * age)
        z = np.where(landed, r * 0.55, np.maximum(z, r))
        r = np.where(landed, r * float(E('SPREAD', '1.5')), r); tl = np.where(landed, self.sl + A['tau'], -1.0)   # absolute Landezeit (relativ zum Schlag)
        ok = on & (r > 3e-4)
        gr = in_groove(x, y) | (np.abs(x) > 1.0) | (np.abs(y) > 1.0); ok &= ~(landed & gr)   # liegende Farbe nicht auf den Rillen / ausserhalb des Quadrats
        # Kern
        tc = t - (-self.fall0); sc_ = np.clip(tc, 0, None)
        impact = t >= 0
        fall = np.clip(1 - (t + self.fall0) / self.fall0, 0, 1)   # 1 oben ... 0 am Boden
        zc = np.where(impact, 0.0, 0.75 * fall ** 2) + self.crad * 0.6
        sp = np.clip(t / float(E('TSPL', '0.18')), 0, 1); spread = 1 - np.exp(-3.2 * sp); rc = self.cr0 + (self.Rf - self.cr0) * spread
        xc = self.cx + (rc - self.cr0) * np.cos(self.cph); yc = self.cy + (rc - self.cr0) * np.sin(self.cph)
        rcd = self.crad * (1 + 0.9 * spread); zc = np.where(impact, rcd * (0.7 - 0.25 * spread), zc)
        okc = (t > -self.fall0) & ~(impact & (in_groove(xc, yc) | (np.abs(xc) > 1.0) | (np.abs(yc) > 1.0)))
        P = np.concatenate([np.stack([x[ok], y[ok], z[ok]], 1), np.stack([xc[okc], yc[okc], zc[okc]], 1)]).astype(np.float32)
        R = np.concatenate([r[ok], rcd[okc]]).astype(np.float32)
        # Boden-Spuren (Auftrag): gelandete Spuren und Kern nach dem Auftreffen
        mL = landed & ok; sg = np.concatenate([np.stack([x[mL], y[mL]], 1), np.stack([xc[okc & impact], yc[okc & impact]], 1)]); sr = np.concatenate([r[mL] * 1.1, rcd[okc & impact] * 1.4])
        return P, R, sg, sr, t
HITSW = [Wurf(i, HITS[i]) for i in HUSE]

# --- Zeichnen: je Schlag ein Mesh-Objekt (Punkte -> Volumen -> Mesh), eine Farbe, Material seidenmatt-feucht
def mk_obj(name, col):
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    gt = bpy.data.node_groups.new('Farbe_' + name, 'GeometryNodeTree')
    gt.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); gt.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    gi = gt.nodes.new('NodeGroupInput'); go = gt.nodes.new('NodeGroupOutput'); p2v = gt.nodes.new('GeometryNodePointsToVolume'); v2m = gt.nodes.new('GeometryNodeVolumeToMesh')
    sm = gt.nodes.new('GeometryNodeSetShadeSmooth'); smat = gt.nodes.new('GeometryNodeSetMaterial'); na = gt.nodes.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'rad'
    p2v.inputs['Resolution Mode'].default_value = 'Size'; p2v.inputs['Voxel Size'].default_value = VOX; p2v.inputs['Density'].default_value = 1.0
    v2m.inputs['Resolution Mode'].default_value = 'Grid'; v2m.inputs['Threshold'].default_value = float(E('THR', '0.5')); v2m.inputs['Adaptivity'].default_value = 0.0
    gt.links.new(gi.outputs[0], p2v.inputs['Points']); gt.links.new(na.outputs['Attribute'], p2v.inputs['Radius']); gt.links.new(p2v.outputs[0], v2m.inputs['Volume']); gt.links.new(v2m.outputs[0], sm.inputs['Mesh']); gt.links.new(sm.outputs[0], smat.inputs['Geometry']); gt.links.new(smat.outputs[0], go.inputs[0])
    ob.modifiers.new('farbe', 'NODES').node_group = gt
    m = bpy.data.materials.new('F_' + name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = tuple(col) + (1,)
    b.inputs['Roughness'].default_value = float(E('ROUGH', '0.5')); 
    try: b.inputs['Specular IOR Level'].default_value = float(E('SPEC', '0.35'))
    except Exception: pass
    smat.inputs['Material'].default_value = m; return me, ob, b
def mk_boden(name, col):
    img = bpy.data.images.new('boden_' + name, NBD, NBD, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; img.alpha_mode = 'STRAIGHT'
    bpy.ops.mesh.primitive_plane_add(size=2 * GE, location=(0, 0, 0.0035)); ob = bpy.context.active_object; ob.name = 'Boden_' + name
    m = bpy.data.materials.new('B_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img; ti.extension = 'CLIP'; nt.links.new(ti.outputs['Color'], b.inputs['Base Color']); nt.links.new(ti.outputs['Alpha'], b.inputs['Alpha']); b.inputs['Roughness'].default_value = 1.0
    try: b.inputs['Specular IOR Level'].default_value = 0.0
    except Exception: pass
    ob.data.materials.append(m); ob.visible_shadow = False; return img
OBJS = []
for W_ in HITSW:
    me, ob, bsdf = mk_obj('Schlag%d' % W_.hi, W_.h['col']); img = mk_boden('S%d' % W_.hi, W_.h['col']); OBJS.append((W_, me, ob, bsdf, img))
def update(f):
    for W_, me, ob, bsdf, img in OBJS:
        P, R, sg, sr, t = W_.state(f)
        me.clear_geometry(); n = len(P)
        if n:
            me.vertices.add(n); me.vertices.foreach_set('co', P.ravel()); a = me.attributes.new('rad', 'FLOAT', 'POINT'); a.data.foreach_set('value', R); me.update()
        soak = sstep((t - TSOAK0) / TSOAK1); ob.scale = (1, 1, 1 - 0.97 * soak); dry = sstep((t - TDRY0) / TDRY1)
        bsdf.inputs['Roughness'].default_value = float(E('ROUGH', '0.5')) * (1 - dry) + 0.95 * dry
        try: bsdf.inputs['Specular IOR Level'].default_value = float(E('SPEC', '0.35')) * (1 - dry)
        except Exception: pass
        # Boden-Auftrag: Flaechen der gelandeten Spuren, sofort in Farbe der Masse
        Wt = np.zeros(NBD * NBD)
        if len(sg):
            ix = np.clip(((sg[:, 0] + GE) / (2 * GE) * NBD).astype(np.int32), 0, NBD - 1); iy = np.clip(((sg[:, 1] + GE) / (2 * GE) * NBD).astype(np.int32), 0, NBD - 1)
            Wt = np.bincount(iy * NBD + ix, weights=(sr ** 2 * 1e5), minlength=NBD * NBD)
        Wt = Wt.reshape(NBD, NBD).astype(np.float32); Wb = 0.6 * gblur(Wt, float(E('BS1', '1.6'))) + 0.4 * gblur(Wt, float(E('BS2', '5.0')))
        a_ = float(E('BAM', '0.95')) * (1 - np.exp(-float(E('BK', '2.2')) * Wb)) * BMASK
        col = np.array(W_.h['col'], np.float32); thin = float(E('BTHIN', '0.30')) * (1 - a_ / float(E('BAM', '0.95')))
        cols = [np.clip(col[c] * (1 - thin) + 0.93 * thin, 0, 1) for c in range(3)]
        if dry > 0:
            rim = np.clip((a_ - gblur(a_, 7.0)) * 5.0, 0, 1); gr = 1 + float(E('GRAN', '0.05')) * dry * PGR
            cols = [np.clip(cc * gr * (1 - float(E('RIMD', '0.12')) * dry * rim), 0, 1) for cc in cols]
        arr = np.stack(cols + [a_], -1).astype(np.float32); img.pixels.foreach_set(arr.ravel()); img.update()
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
