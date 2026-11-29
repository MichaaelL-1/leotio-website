# Leotio Studios Flow-Epic v0.12 · 28.11.2026: Koerner-Fahnen: Fahnen aus Koernern als Streifen-Instanzen (Fasern, eingebaute Bewegungsunschaerfe) mit Luftwiderstand, Rauch nur als weicher prozeduraler Kern, feste Farbe je Schlag (Palette), Aufraeumen (aufraeumen.py). Kein Mantaflow, kein Cache. Vorgaenger: flow_epic_rauch.py (v0.8).
# Aufruf: blender -b --python flow_epic.py -- AUSGABEORDNER
# Umgebung: TF=100 Bilder  RES=256 DW=2.4 DH=0.9  FA=4 (Einschlagbild Schlag 1)  GAP=26 (Abstand Schlag 2 in Bildern, Takt 1,08 s)  HDFRAME=40 (ein HD-Standbild)  FRAMES=Liste  SIM=<simT_a8e>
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
sc.cycles.volume_bounces = 8; sc.cycles.max_bounces = max(sc.cycles.max_bounces, 8)

# --- Papier: Deposit aus der Simulation (nur Schlag 1 und 2), Belag waechst erst beim Absinken
pap = bpy.data.materials['Papier']; pn = pap.node_tree; pb = pn.nodes['Principled BSDF']
for n_ in pn.nodes:
    if n_.type == 'TEX_NOISE' and n_.inputs['Scale'].default_value > 500: n_.inputs['Scale'].default_value = float(E('PGRAIN', '350'))
imgD = None
if SIM:
    gg = pn.nodes.new('ShaderNodeNewGeometry'); sp = pn.nodes.new('ShaderNodeSeparateXYZ'); pn.links.new(gg.outputs['Position'], sp.inputs[0])
    def lm(inp, mul, add):
        mm = pn.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY_ADD'; mm.inputs[1].default_value = mul; mm.inputs[2].default_value = add; pn.links.new(inp, mm.inputs[0]); return mm
    ux, uy = lm(sp.outputs['X'], 0.5, 0.5), lm(sp.outputs['Y'], 0.5, 0.5)
    cb = pn.nodes.new('ShaderNodeCombineXYZ'); pn.links.new(ux.outputs[0], cb.inputs['X']); pn.links.new(uy.outputs[0], cb.inputs['Y'])
    imgD = pn.nodes.new('ShaderNodeTexImage'); imgD.extension = 'CLIP'; pn.links.new(cb.outputs[0], imgD.inputs['Vector'])
    gn_ = pn.nodes.new('ShaderNodeMix'); gn_.data_type = 'RGBA'; gn_.blend_type = 'MULTIPLY'; gn_.inputs['Factor'].default_value = 1.0
    gn_.inputs['B'].default_value = (1.2, 1.2, 1.2, 1); pn.links.new(imgD.outputs['Color'], gn_.inputs['A'])
    mx = pn.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (0.90, 0.905, 0.905, 1)
    dram = pn.nodes.new('ShaderNodeValue'); dram.outputs[0].default_value = 0.0
    dam = pn.nodes.new('ShaderNodeMath'); dam.operation = 'MULTIPLY'; pn.links.new(imgD.outputs['Alpha'], dam.inputs[0]); pn.links.new(dram.outputs[0], dam.inputs[1])
    pn.links.new(dam.outputs[0], mx.inputs['Factor']); pn.links.new(gn_.outputs['Result'], mx.inputs['B']); pn.links.new(mx.outputs['Result'], pb.inputs['Base Color'])
SIMCAP = 186   # Sim-Bild, ab dem Schlag 3 (Rot) liegt
def simk(f): return min(2 * (f + OFF), SIMCAP)
def set_deposit(f):
    if imgD is None: return
    x = (f - FA - float(E('DDELAY', '8'))) / float(E('DRAMP', '40')); dram.outputs[0].default_value = max(0.0, min(1.0, x)) ** 1.5
    pth = os.path.join(SIM, 'dep_%04d.png' % simk(f))
    if os.path.exists(pth):
        if imgD.image: bpy.data.images.remove(imgD.image)
        imgD.image = bpy.data.images.load(pth); imgD.image.colorspace_settings.name = 'sRGB'

try:   # alte Caches frueherer Laeufe aufraeumen (aufraeumen.py)
    import aufraeumen; aufraeumen.alt(OUT)
except Exception as e: print('AUFR_FEHLER', e, flush=True)

# --- Weicher Kern: prozedurales Volumen (Kugel mit Rauschen), waechst schnell und blendet langsam aus; feste Farbe je Schlag
def kern(hi, h):
    px, py = h['p']; fi = h['f']; col = h['col']; mx_ = max(col); n = [c / mx_ for c in col]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(px, py, 0.11), segments=24, ring_count=12); o = bpy.context.active_object; o.name = 'Kern%d' % hi
    m = bpy.data.materials.new('Kern%d' % hi); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); pv = nt.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Anisotropy'].default_value = 0.3
    pv.inputs['Color'].default_value = (*n, 1); pv.inputs['Absorption Color'].default_value = (*[0.45 + 0.55 * c for c in n], 1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
    nt.links.new(tc.outputs['Object'], ln.inputs[0])
    fo = nt.nodes.new('ShaderNodeMath'); fo.operation = 'SUBTRACT'; fo.inputs[0].default_value = 1.0; fo.use_clamp = True; nt.links.new(ln.outputs['Value'], fo.inputs[1])
    fp = nt.nodes.new('ShaderNodeMath'); fp.operation = 'POWER'; fp.inputs[1].default_value = 1.4; nt.links.new(fo.outputs[0], fp.inputs[0])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = float(E('KS', '3.2')); nz.inputs['Detail'].default_value = 8; nz.inputs['Distortion'].default_value = 0.9
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nm = nt.nodes.new('ShaderNodeMath'); nm.operation = 'MULTIPLY_ADD'; nm.use_clamp = True; nm.inputs[1].default_value = 1.8; nm.inputs[2].default_value = -0.3; nt.links.new(nz.outputs['Fac'], nm.inputs[0])
    d1 = nt.nodes.new('ShaderNodeMath'); d1.operation = 'MULTIPLY'; nt.links.new(fp.outputs[0], d1.inputs[0]); nt.links.new(nm.outputs[0], d1.inputs[1])
    fade = nt.nodes.new('ShaderNodeValue'); fade.name = 'fade'
    d2 = nt.nodes.new('ShaderNodeMath'); d2.operation = 'MULTIPLY'; nt.links.new(d1.outputs[0], d2.inputs[0]); nt.links.new(fade.outputs[0], d2.inputs[1])
    nt.links.new(d2.outputs[0], pv.inputs['Density']); nt.links.new(pv.outputs['Volume'], out.inputs['Volume'])
    o.data.materials.append(m); o.hide_select = True
    R0 = float(E('KR', '0.50')) * h['sz']; DK = float(E('KD', '0')); TAUK = 0.30
    for f in range(max(1, fi - 1), TF + 1, 2):
        t = max(0.0, (f - fi) / 24.0)
        r = R0 * (1 - math.exp(-t / TAUK)) + 0.001
        o.scale = (r, r, r * 0.55); o.keyframe_insert('scale', frame=f)
        dv = DK * (1.0 if t < float(E('KHOLD', '0.9')) else max(0.0, 1.0 - (t - float(E('KHOLD', '0.9'))) / float(E('KFADE', '1.3')))) if f >= fi else 0.0
        fade.outputs[0].default_value = dv; fade.outputs[0].keyframe_insert('default_value', frame=f)
if float(E('KD', '0')) > 0:
    for hi, h in enumerate(HITS): kern(hi, h)

# --- Koerner-Fahnen: radial geschleuderte Koerner, ungleich lange gefiederte Fahnen, Luftwiderstand (schnell raus, dann haengend und sinkend)
NP = int(E('NP', '1500000')); TSP = float(E('TSP', '0.42')); SHUT = float(E('SHUT', '0.45')); T1, T2 = float(E('T1', '2.3')), float(E('T2', '3.1'))
def make_hit(hi, h):
    rng = np.random.default_rng(100 + hi); sz = h['sz']
    NLp, NSp = int(E('NLP', '13')), int(E('NSP', '70'))
    gaps = rng.gamma(float(E('GAPK', '0.7')), 1.0, NLp); thL = 2 * np.pi * np.cumsum(gaps) / gaps.sum() + rng.uniform(0, 6.3)   # ungleiche Winkelabstaende
    RL = np.exp(rng.normal(np.log(float(E('RLM', '2.4'))), float(E('RLSIG', '0.4')), NLp)).clip(1.2, 5.5) * float(E('RLF', '1.3'))
    thS = rng.uniform(0, 2 * np.pi, NSp); RS = rng.uniform(0.6, 1.6, NSp) * sz
    th = np.concatenate([thL, thS]); R = np.concatenate([RL, RS]); pwid = rng.uniform(float(E('WMIN', '0.35')), float(E('WMAXF', '2.2')), len(th) + 1); fib = rng.normal(0, np.radians(float(E('FIBS', '5'))), (len(th), 6)) * pwid[:len(th), None]; pw = rng.uniform(float(E('PWMIN', '0.01')), 1.0, len(th))
    isL = rng.random(NP) < float(E('FL', '0.8'))
    pL = pw[:NLp] / pw[:NLp].sum(); pS = pw[NLp:] / pw[NLp:].sum()   # ungleich dichte Fahnen
    pid = np.where(isL, rng.choice(NLp, NP, p=pL), NLp + rng.choice(NSp, NP, p=pS))
    coarse = rng.random(NP) < float(E('CF', '0.06'))   # zwei Korngroessen: wenige grobe, dunklere, deckende Koernchen zeichnen die Straenge; viele feine, blasse bilden den Schleier
    fidx = rng.integers(0, 6, NP); fcv = rng.normal(0, float(E('FCURV', '0.12')), (len(th) + 1, 6))
    ang = th[pid] + fib[pid, fidx] + rng.normal(0, np.radians(float(E('JIT', '0.6'))), NP) * pwid[pid] * np.where(coarse, float(E('CJ', '0.3')), float(E('FJ', '1.6')))
    u = 0.12 + 0.88 * rng.random(NP) ** 1.5
    halo = rng.random(NP) < float(E('HALO', '0.05'))   # diffuser Staubhof: ungerichtet, kurz
    ang = np.where(halo, rng.uniform(0, 2 * np.pi, NP), ang); R = np.append(R, 1.2 * sz); pid = np.where(halo, len(th), pid); u = np.where(halo, 0.25 + 0.75 * rng.random(NP) ** 1.2, u)
    core = rng.random(NP) < float(E('CORE', '0.25'))   # dichter Kern aus langsamen Koernern um den Schlagpunkt (fuellt das Loch in der Mitte)
    ang = np.where(core, rng.uniform(0, 2 * np.pi, NP), ang); pid = np.where(core, len(th), pid); u = np.where(core, 0.03 + 0.4 * rng.random(NP) ** 1.3, u)
    d = dict(dx=np.cos(ang), dy=np.sin(ang), rp=R[pid] * u, tau=rng.uniform(0.28, 0.50, NP), curv=rng.normal(0, float(E('CURV', '0.10')), NP) + np.append(rng.normal(0, float(E('CURVP', '0.3')), len(th)), 0.0)[pid] + fcv[pid, fidx], eps=rng.normal(0, 0.012, NP), ph=rng.uniform(0, 6.3, NP), kw=rng.uniform(1.5, 4.0, NP),
             z0=0.08 + 0.12 * rng.random(NP), vz=rng.uniform(0, 0.9, NP), dl=rng.uniform(0, 2.0, NP) / 24.0)
    col = np.array(h['col'], np.float32); pa = float(E('PASTELP', '0.30' if hi == 0 else '0.40'))
    w = (rng.random(NP) ** 1.5 * pa).astype(np.float32); br = (0.9 + 0.2 * rng.random(NP)).astype(np.float32)
    rgb = (col[None, :] * br[:, None]) * (1 - w[:, None]) + 0.9 * w[:, None]
    rgb = np.where(coarse[:, None], rgb * float(E('CDK', '0.85')), rgb)
    al = np.where(coarse, float(E('CAL', '3.0')), float(E('FAL', '1.0'))).astype(np.float32)
    d['col'] = np.concatenate([np.clip(rgb, 0, 1), al[:, None]], 1).astype(np.float32)
    rm = np.where(coarse, float(E('CRM', '2.4')), float(E('FRM', '1.0')))
    d['rad0'] = (float(E('RP', '0.0017')) * sz * (0.7 + 0.6 * rng.random(NP)) * rm).astype(np.float32); d['h'] = h
    return d
PD = [make_hit(i, h) for i, h in enumerate(HITS)]
GRAV = float(E('GRAV', '1.0'))
def frame_particles(f):
    P_, A_, L_, R_, C_ = [], [], [], [], []
    for d in PD:
        h = d['h']; t = (f - h['f']) / 24.0
        if t < 0: continue
        ts = np.maximum(t - d['dl'], 0.0) * TSP; on = (t - d['dl']) > 0
        ex = np.exp(-ts / d['tau']); s = d['rp'] * (1 - ex); v = d['rp'] / d['tau'] * ex * TSP        # Weg und Geschwindigkeit mit Luftwiderstand
        wob = float(E('WOB', '0.18')) * s * np.sin(d['kw'] * s + d['ph'] + 3.0 * ts)                                    # leichte Verwirbelung
        pr = d['eps'] * s + wob + d['curv'] * s * s
        x = h['p'][0] + d['dx'] * s - d['dy'] * pr; y = h['p'][1] + d['dy'] * s + d['dx'] * pr
        z = d['z0'] + d['vz'] * ts - 0.5 * GRAV * ts * ts; landed = z <= 0.004; z = np.maximum(z, 0.004)
        tl = (d['vz'] + np.sqrt(d['vz'] ** 2 + 2 * GRAV * d['z0'])) / GRAV; outside = (np.abs(x) > 1.0) | (np.abs(y) > 1.0)
        fadeT = np.clip((T2 - t) / (T2 - T1), 0, 1); fadeL = np.where(landed & outside, np.clip(1 - (ts - tl) / 0.5, 0, 1), 1.0)
        rad = d['rad0'] * fadeT * fadeL * on * np.clip(s / float(E('CFADE', '0')), 0, 1)   # Koerner direkt am Schlagpunkt ausblenden (Artefakt)
        ln = np.clip(v * SHUT / 24.0, 2.0 * d['rad0'], float(E('WMAX', '3')) * 2.0 * d['rad0'])   # Wischer hoechstens WMAX x Korndurchmesser
        xc = x - 0.5 * ln * d['dx']; yc = y - 0.5 * ln * d['dy']
        k = rad > 1e-5
        P_.append(np.stack([xc, yc, z], 1)[k]); A_.append(np.arctan2(d['dy'], d['dx'])[k]); L_.append(0.5 * ln[k]); R_.append(rad[k]); C_.append(d['col'][k])
    if not P_: return None
    return np.concatenate(P_).astype(np.float32), np.concatenate(A_).astype(np.float32), np.concatenate(L_).astype(np.float32), np.concatenate(R_).astype(np.float32), np.concatenate(C_)

me_p = bpy.data.meshes.new('Fahnen'); ob_p = bpy.data.objects.new('Fahnen', me_p); bpy.context.collection.objects.link(ob_p)
gt = bpy.data.node_groups.new('FahnenInstanzen', 'GeometryNodeTree')
gt.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); gt.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
gin = gt.nodes.new('NodeGroupInput'); gout = gt.nodes.new('NodeGroupOutput'); iop = gt.nodes.new('GeometryNodeInstanceOnPoints')
cyl = gt.nodes.new('GeometryNodeMeshUVSphere'); cyl.inputs['Segments'].default_value = 8; cyl.inputs['Rings'].default_value = 5; cyl.inputs['Radius'].default_value = 1.0
trf = gt.nodes.new('GeometryNodeTransform'); trf.inputs['Rotation'].default_value = (0.0, 0.0, 0.0)   # Zylinderachse nach X
def attr(name):
    na = gt.nodes.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = name; return na
a_ang, a_len, a_rad = attr('ang'), attr('len'), attr('rad')
rz = gt.nodes.new('ShaderNodeCombineXYZ'); gt.links.new(a_ang.outputs['Attribute'], rz.inputs['Z'])
e2r = gt.nodes.new('FunctionNodeEulerToRotation'); gt.links.new(rz.outputs[0], e2r.inputs[0])
sc3 = gt.nodes.new('ShaderNodeCombineXYZ'); gt.links.new(a_len.outputs['Attribute'], sc3.inputs['X']); gt.links.new(a_rad.outputs['Attribute'], sc3.inputs['Y']); gt.links.new(a_rad.outputs['Attribute'], sc3.inputs['Z'])
smat = gt.nodes.new('GeometryNodeSetMaterial')
gt.links.new(cyl.outputs['Mesh'], trf.inputs['Geometry']); gt.links.new(gin.outputs[0], iop.inputs['Points']); gt.links.new(trf.outputs['Geometry'], iop.inputs['Instance'])
gt.links.new(e2r.outputs[0], iop.inputs['Rotation']); gt.links.new(sc3.outputs[0], iop.inputs['Scale']); gt.links.new(iop.outputs['Instances'], smat.inputs['Geometry']); gt.links.new(smat.outputs['Geometry'], gout.inputs[0])
ob_p.modifiers.new('inst', 'NODES').node_group = gt
ob_p.visible_shadow = E('KSHADOW', '1') == '1'   # Koernerfasern werfen keine harten Schatten
pm = bpy.data.materials.new('Koerner'); pm.use_nodes = True; pbs = pm.node_tree.nodes['Principled BSDF']
at_ = pm.node_tree.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'col'; at_.attribute_type = 'INSTANCER'
pm.node_tree.links.new(at_.outputs['Color'], pbs.inputs['Base Color']); pbs.inputs['Roughness'].default_value = 0.95
pm.node_tree.links.new(at_.outputs['Color'], pbs.inputs['Emission Color']); pbs.inputs['Emission Strength'].default_value = float(E('KEMIT', '0.4'))   # hebt dunkle Stellen an
lp_ = pm.node_tree.nodes.new('ShaderNodeLightPath'); am_ = pm.node_tree.nodes.new('ShaderNodeMath'); am_.operation = 'MULTIPLY_ADD'
lw_ = pm.node_tree.nodes.new('ShaderNodeLayerWeight'); lw_.inputs['Blend'].default_value = 0.5
soft_ = pm.node_tree.nodes.new('ShaderNodeMath'); soft_.operation = 'SUBTRACT'; soft_.inputs[0].default_value = 1.0; soft_.use_clamp = True
pm.node_tree.links.new(lw_.outputs['Facing'], soft_.inputs[1])
sp_ = pm.node_tree.nodes.new('ShaderNodeMath'); sp_.operation = 'POWER'; sp_.inputs[1].default_value = float(E('SOFTP', '1.2')); pm.node_tree.links.new(soft_.outputs[0], sp_.inputs[0])
KA = float(E('KALPHA', '0.65')); am_.inputs[1].default_value = KA * float(E('KSHA', '0.15')) - KA; am_.inputs[2].default_value = KA   # Schattenstrahl sieht weniger Deckkraft: weicher Schatten, kaum Selbstverschattung
pm.node_tree.links.new(lp_.outputs['Is Shadow Ray'], am_.inputs[0])
am2_ = pm.node_tree.nodes.new('ShaderNodeMath'); am2_.operation = 'MULTIPLY'; pm.node_tree.links.new(am_.outputs[0], am2_.inputs[0]); pm.node_tree.links.new(sp_.outputs[0], am2_.inputs[1])
am3_ = pm.node_tree.nodes.new('ShaderNodeMath'); am3_.operation = 'MULTIPLY'; am3_.use_clamp = True; pm.node_tree.links.new(am2_.outputs[0], am3_.inputs[0]); pm.node_tree.links.new(at_.outputs['Alpha'], am3_.inputs[1]); pm.node_tree.links.new(am3_.outputs[0], pbs.inputs['Alpha']); smat.inputs['Material'].default_value = pm
def set_particles(f):
    me_p.clear_geometry(); r = frame_particles(f)
    if r is None: return
    P, A, L, Rr, C = r; n = len(P)
    if E('DBG'): print('DBG', f, n, 'L', L.max(), 'R', Rr.max(), 'z', P[:,2].min(), P[:,2].max(), 'nan', int(np.isnan(P).sum()+np.isnan(L).sum()), 'bigL', int((L>0.3).sum()), 'bigR', int((Rr>0.02).sum()), flush=True)
    me_p.vertices.add(n); me_p.vertices.foreach_set('co', P.ravel())
    for nm, arr in (('ang', A), ('len', L), ('rad', Rr)):
        a = me_p.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set('value', arr)
    c = me_p.attributes.new('col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', C.ravel()); me_p.update()

t0 = time.time()
FL = [int(v) for v in E('FRAMES').split(',') if v.strip()] if E('FRAMES') else list(range(1, TF + 1))
os.makedirs(os.path.join(OUT, 'f'), exist_ok=True)
for f in FL:
    t1 = time.time(); sc.frame_set(f); set_deposit(f); set_particles(f); sc.render.filepath = os.path.join(OUT, 'f', 'f_%04d.png' % f); bpy.ops.render.render(write_still=True)
    print('BILD', f, round(time.time() - t1, 1), 's', flush=True)
HDF = int(E('HDFRAME', '0'))
if HDF:
    t1 = time.time(); sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.cycles.samples = int(E('HDSPP', '64')); sc.frame_set(HDF); set_deposit(HDF); set_particles(HDF)
    sc.render.filepath = os.path.join(OUT, 'hd.png'); bpy.ops.render.render(write_still=True); print('HD', HDF, round(time.time() - t1, 1), 's', flush=True)
json.dump({'einschlag_bilder': [h['f'] for h in HITS], 'fps': 24, 'film_offset': OFF}, open(os.path.join(OUT, 'timing.json'), 'w'))
print('GESAMT_SEKUNDEN', round(time.time() - t0, 1), flush=True)
try:   # eigenen Cache aufraeumen (hier gibt es keinen; Funktion bleibt fuer einheitliches Verhalten)
    import aufraeumen; aufraeumen.eigen(OUT)
except Exception as e: print('AUFR_FEHLER', e, flush=True)
