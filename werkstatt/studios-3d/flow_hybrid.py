# Leotio Studios Flow-Hybrid v0.8 · 30.11.2026: v0.8: DUSTMODE=1 (V1 Rauch: Mantaflow-Dichte als weiche Farbmasse) / 2 (V2 Dichte: Koerner zu weicher Dichte aufsummiert), keine sichtbaren Einzelkoerner; v0.7: v0.7: nasse Koerner (ROUGH/SPEC glaenzend, LFALL: liegende Koerner beider Schlaege 'zerlaufen' zum Aquarell-Belag), Belag als lasierende Lasur (WASH=1, Multiply) mit Pigmentrand (DEDGE); v0.6: v0.6: Belag aus liegenden Koernern (bleiben im Quadrat stehen), Belagkarte nur als schwacher Untergrund (DEPK), Staubschleier aus sehr feinen hellen Koernern (DUST), Rillenmaske nur fuer liegende Koerner (Luftphase deckt ruhig), WINDOW=1 Fenster-Render; v0.5: v0.5: Look mehlig/pigmentig (STUFE=A|B|C oder Einzelwerte): feinere/mehr Koerner, matt, Helligkeits-/Saettigungsstreuung, duenne Stellen pastellig, Belag koernig-fleckig (DGR); v0.4: v0.4: Blau setzt sich wie Gelb (liegende Koerner blenden nach der Landung aus statt spaet am Schluss, Belag-Rampe eigens fuer Blau, eigenes Ausblenden), Rillen des L bleiben frei (Maske fuer Koerner, auch absinkende); v0.3: v0.3: Kegel statt Schlauch (Oeffnungswinkel je Korn), Dichte nimmt nach aussen ab, Kern als dichte weiche Wolke, Streuung des Anfangsimpulses, Ausblenden frueher; v0.2: v0.2: Seitenkomponente/Verwirbelung der Strahlen, Gas 256, Streupunkte nach Gasdichte ausblenden, frische Koerner kleiner/weicher, Schatten blendet je Schlag ein; Rauch traegt Koerner: Mantaflow-Gas (UNI-Cache, Geschwindigkeitsfeld) je Schlag, Koerner (zwei Korngroessen, weiche Kugeln) werden in numpy durch das Feld advektiert; Aufraeumen (aufraeumen.py). Vorgaenger: flow_epic.py v0.12 (feste Bahnen), flow_test.py v0.6 (Rauch). Aufruf: blender -b --python flow_hybrid.py -- AUSGABEORDNER
# Aufruf: blender -b --python flow_epic.py -- AUSGABEORDNER
# Umgebung: TF=100 Bilder  RES=256 DW=2.4 DH=0.9  FA=4 (Einschlagbild Schlag 1)  GAP=26 (Abstand Schlag 2 in Bildern, Takt 1,08 s)  HDFRAME=40 (ein HD-Standbild)  FRAMES=Liste  SIM=<simT_a8e>
import bpy, math, os, sys, time, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene
from mathutils import Vector
import numpy as np
E = os.environ.get
STUFEN = {'A': dict(NP='1200000', FRM='0.85', CF='0.06', CRM='2.4', KALPHA='0.7', KEMIT='0.3', BRV='0.12', SATV='0.10', THIN='0.25', DGR='0.22', PASTELP='0.30'),
          'B': dict(NP='1600000', FRM='0.70', CF='0.07', CRM='2.5', KALPHA='0.75', KEMIT='0.22', BRV='0.20', SATV='0.18', THIN='0.40', DGR='0.40', PASTELP='0.25'),
          'C': dict(NP='2000000', FRM='0.60', CF='0.08', CRM='2.6', KALPHA='0.80', KEMIT='0.15', BRV='0.28', SATV='0.25', THIN='0.55', DGR='0.55', PASTELP='0.20')}
if E('STUFE') in STUFEN:
    for k_, v_ in STUFEN[E('STUFE')].items(): os.environ.setdefault(k_, v_)   # Einzelwerte der Umgebung haben Vorrang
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
    dam = pn.nodes.new('ShaderNodeMath'); dam.operation = 'MULTIPLY'; pn.links.new(imgD.outputs['Alpha'], dam.inputs[0])
    dram2 = pn.nodes.new('ShaderNodeValue'); dram2.outputs[0].default_value = 0.0   # eigene Rampe fuer den blauen Belag (Schlag 2)
    sepc = pn.nodes.new('ShaderNodeSeparateColor'); pn.links.new(imgD.outputs['Color'], sepc.inputs[0])
    bsub = pn.nodes.new('ShaderNodeMath'); bsub.operation = 'SUBTRACT'; pn.links.new(sepc.outputs['Blue'], bsub.inputs[0]); pn.links.new(sepc.outputs['Red'], bsub.inputs[1])
    bk_ = pn.nodes.new('ShaderNodeMath'); bk_.operation = 'MULTIPLY'; bk_.use_clamp = True; bk_.inputs[1].default_value = 4.0; pn.links.new(bsub.outputs[0], bk_.inputs[0])
    rmix = pn.nodes.new('ShaderNodeMix'); rmix.data_type = 'FLOAT'; pn.links.new(bk_.outputs[0], rmix.inputs['Factor']); pn.links.new(dram.outputs[0], rmix.inputs['A']); pn.links.new(dram2.outputs[0], rmix.inputs['B']); pn.links.new(rmix.outputs['Result'], dam.inputs[1])
    DGR = float(E('DGR', '0.0'))   # Belag koernig und fleckig: ungleiche Dicke (grob), Koernung (fein), Farbstreuung
    if DGR > 0:
        n1 = pn.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = float(E('DGS1', '9')); n1.inputs['Detail'].default_value = 6; pn.links.new(gg.outputs['Position'], n1.inputs['Vector'])
        n2 = pn.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = float(E('DGS2', '420')); n2.inputs['Detail'].default_value = 3; pn.links.new(gg.outputs['Position'], n2.inputs['Vector'])
        t1 = pn.nodes.new('ShaderNodeMath'); t1.operation = 'MULTIPLY_ADD'; t1.inputs[1].default_value = 2.0 * DGR * float(E('DGC', '1.0')); t1.inputs[2].default_value = 1.0 - DGR * float(E('DGC', '1.0')); pn.links.new(n1.outputs['Fac'], t1.inputs[0])
        t2 = pn.nodes.new('ShaderNodeMath'); t2.operation = 'MULTIPLY_ADD'; t2.inputs[1].default_value = 1.2 * DGR; t2.inputs[2].default_value = 1.0 - 0.6 * DGR; pn.links.new(n2.outputs['Fac'], t2.inputs[0])
        d1 = pn.nodes.new('ShaderNodeMath'); d1.operation = 'MULTIPLY'; pn.links.new(dam.outputs[0], d1.inputs[0]); pn.links.new(t1.outputs[0], d1.inputs[1])
        d2 = pn.nodes.new('ShaderNodeMath'); d2.operation = 'MULTIPLY'; d2.use_clamp = True; pn.links.new(d1.outputs[0], d2.inputs[0]); pn.links.new(t2.outputs[0], d2.inputs[1])
        pn.links.new(d2.outputs[0], mx.inputs['Factor'])
        cv = pn.nodes.new('ShaderNodeMath'); cv.operation = 'MULTIPLY_ADD'; cv.inputs[1].default_value = 0.9 * DGR; cv.inputs[2].default_value = 1.2 - 0.45 * DGR; pn.links.new(n2.outputs['Fac'], cv.inputs[0]); pn.links.new(cv.outputs[0], gn_.inputs['B'])
    else:
        pn.links.new(dam.outputs[0], mx.inputs['Factor'])
    pn.links.new(gn_.outputs['Result'], mx.inputs['B'])
    if E('WASH', '0') == '1':   # Aquarell: lasierend (Multiply auf das Papier) mit dunklerem Pigmentrand an den Belagkanten
        mx.blend_type = 'MULTIPLY'
        om = pn.nodes.new('ShaderNodeMath'); om.operation = 'SUBTRACT'; om.inputs[0].default_value = 1.0; pn.links.new(dam.outputs[0], om.inputs[1])
        pe = pn.nodes.new('ShaderNodeMath'); pe.operation = 'MULTIPLY'; pn.links.new(dam.outputs[0], pe.inputs[0]); pn.links.new(om.outputs[0], pe.inputs[1])
        pk = pn.nodes.new('ShaderNodeMath'); pk.operation = 'MULTIPLY'; pk.inputs[1].default_value = 1.6 * float(E('DEDGE', '0.6')); pn.links.new(pe.outputs[0], pk.inputs[0])
        gk = pn.nodes.new('ShaderNodeMath'); gk.operation = 'SUBTRACT'; gk.use_clamp = True; gk.inputs[0].default_value = 1.0; pn.links.new(pk.outputs[0], gk.inputs[1])
        ex = pn.nodes.new('ShaderNodeMix'); ex.data_type = 'RGBA'; ex.blend_type = 'MULTIPLY'; ex.inputs['Factor'].default_value = 1.0; pn.links.new(mx.outputs['Result'], ex.inputs['A']); pn.links.new(gk.outputs[0], ex.inputs['B'])
        pn.links.new(ex.outputs['Result'], pb.inputs['Base Color'])
    else:
        pn.links.new(mx.outputs['Result'], pb.inputs['Base Color'])
SIMCAP = 186   # Sim-Bild, ab dem Schlag 3 (Rot) liegt
def simk(f): return min(2 * (f + OFF), SIMCAP)
DEPK = float(E('DEPK', '1.0'))
def set_deposit(f):
    if imgD is None: return
    if E('DYN', '0') == '1':   # v0.7: Belag kommt aus den verlaufenen Koernern (update_belag), keine Sim-Karte
        dram.outputs[0].default_value = DEPK; dram2.outputs[0].default_value = DEPK; return
    x = (f - FA - float(E('DDELAY', '8'))) / float(E('DRAMP', '40')); dram.outputs[0].default_value = DEPK * max(0.0, min(1.0, x)) ** 1.5
    x2 = (f - (FA + GAP) - float(E('DDELAY2', '4'))) / float(E('DRAMP2', '28')); dram2.outputs[0].default_value = DEPK * max(0.0, min(1.0, x2)) ** 1.5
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

# --- Hybrid: Mantaflow-Gas je Schlag liefert das Geschwindigkeitsfeld (UNI-Cache, vel_NNNN.uni), die Koerner werden in numpy hindurch advektiert
import gzip, struct
NP = int(E('NP', '1000000')); SHUT = float(E('SHUT', '0.35')); T1, T2 = float(E('T1', '2.3')), float(E('T2', '3.1'))
HUSE = [int(v) for v in E('HITS', '0,1').split(',') if v.strip()]                 # 0 = Schlag 1 (Gelb), 1 = Schlag 2 (Blau)
DW = float(E('DW', '5.0')); DH = float(E('DH', '0.8')); RES = int(E('RES', '256')); FRS = int(E('FRS', '50')); SPF = float(E('SPF', '0.35'))   # Domain 5 m um den Schlagpunkt; Sim-Bild je Filmbild
VK = float(E('VK', '2.87')); U0 = float(E('U0', '5.5')); TAUF, TAUC = float(E('TAUF', '0.6')), float(E('TAUC', '1.2')); VSF, VSC = float(E('VSF', '0.08')), float(E('VSC', '0.15'))
NSUB = int(E('NSUB', '2')); FST = float(E('FST', '0.25')); SIDE = float(E('SIDE', '0.35')); DLO, DHI = float(E('DLO', '0.004')), float(E('DHI', '0.03')); FRESH = float(E('FRESH', '0.4')); DIFF = float(E('DIFF', '0.03')); CF = float(E('CF', '0.06')); WMAX = float(E('WMAX', '2'))
def lin(a): return a
def rd_dens(path):
    raw = gzip.open(path, 'rb').read(); dx, dy, dz = struct.unpack('<3i', raw[4:16]); n = dx * dy * dz
    return np.frombuffer(raw[len(raw) - n * 4:], dtype=np.float32).reshape(dz, dy, dx, 1)
def rd_vel(path):
    raw = gzip.open(path, 'rb').read(); dx, dy, dz = struct.unpack('<3i', raw[4:16]); n = dx * dy * dz * 3
    return np.frombuffer(raw[len(raw) - n * 4:], dtype=np.float32).reshape(dz, dy, dx, 3)

def sim_hit(hi, h, thj, vj):
    """Gas-Simulation fuer einen Schlag: Strahlquellen radial (leicht gegen die Flaeche), danach Domain wieder entfernen. Gibt die Geschwindigkeitsfelder zurueck."""
    px, py = h['p']; rng = random.Random(7 + hi)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(px, py, DH / 2)); dom = bpy.context.active_object; dom.name = 'Domain%d' % hi; dom.scale = (DW, DW, DH)
    md = dom.modifiers.new('fluid', 'FLUID'); md.fluid_type = 'DOMAIN'; ds = md.domain_settings
    ds.domain_type = 'GAS'; ds.resolution_max = RES; ds.use_noise = False; ds.vorticity = float(E('VORT', '0.8')); ds.alpha = float(E('SINK', '2.5')); ds.beta = 0.0
    ds.time_scale = float(E('TS', '1.0')); ds.use_collision_border_bottom = True
    for s_ in ('top', 'front', 'back', 'left', 'right'):
        try: setattr(ds, 'use_collision_border_' + s_, False)
        except Exception: pass
    ds.cache_type = 'ALL'; ds.cache_data_format = 'UNI'; cd = os.path.join(OUT, 'cache'); ds.cache_directory = cd; ds.cache_frame_start, ds.cache_frame_end = 1, FRS
    objs = [dom]
    def quelle(name, r, loc, vel, vnorm, dens, frames):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=16, ring_count=8); o = bpy.context.active_object; o.name = name
        mf = o.modifiers.new('fluid', 'FLUID'); mf.fluid_type = 'FLOW'; fs = mf.flow_settings
        fs.flow_type = 'SMOKE'; fs.flow_behavior = 'INFLOW'; fs.flow_source = 'MESH'; fs.density = dens; fs.surface_distance = 1.0
        fs.use_initial_velocity = True; fs.velocity_normal = vnorm; fs.velocity_coord = vel
        fs.use_inflow = True; fs.keyframe_insert('use_inflow', frame=1); fs.use_inflow = False; fs.keyframe_insert('use_inflow', frame=1 + frames)
        o.hide_render = True; objs.append(o)
    VEL = float(E('VEL', '16')); BJ = int(E('BURSTJ', '4')); JZ = float(E('JZ', '-0.25')); JD = float(E('JETDENS', '3.0')); SZM = float(E('SZM', '1.0'))
    # Ausgleich: Gesamtimpuls der Strahlen auf null, damit die Wolke nicht als Ganzes abdriftet (Gegenstrahlen faecherfoermig um die Gegenrichtung)
    if E('BAL', '1') == '1':
        nx, ny = float(np.sum(vj * np.cos(thj))), float(np.sum(vj * np.sin(thj))); nn = math.hypot(nx, ny); a0 = math.atan2(-ny, -nx); ks = [-2, -1, 0, 1, 2]; wk_ = [math.cos(k * math.radians(30)) for k in ks]; den = sum(w * math.cos(k * math.radians(30)) for k, w in zip(ks, wk_))
        thj = list(thj) + [a0 + math.radians(30) * k for k in ks]; vj = list(vj) + [nn * w / den for w in wk_]
    for i, (th, vv) in enumerate(zip(thj, vj)):
        quelle('Strahl%d' % i, 0.07 * SZM, (px + math.cos(th) * 0.05, py + math.sin(th) * 0.05, 0.12), (math.cos(th) * vv * VEL - math.sin(th) * vv * VEL * SIDE * rng.uniform(-1, 1), math.sin(th) * vv * VEL + math.cos(th) * vv * VEL * SIDE * rng.uniform(-1, 1), JZ * vv * VEL), 0.0, JD, BJ)
    quelle('Kern', 0.14, (px, py, 0.14), (0, 0, -VEL * 0.15), VEL * 0.22, float(E('COREDENS', '2.0')), int(E('BURSTC', '9')))
    bpy.context.view_layer.objects.active = dom
    if E('REUSE') == '1' and os.path.exists(os.path.join(cd, 'data', 'vel_%04d.uni' % FRS)): print('BAKE_WIEDERVERWENDET', hi, flush=True)
    else:
        t0_ = time.time(); bpy.ops.fluid.bake_data(); print('BAKE_SEKUNDEN', hi, round(time.time() - t0_, 1), flush=True)
    V = [rd_vel(os.path.join(cd, 'data', 'vel_%04d.uni' % k)) for k in range(1, FRS + 1)]
    Dn = [(rd_dens(os.path.join(cd, 'data', 'density_%04d.uni' % k))[int(E('DZL', '2')):].sum(axis=0)[..., 0], rd_dens(os.path.join(cd, 'data', 'density_%04d.uni' % k))[:int(E('DZL', '2'))].sum(axis=0)[..., 0]) for k in range(1, FRS + 1)] if E('DUSTMODE', '0') == '1' else None   # V1: Dichte entlang z summiert (Draufsicht)
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
    return V, Dn

def sample(V, pos, org, cell):
    dz, dy, dx, _ = V.shape; g = (pos - org) / cell - 0.5
    ins = ((g[:, 0] >= -1) & (g[:, 0] <= dx) & (g[:, 1] >= -1) & (g[:, 1] <= dy)).astype(np.float32)
    x0 = np.clip(np.floor(g[:, 0]).astype(np.int32), 0, dx - 2); y0 = np.clip(np.floor(g[:, 1]).astype(np.int32), 0, dy - 2); z0 = np.clip(np.floor(g[:, 2]).astype(np.int32), 0, max(dz - 2, 0))
    fx = np.clip(g[:, 0] - x0, 0, 1).astype(np.float32); fy = np.clip(g[:, 1] - y0, 0, 1).astype(np.float32); fz = np.clip(g[:, 2] - z0, 0, 1).astype(np.float32)
    nc = V.shape[3]; flat = V.reshape(-1, nc); out = np.zeros((len(pos), nc), np.float32); z1 = min(1, dz - 1)
    for di in (0, 1):
        for dj in (0, 1):
            for dk in (0, 1):
                w = (fx if di else 1 - fx) * (fy if dj else 1 - fy) * (fz if dk else 1 - fz)
                out += flat[((z0 + dk * z1) * dy + (y0 + dj)) * dx + (x0 + di)] * w[:, None]
    return out * ins[:, None]

BC = []   # Belag-Beitraege des aktuellen Bildes: (Zellindex, Gewicht, Farbe)
NB = int(E('NB', '512')); WL0, WL1, WDRY = float(E('WL0', '0.2')), float(E('WL1', '1.0')), float(E('WDRY', '1.5')); WDK = float(E('WDK', '0.15')); WGROW = float(E('WGROW', '0.9')); WFLAT = float(E('WFLAT', '0.6'))
WK = float(E('WK', '0.22')); WBLUR = float(E('WBLUR', '2.5')); RIMK, RIMD = float(E('RIMK', '5.0')), float(E('RIMD', '0.18'))
def gblur(A, s):
    F = np.fft.rfft2(A); fy = np.fft.fftfreq(A.shape[0])[:, None]; fx = np.fft.rfftfreq(A.shape[1])[None, :]
    return np.fft.irfft2(F * np.exp(-2 * np.pi ** 2 * s ** 2 * (fx ** 2 + fy ** 2)), s=A.shape)
_ii = (np.arange(NB) + 0.5) / NB * 2 - 1; _x, _y = np.meshgrid(_ii, _ii)   # Zeile = y (unten = -1), Spalte = x
_u, _v = (_x + 1.0) / 0.01, (1.0 - _y) / 0.01; _WG = 7.881; _m = float(E('GMI', '0.2'))
_gr = (((_u < _WG + _m) | (_u > 200 - _WG - _m)) | ((_v < _WG + _m) | (_v > 200 - _WG - _m)) | ((_u > 54.638 - _m) & (_u < 62.519 + _m) & (_v < 145.362 + _m)) | ((_v > 137.481 - _m) & (_v < 145.362 + _m) & (_u > 54.638 - _m)))
GM = np.clip(1.0 - gblur(_gr.astype(np.float32), 0.7), 0, 1)   # Belag-Maske: Rillen bleiben frei (weiche 1-Pixel-Kante)
imgB = None
if SIM and E('DYN', '0') == '1' and imgD is not None:
    imgB = bpy.data.images.new('belag', NB, NB, alpha=True, float_buffer=True); imgB.colorspace_settings.name = 'Non-Color'; imgB.alpha_mode = E('ALPMODE', 'STRAIGHT'); imgD.image = imgB
def update_belag():
    if imgB is None: return
    W = np.zeros(NB * NB); C3 = [np.zeros(NB * NB) for _ in range(3)]
    for idx, w, rgb in BC:
        W += np.bincount(idx, weights=w, minlength=NB * NB)
        for c in range(3): C3[c] += np.bincount(idx, weights=w * rgb[:, c], minlength=NB * NB)
    W = W.reshape(NB, NB).astype(np.float32); bl = lambda A: (0.6 * gblur(A, WBLUR) + 0.4 * gblur(A, 3 * WBLUR))   # nass: zwei Verlaufsbreiten
    Wb = np.maximum(bl(W), 0); a = 1 - np.exp(-WK * Wb); cols = [bl(C3[c].reshape(NB, NB).astype(np.float32)) / np.maximum(Wb, 1e-6) for c in range(3)]
    a = a * GM; rim = np.clip((a - gblur(a, 6.0)) * RIMK, 0, 1); cols = [np.clip(cc * (1 - RIMD * rim), 0, 1) for cc in cols]   # Trocknungsrand an den Fleckgrenzen
    arr = np.stack(cols + [a], -1).astype(np.float32); imgB.pixels.foreach_set(arr.ravel()); imgB.update()
    if E('DUMPB'):   # Diagnose: Belagkarte als Datei und Kennzahlen
        np.save(os.path.join(OUT, 'belag_%s.npy' % E('DUMPB')), arr); print('BELAG', 'a max', float(arr[..., 3].max()), 'mean rgb where a>0.5', [float(arr[..., c][arr[..., 3] > 0.5].mean()) if (arr[..., 3] > 0.5).any() else -1 for c in range(3)], flush=True)
class Hit:
    def __init__(self, hi, h):
        self.hi, self.h = hi, h; rng = np.random.default_rng(100 + hi); self.rng = rng; px, py = h['p']; N = NP
        NLp, NSp = int(E('NLP', '10')), int(E('NSP', '70'))
        gaps = rng.gamma(float(E('GAPK', '0.7')), 1.0, NLp); thL = 2 * np.pi * np.cumsum(gaps) / gaps.sum() + rng.uniform(0, 6.3)
        RL = np.exp(rng.normal(np.log(float(E('RLM', '2.4'))), float(E('RLSIG', '0.55')), NLp)).clip(1.0, 4.5)
        thS = rng.uniform(0, 2 * np.pi, NSp); RS = rng.uniform(0.5, 1.4, NSp)
        th = np.concatenate([thL, thS]); R = np.concatenate([RL, RS]); pw = rng.uniform(float(E('PWMIN', '0.01')), 1.0, len(th)) ** float(E('PWEXP', '2.0'))
        self.thj, self.vj = thL, (RL / RL.mean()) ** 0.8 * rng.uniform(0.8, 1.2, NLp)      # Strahlquellen im Gas: gleiche Richtungen wie die langen Fahnen
        self.V, self.Dn = sim_hit(hi, h, self.thj, self.vj); self.dens = np.ones(NP, np.float32); dxm = DW / self.V[0].shape[2]; self.vscale = dxm * VK; self.org = np.array([px - DW / 2, py - DW / 2, 0.0], np.float32); self.cell = np.array([DW / self.V[0].shape[2], DW / self.V[0].shape[1], DH / self.V[0].shape[0]], np.float32)
        isL = rng.random(N) < float(E('FL', '0.8')); pL = pw[:NLp] / pw[:NLp].sum(); pS = pw[NLp:] / pw[NLp:].sum()
        pid = np.where(isL, rng.choice(NLp, N, p=pL), NLp + rng.choice(NSp, N, p=pS)); wid = rng.uniform(float(E('WMIN', '0.35')), float(E('WMAXF', '2.2')), len(th))
        fib = rng.normal(0, np.radians(float(E('FIBS', '5'))), (len(th), 6)); fidx = rng.integers(0, 6, N)
        self.coarse = rng.random(N) < CF; self.dust = (rng.random(N) < float(E('DUST', '0.0'))) & ~self.coarse   # Staubschleier: sehr feine, helle, gasgetragene Koerner
        ang = th[pid] + fib[pid, fidx] * wid[pid] + rng.normal(0, np.radians(float(E('JIT', '0.6'))), N) * wid[pid] * np.where(self.coarse, float(E('CJ', '0.3')), float(E('FJ', '1.6')))
        ang = ang + rng.normal(0, np.radians(float(E('ASCAT', '3'))), N)   # Anfangsimpuls nicht rein radial
        core = rng.random(N) < float(E('CORE', '0.2')); self.core = core; ang = np.where(core, rng.uniform(0, 2 * np.pi, N), ang)
        self.cone = (rng.normal(0, float(E('CONE', '0.08')), N) * wid[pid]).astype(np.float32)   # Oeffnungswinkel je Korn: Kegel statt Schlauch
        sp = U0 * (R[pid] / 2.4) * (0.15 + 0.85 * rng.random(N) ** 0.7) * rng.lognormal(0, float(E('SSCAT', '0.2')), N); sp = np.where(core, 0.3 * U0 * rng.random(N), sp); sp = np.where(self.dust, sp * float(E('DSP', '0.7')), sp)
        r0 = np.sqrt(rng.random(N)) * 0.10
        self.pos = np.stack([px + np.cos(ang) * r0, py + np.sin(ang) * r0, 0.10 + 0.10 * rng.random(N)], 1).astype(np.float32)
        self.vel = np.stack([np.cos(ang) * sp, np.sin(ang) * sp, -0.08 * sp * rng.random(N)], 1).astype(np.float32)
        self.tau = np.where(self.coarse, TAUC, TAUF).astype(np.float32) * (0.7 + 0.6 * rng.random(N)).astype(np.float32); self.vs = np.where(self.coarse, VSC, VSF).astype(np.float32)
        self.tau = np.where(core, float(E('TAUK', '0.6')), self.tau).astype(np.float32); self.vs = np.where(core, float(E('VSK', '0.08')), self.vs).astype(np.float32)
        self.tau = np.where(self.dust, float(E('TAUD', '0.2')), self.tau).astype(np.float32); self.vs = np.where(self.dust, float(E('VSD', '0.03')), self.vs).astype(np.float32)   # Kern: dichte, traege, langsam sinkende Wolke
        self.dl = (rng.uniform(0, 2.0, N) / 24.0).astype(np.float32); self.land = np.full(N, -1.0, np.float32); self.last = h['f'] - 1
        col = np.array(h['col'], np.float32); pa = float(E('PASTELP', '0.30' if hi == 0 else '0.40'))
        w = (rng.random(N) ** 1.5 * pa).astype(np.float32); br = (1.0 + float(E('BRV', '0.1')) * (rng.random(N) * 2 - 1)).astype(np.float32); sat = (1.0 + float(E('SATV', '0.0')) * (rng.random(N) * 2 - 1)).astype(np.float32)
        rgb = (col[None, :] * br[:, None]); gy = rgb.mean(axis=1, keepdims=True); rgb = gy + (rgb - gy) * sat[:, None]; rgb = rgb * (1 - w[:, None]) + 0.9 * w[:, None]; rgb = np.where(self.coarse[:, None], rgb * float(E('CDK', '0.85')), rgb); rgb = np.where(self.dust[:, None], rgb * (1 - float(E('DPALE', '0.5'))) + 0.95 * float(E('DPALE', '0.5')), rgb)
        al = np.where(self.coarse, float(E('CAL', '3.0')), float(E('FAL', '1.0'))).astype(np.float32); al = np.where(self.dust, al * float(E('DAL', '0.6')), al).astype(np.float32)
        self.col = np.concatenate([np.clip(rgb, 0, 1), al[:, None]], 1).astype(np.float32)
        self.rad0 = (float(E('RP', '0.0017')) * h['sz'] * (0.7 + 0.6 * rng.random(N)) * np.where(self.coarse, float(E('CRM', '2.4')), float(E('FRM', '1.0'))) * np.where(core, float(E('COREM', '1.3')), 1.0) * np.where(self.dust, float(E('DRM', '0.45')), 1.0)).astype(np.float32)
        self.k = len(self.V)
    def step(self, f):
        self.last = f; hf = self.h['f']; t = (f - hf) / 24.0
        if t < 0: return
        dts = 1.0 / 24.0 / NSUB
        for sub in range(NSUB):
            ts = 1.0 + ((f - hf) + (sub + 0.5) / NSUB) * SPF; ts = min(max(ts, 1.0), self.k); k0 = int(math.floor(ts)); k1 = min(k0 + 1, self.k); wk = ts - k0
            vg = sample(self.V[k0 - 1], self.pos, self.org, self.cell)
            if wk > 1e-3 and k1 != k0: vg = vg * (1 - wk) + sample(self.V[k1 - 1], self.pos, self.org, self.cell) * wk
            vg = vg * self.vscale; vg[:, 2] -= self.vs
            act = (t - self.dl + sub * dts) > 0; rel = ((1 - np.exp(-dts / self.tau)) * act).astype(np.float32)
            self.vel += (vg - self.vel) * rel[:, None]
            if DIFF > 0: self.vel += (self.rng.standard_normal(self.vel.shape, dtype=np.float32) * (DIFF * (np.linalg.norm(self.vel, axis=1) + 0.05) * act)[:, None])   # Turbulenz-Kick: franst die Straenge aus
            self.pos += self.vel * (dts * act)[:, None]
            z = self.pos[:, 2]; hit = (z <= 0.004) & (self.land < 0); self.land[hit] = t
            low = z <= 0.004; self.pos[low, 2] = 0.004; self.vel[low] = 0; np.minimum(self.pos[:, 2], DH, out=self.pos[:, 2])
    def out(self, f):
        hf = self.h['f']; t = (f - hf) / 24.0
        if t < 0: return None
        rv0 = self.pos[:, :2] - np.array(self.h['p'], np.float32); rr0 = np.linalg.norm(rv0, axis=1) + 1e-4
        if E('CONEFIX', '1') == '1':   # v0.6: Kegelversatz VOR allen Masken anwenden (Rillen-, Quadrat-, Dichtemaske sehen die gezeichnete Position; vorher entstanden dadurch linsenfoermige Rillenloecher)
            x = self.pos[:, 0] + (-rv0[:, 1] / rr0) * self.cone * rr0; y = self.pos[:, 1] + (rv0[:, 0] / rr0) * self.cone * rr0
        else: x, y = self.pos[:, 0], self.pos[:, 1]
        outside = (np.abs(x) > 1.0) | (np.abs(y) > 1.0)
        t1_, t2_ = (float(E('TB1', '1.8')), float(E('TB2', '2.5'))) if self.hi == 1 else (T1, T2)   # Blau: eigenes Ausblenden, damit alles vor dem Filmende liegt
        fadeT = np.clip((t2_ - t) / (t2_ - t1_), 0, 1); fadeT = np.where((self.land >= 0) & ~outside & (E('KEEPLAND', '1') == '1'), 1.0, fadeT);   # liegende Koerner im Quadrat bleiben als Belag stehen
        fadeL = np.where((self.land >= 0) & outside, np.clip(1 - (t - self.land) / 0.5, 0, 1), 1.0)
        if (self.hi == 1 or E('LFALL', '0') == '1') and E('LFIN', '0') == '1': fadeL = fadeL * np.where(self.land >= 0, np.clip(1 - (t - self.land - float(E('LF0', '0.45'))) / float(E('LF1', '1.0')), 0, 1), 1.0)   # liegende Koerner blenden nach der Landung aus (Belag uebernimmt)
        u_ = (x + 1.0) / 0.01; v_ = (1.0 - y) / 0.01; WG = 7.881; mg = float(E('GMARG', '1.2'))   # Rillen des L (Logo-Einheiten, 1 = 1 cm): Ring, senkrechter und waagerechter Spalt
        groove = (((u_ > -5) & (u_ < WG + mg) | (u_ > 200 - WG - mg) & (u_ < 205)) & (v_ > -5) & (v_ < 205)) | (((v_ > -5) & (v_ < WG + mg) | (v_ > 200 - WG - mg) & (v_ < 205)) & (u_ > -5) & (u_ < 205)) | ((u_ > 54.638 - mg) & (u_ < 62.519 + mg) & (v_ > 0) & (v_ < 145.362 + mg)) | ((v_ > 137.481 - mg) & (v_ < 145.362 + mg) & (u_ > 54.638 - mg) & (u_ < 205))
        GRV = E('GRV', 'time')
        if GRV == 'old': fadeL = fadeL * np.where(groove & (self.pos[:, 2] < float(E('GZ', '0.05'))), 0.0, 1.0)      # v0.5: Koerner knapp ueber dem Papier auf den Rillen weg (gab linsenfoermige Loecher)
        elif GRV == 'landed': fadeL = fadeL * np.where(groove & (self.land >= 0), 0.0, 1.0)
        else: fadeL = fadeL * np.where(groove, 1.0 - np.clip((t - float(E('GT0', '0.45'))) / float(E('GT1', '0.5')), 0, 1), 1.0)   # v0.6: Rillen werden je Schlag gleichmaessig ueber die ganze Laenge frei (Zeit statt Hoehe), Luftphase deckt ruhig
        on = ((t - self.dl) > 0)
        WL = E('WETLAND', '0') == '1'; ramp = np.zeros(len(self.land), np.float32); fl_all = np.ones(len(self.land), np.float32)
        if WL:   # v0.7: liegende Koerner verlaufen: werden groesser und flacher, blenden aus; der Belag blendet lokal ein (update_belag)
            tl = np.where(self.land >= 0, t - self.land, -1.0).astype(np.float32)
            ramp = (np.clip((tl - WL0) / WL1, 0, 1) * (tl >= 0)).astype(np.float32); wet = (np.clip(1 - (tl - WL0 - WL1) / WDRY, 0, 1) * (tl >= WL0)).astype(np.float32)
            okc = (self.land >= 0) & ~outside & ~groove & on & (ramp > 0)
            if okc.any():
                ixb = np.clip(((x + 1.0) * 0.5 * NB).astype(np.int32), 0, NB - 1); iyb = np.clip(((y + 1.0) * 0.5 * NB).astype(np.int32), 0, NB - 1)
                BC.append((iyb[okc] * NB + ixb[okc], (self.rad0 ** 2 * 1e6 * ramp)[okc].astype(np.float64), self.col[okc, :3] * (1 - WDK * wet[okc])[:, None]))   # frisch verlaufene Stellen etwas dunkler
            fl_all = (1 - WFLAT * ramp).astype(np.float32)
        rad = self.rad0 * fadeT * fadeL * on * np.clip(np.linalg.norm(self.pos[:, :2] - np.array(self.h['p'], np.float32), axis=1) / float(E('CFADE', '0.02')), 0, 1) if float(E('CFADE', '0.02')) > 0 else self.rad0 * fadeT * fadeL * on
        if WL and E('DUSTMODE', '0') == '0': rad = rad * (1 + WGROW * ramp) * (ramp < 0.999)
        rad = rad * (0.45 + 0.55 * np.clip(t / FRESH, 0, 1))                                       # frische Koerner kleiner
        px_, py_ = self.h['p']; GC = float(E('GCELL', '0.12')); nG = int(DW / GC); ix = np.clip(((x - (px_ - DW / 2)) / GC).astype(np.int32), 0, nG - 1); iy = np.clip(((y - (py_ - DW / 2)) / GC).astype(np.int32), 0, nG - 1)
        cnt = np.bincount(ix * nG + iy, minlength=nG * nG).astype(np.float32); ref = max(float(np.percentile(cnt[cnt > 0], 90)), 1.0) if (cnt > 0).any() else 1.0
        self.dens = cnt[ix * nG + iy] / ref                                                       # lokale Korndichte relativ zum dichten Kern
        dens_fac = np.clip((self.dens - DLO) / (DHI - DLO), 0, 1); rad = rad * (1 - np.clip((t - FST) / 0.3, 0, 1) * (1 - dens_fac))   # Streupunkte ausserhalb der Gasdichte ausblenden
        if E('DBG'): print('DBG', self.hi, f, 't', round(t, 2), 'dens mean', float(self.dens.mean()), 'p>DLO', float((self.dens > DLO).mean()), 'rad>0', float((rad > 1e-5).mean()), 'z mean', float(self.pos[:, 2].mean()), 'landed', float((self.land >= 0).mean()), flush=True)
        spd = np.linalg.norm(self.vel[:, :2], axis=1); ln = np.clip(spd * SHUT / 24.0, 2.0 * self.rad0, WMAX * 2.0 * self.rad0); ang = np.arctan2(self.vel[:, 1], self.vel[:, 0])
        k = rad > 1e-5
        rv = self.pos[:, :2] - np.array(self.h['p'], np.float32); rr = np.linalg.norm(rv, axis=1) + 1e-4; P = self.pos.copy()
        P[:, 0] = x; P[:, 1] = y   # Kegel: seitlicher Versatz waechst mit dem Abstand (bereits oben angewendet; ohne CONEFIX wirkt er wie in v0.5 erst hier)
        if E('CONEFIX', '1') != '1': P[:, 0] = self.pos[:, 0] + (-rv[:, 1] / rr) * self.cone * rr; P[:, 1] = self.pos[:, 1] + (rv[:, 0] / rr) * self.cone * rr
        rad = rad * (1 - float(E('RFALL', '0.35')) * np.clip(rr / float(E('RMAXF', '3.0')), 0, 1) * (~self.core)); k = rad > 1e-5   # Dichte/Deckkraft nimmt nach aussen ab
        P[:, 0] -= 0.5 * ln * np.cos(ang); P[:, 1] -= 0.5 * ln * np.sin(ang)
        C = self.col[k].copy(); C[:, 3] *= np.clip(t / 0.12, 0, 1) ** 1.0   # Deckkraft weich einblenden
        if WL and E('DUSTMODE', '0') == '0': C[:, 3] *= (1 - ramp[k])
        thin = float(E('THIN', '0.0'))
        if thin > 0: C[:, :3] = C[:, :3] * (1 - (thin * (1 - np.clip(self.dens[k] / float(E('DSAT', '0.35')), 0, 1)))[:, None]) + 0.93 * (thin * (1 - np.clip(self.dens[k] / float(E('DSAT', '0.35')), 0, 1)))[:, None]   # duenne Stellen pastellig, dichte satt
        sh = np.full(int(k.sum()), float(np.clip((t - 0.1) / 0.5, 0, 1)) ** 2, np.float32)   # Schatten dieses Schlags blendet ein
        if WL: sh = sh * (1 - ramp[k]) * (self.land[k] < 0)   # liegende/verlaufende Koerner werfen keinen Schatten (sonst addiert sich der Selbstschatten dichter Lagen zu dunklen Flecken)
        return P[k], ang[k].astype(np.float32), (0.5 * ln[k]).astype(np.float32), rad[k].astype(np.float32), C, sh, fl_all[k], ramp[k]

HS = [Hit(i, HITS[i]) for i in HUSE]
def advance_to(f):
    for H in HS:
        while H.last < f: H.step(H.last + 1)
def frame_particles(f):
    BC.clear()
    R_ = [r for r in (H.out(f) for H in HS) if r is not None]
    if not R_: return None
    return tuple(np.concatenate([r[i] for r in R_]) for i in range(8))
me_p = bpy.data.meshes.new('Fahnen'); ob_p = bpy.data.objects.new('Fahnen', me_p); bpy.context.collection.objects.link(ob_p)
gt = bpy.data.node_groups.new('FahnenInstanzen', 'GeometryNodeTree')
gt.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); gt.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
gin = gt.nodes.new('NodeGroupInput'); gout = gt.nodes.new('NodeGroupOutput'); iop = gt.nodes.new('GeometryNodeInstanceOnPoints')
cyl = gt.nodes.new('GeometryNodeMeshUVSphere'); cyl.inputs['Segments'].default_value = 8; cyl.inputs['Rings'].default_value = 5; cyl.inputs['Radius'].default_value = 1.0
trf = gt.nodes.new('GeometryNodeTransform'); trf.inputs['Rotation'].default_value = (0.0, 0.0, 0.0)   # Zylinderachse nach X
def attr(name):
    na = gt.nodes.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = name; return na
a_ang, a_len, a_rad = attr('ang'), attr('len'), attr('rad'); a_fl = attr('fl') if E('NOFL', '0') != '2' else None
rz = gt.nodes.new('ShaderNodeCombineXYZ'); gt.links.new(a_ang.outputs['Attribute'], rz.inputs['Z'])
e2r = gt.nodes.new('FunctionNodeEulerToRotation'); gt.links.new(rz.outputs[0], e2r.inputs[0])
sc3 = gt.nodes.new('ShaderNodeCombineXYZ'); gt.links.new(a_len.outputs['Attribute'], sc3.inputs['X']); gt.links.new(a_rad.outputs['Attribute'], sc3.inputs['Y'])
if E('NOFL', '0') in ('1', '2'): gt.links.new(a_rad.outputs['Attribute'], sc3.inputs['Z'])
else:
    zz = gt.nodes.new('ShaderNodeMath'); zz.operation = 'MULTIPLY'; gt.links.new(a_rad.outputs['Attribute'], zz.inputs[0]); gt.links.new(a_fl.outputs['Attribute'], zz.inputs[1]); gt.links.new(zz.outputs[0], sc3.inputs['Z'])
smat = gt.nodes.new('GeometryNodeSetMaterial')
gt.links.new(cyl.outputs['Mesh'], trf.inputs['Geometry']); gt.links.new(gin.outputs[0], iop.inputs['Points']); gt.links.new(trf.outputs['Geometry'], iop.inputs['Instance'])
gt.links.new(e2r.outputs[0], iop.inputs['Rotation']); gt.links.new(sc3.outputs[0], iop.inputs['Scale']); gt.links.new(iop.outputs['Instances'], smat.inputs['Geometry']); gt.links.new(smat.outputs['Geometry'], gout.inputs[0])
ob_p.modifiers.new('inst', 'NODES').node_group = gt
ob_p.visible_shadow = E('KSHADOW', '1') == '1'   # Koernerfasern werfen keine harten Schatten
pm = bpy.data.materials.new('Koerner'); pm.use_nodes = True; pbs = pm.node_tree.nodes['Principled BSDF']
at_ = pm.node_tree.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'col'; at_.attribute_type = 'INSTANCER'
pm.node_tree.links.new(at_.outputs['Color'], pbs.inputs['Base Color']); pbs.inputs['Roughness'].default_value = float(E('ROUGH', '1.0'))
try: pbs.inputs['Specular IOR Level'].default_value = float(E('SPEC', '0.0'))   # matt, keine Glanzlichter
except Exception: pass
pm.node_tree.links.new(at_.outputs['Color'], pbs.inputs['Emission Color']); pbs.inputs['Emission Strength'].default_value = float(E('KEMIT', '0.4'))   # hebt dunkle Stellen an
lp_ = pm.node_tree.nodes.new('ShaderNodeLightPath'); am_ = pm.node_tree.nodes.new('ShaderNodeMath'); am_.operation = 'MULTIPLY_ADD'
lw_ = pm.node_tree.nodes.new('ShaderNodeLayerWeight'); lw_.inputs['Blend'].default_value = 0.5
soft_ = pm.node_tree.nodes.new('ShaderNodeMath'); soft_.operation = 'SUBTRACT'; soft_.inputs[0].default_value = 1.0; soft_.use_clamp = True
pm.node_tree.links.new(lw_.outputs['Facing'], soft_.inputs[1])
sp_ = pm.node_tree.nodes.new('ShaderNodeMath'); sp_.operation = 'POWER'; sp_.inputs[1].default_value = float(E('SOFTP', '1.2')); pm.node_tree.links.new(soft_.outputs[0], sp_.inputs[0])
KA = float(E('KALPHA', '0.65')); am_.inputs[2].default_value = KA
sha_ = pm.node_tree.nodes.new('ShaderNodeAttribute'); sha_.attribute_name = 'sh'; sha_.attribute_type = 'INSTANCER'
shx_ = pm.node_tree.nodes.new('ShaderNodeMath'); shx_.operation = 'MULTIPLY_ADD'; shx_.inputs[1].default_value = KA * float(E('KSHA', '0.15')); shx_.inputs[2].default_value = -KA
pm.node_tree.links.new(sha_.outputs['Fac'], shx_.inputs[0]); pm.node_tree.links.new(shx_.outputs[0], am_.inputs[1])   # Schattenstrahl sieht weniger Deckkraft: weicher Schatten, kaum Selbstverschattung
pm.node_tree.links.new(lp_.outputs['Is Shadow Ray'], am_.inputs[0])
am2_ = pm.node_tree.nodes.new('ShaderNodeMath'); am2_.operation = 'MULTIPLY'; pm.node_tree.links.new(am_.outputs[0], am2_.inputs[0]); pm.node_tree.links.new(sp_.outputs[0], am2_.inputs[1])
am3_ = pm.node_tree.nodes.new('ShaderNodeMath'); am3_.operation = 'MULTIPLY'; am3_.use_clamp = True; pm.node_tree.links.new(am2_.outputs[0], am3_.inputs[0]); pm.node_tree.links.new(at_.outputs['Alpha'], am3_.inputs[1])
if E('ALPATTR', '1') == '1':
    ala_ = pm.node_tree.nodes.new('ShaderNodeAttribute'); ala_.attribute_name = 'al'; ala_.attribute_type = 'INSTANCER'; pm.node_tree.links.new(ala_.outputs['Fac'], am3_.inputs[1])   # v0.7: Deckkraft als eigenes Attribut (statt Alpha im Farb-Attribut)
pm.node_tree.links.new(am3_.outputs[0], pbs.inputs['Alpha']); smat.inputs['Material'].default_value = pm
GE = float(E('GE', '3.0')); NBD = int(E('NBD', '1024')); DZ = float(E('DZ', '0.25'))
imgS = None
if E('DUSTMODE', '0') != '0':
    ob_p.hide_render = True
    imgS = bpy.data.images.new('staub', NBD, NBD, alpha=True, float_buffer=True); imgS.colorspace_settings.name = 'Non-Color'; imgS.alpha_mode = 'STRAIGHT'
    bpy.ops.mesh.primitive_plane_add(size=2 * GE, location=(0, 0, DZ)); ob_s = bpy.context.active_object; ob_s.name = 'Staub'
    ms = bpy.data.materials.new('Staub'); ms.use_nodes = True; nts = ms.node_tree; bs = nts.nodes['Principled BSDF']
    ti = nts.nodes.new('ShaderNodeTexImage'); ti.image = imgS; ti.extension = 'CLIP'; ti.interpolation = 'Linear'
    nts.links.new(ti.outputs['Color'], bs.inputs['Base Color']); nts.links.new(ti.outputs['Alpha'], bs.inputs['Alpha']); bs.inputs['Roughness'].default_value = 1.0
    try: bs.inputs['Specular IOR Level'].default_value = 0.0
    except Exception: pass
    if hasattr(ms, 'blend_method'): ms.blend_method = 'BLEND'
    ob_s.data.materials.append(ms); ob_s.visible_shadow = E('DSHADOW', '1') == '1'
    imgG = bpy.data.images.new('boden', NBD, NBD, alpha=True, float_buffer=True); imgG.colorspace_settings.name = 'Non-Color'; imgG.alpha_mode = 'STRAIGHT'
    bpy.ops.mesh.primitive_plane_add(size=2 * GE, location=(0, 0, 0.004)); ob_g = bpy.context.active_object; ob_g.name = 'Boden'
    mg_ = bpy.data.materials.new('Boden'); mg_.use_nodes = True; ntg = mg_.node_tree; bg_ = ntg.nodes['Principled BSDF']
    tg_ = ntg.nodes.new('ShaderNodeTexImage'); tg_.image = imgG; tg_.extension = 'CLIP'
    ntg.links.new(tg_.outputs['Color'], bg_.inputs['Base Color']); ntg.links.new(tg_.outputs['Alpha'], bg_.inputs['Alpha']); bg_.inputs['Roughness'].default_value = 1.0
    try: bg_.inputs['Specular IOR Level'].default_value = 0.0
    except Exception: pass
    ob_g.data.materials.append(mg_); ob_g.visible_shadow = False
_gi = (np.arange(NBD) + 0.5) / NBD * 2 * GE - GE; GXg, GYg = np.meshgrid(_gi, _gi)
def resample(A, ox, oy, cx, cy):
    gx = (GXg - ox) / cx - 0.5; gy = (GYg - oy) / cy - 0.5; ny, nx = A.shape
    ins = ((gx >= 0) & (gx <= nx - 1) & (gy >= 0) & (gy <= ny - 1)); x0 = np.clip(np.floor(gx).astype(np.int32), 0, nx - 2); y0 = np.clip(np.floor(gy).astype(np.int32), 0, ny - 2)
    fx = np.clip(gx - x0, 0, 1); fy = np.clip(gy - y0, 0, 1)
    return (A[y0, x0] * (1 - fx) * (1 - fy) + A[y0, x0 + 1] * fx * (1 - fy) + A[y0 + 1, x0] * (1 - fx) * fy + A[y0 + 1, x0 + 1] * fx * fy) * ins
_ug, _vg = (GXg + 1.0) / 0.01, (1.0 - GYg) / 0.01; _WGD = 7.881
_grd = ((_ug < _WGD + 0.2) | (_ug > 200 - _WGD - 0.2) | (_vg < _WGD + 0.2) | (_vg > 200 - _WGD - 0.2) | ((_ug > 54.638 - 0.2) & (_ug < 62.519 + 0.2) & (_vg < 145.362 + 0.2)) | ((_vg > 137.481 - 0.2) & (_vg < 145.362 + 0.2) & (_ug > 54.638 - 0.2)))
BMASK = np.clip(1.0 - gblur(_grd.astype(np.float32), 1.2), 0, 1) * ((np.abs(GXg) < 1.0) & (np.abs(GYg) < 1.0))   # Boden-Faerbung nur im Quadrat, Rillen frei
PGR = gblur(np.random.default_rng(5).standard_normal((NBD, NBD)).astype(np.float32), 0.8); PGR = PGR / max(float(PGR.std()), 1e-6)   # Papierkoernung (fest)
def finish(W, C3, DK, dry, ground):
    DS1, DS2, DMIX = float(E('DS1', '3.0')), float(E('DS2', '12.0')), float(E('DMIX', '0.55')); bl = lambda A: DMIX * gblur(A, DS1) + (1 - DMIX) * gblur(A, DS2)
    Wb = np.maximum(bl(W), 0); cols = [bl(C3[c]) / np.maximum(Wb, 1e-9) for c in range(3)]
    DAM = float(E('DAM', '0.92')); a = DAM * (1 - np.exp(-DK * Wb)); thin = float(E('DTHIN', '0.35')) * (1 - a / DAM)
    cols = [np.clip(cc * (1 - thin) + 0.93 * thin, 0, 1) for cc in cols]
    if ground:
        a = a * BMASK
        if dry > 0:   # spaetes Trocknen: feine Papierkoernung (Granulation) und ein zarter Trocknungsrand, dezent
            rim = np.clip((a - gblur(a, 8.0)) * float(E('RIMK', '5.0')), 0, 1); gr = 1 + float(E('GRAN', '0.05')) * dry * PGR
            cols = [np.clip(cc * gr * (1 - float(E('RIMD', '0.12')) * dry * rim), 0, 1) for cc in cols]
    return np.stack(cols + [a], -1).astype(np.float32)
def set_dust(f, r):
    WA = np.zeros((NBD, NBD), np.float32); WG = np.zeros((NBD, NBD), np.float32); CA = [np.zeros((NBD, NBD), np.float32) for _ in range(3)]; CG = [np.zeros((NBD, NBD), np.float32) for _ in range(3)]
    if E('DUSTMODE', '0') == '2':
        if r is not None:
            P, A_, L_, Rr, C, SH, FLT, RMP = r; ix = np.clip(((P[:, 0] + GE) / (2 * GE) * NBD).astype(np.int32), 0, NBD - 1); iy = np.clip(((P[:, 1] + GE) / (2 * GE) * NBD).astype(np.int32), 0, NBD - 1)
            w = (Rr.astype(np.float64) ** 2 * 1e6 * C[:, 3]) * float(E('DW2', '1.0')); idx = iy * NBD + ix
            for Wt, Ct, wf in ((WA, CA, 1 - RMP), (WG, CG, RMP)):
                Wt += np.bincount(idx, weights=w * wf, minlength=NBD * NBD).reshape(NBD, NBD).astype(np.float32)
                for c in range(3): Ct[c] += np.bincount(idx, weights=w * wf * C[:, c], minlength=NBD * NBD).reshape(NBD, NBD).astype(np.float32)
        DK = float(E('DK2', '0.02'))
    else:
        DK = float(E('DK1', '0.15'))
        for H in HS:
            hf = H.h['f']; t = (f - hf) / 24.0
            if t < 0: continue
            ts = min(max(1.0 + (f - hf) * SPF, 1.0), H.k); k0 = int(math.floor(ts)); k1 = min(k0 + 1, H.k); wk = ts - k0; px, py = H.h['p']; col = np.array(H.h['col'], np.float32)
            for part, (Wt, Ct) in enumerate(((WA, CA), (WG, CG))):
                Dm = H.Dn[k0 - 1][part] * (1 - wk) + H.Dn[k1 - 1][part] * wk; n = Dm.shape[1]
                Dg = resample(Dm, px - DW / 2, py - DW / 2, DW / n, DW / Dm.shape[0]) * float(E('DW1', '1.0')) * (float(E('DGW', '1.0')) if part else 1.0)
                if part == 0: Dg = Dg * float(np.clip((float(E('DT2', '2.6')) - t) / float(E('DT21', '1.2')), 0, 1))
                Wt += Dg
                for c in range(3): Ct[c] += Dg * col[c]
    dry = float(np.clip((f - float(E('DRY0', '62'))) / float(E('DRY1', '30')), 0, 1))
    arr = finish(WA, CA, DK, 0, False); imgS.pixels.foreach_set(arr.ravel()); imgS.update()
    arg = finish(WG, CG, DK * float(E('DKG', '1.0')), dry, True); imgG.pixels.foreach_set(arg.ravel()); imgG.update()
    if E('DUMPB'): print('STAUB', f, 'air a max', float(arr[..., 3].max()), 'ground a max', float(arg[..., 3].max()), flush=True)
def set_particles(f):
    me_p.clear_geometry(); r = frame_particles(f); update_belag()
    if imgS is not None: set_dust(f, r); return
    if r is None: return
    P, A, L, Rr, C, SH, FLT, RMP = r; n = len(P)
    if E('DBG'): print('DBG', f, n, 'L', L.max(), 'R', Rr.max(), 'z', P[:,2].min(), P[:,2].max(), 'nan', int(np.isnan(P).sum()+np.isnan(L).sum()), 'bigL', int((L>0.3).sum()), 'bigR', int((Rr>0.02).sum()), flush=True)
    me_p.vertices.add(n); me_p.vertices.foreach_set('co', P.ravel())
    ALP = C[:, 3].copy(); C = C.copy()
    if E('ALPATTR', '1') == '1': C[:, 3] = 1.0
    for nm, arr in (('ang', A), ('len', L), ('rad', Rr), ('sh', SH)) + ((('fl', FLT),) if E('NOFL', '0') != '2' else ()) + ((('al', ALP),) if E('ALPATTR', '1') == '1' else ()):
        a = me_p.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set('value', arr)
    c = me_p.attributes.new('col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', C.ravel()); me_p.update()

t0 = time.time()
FL = [int(v) for v in E('FRAMES').split(',') if v.strip()] if E('FRAMES') else list(range(1, TF + 1))
HDS = [int(v) for v in E('HDFRAME', '0').split(',') if v.strip() and v.strip() != '0']
os.makedirs(os.path.join(OUT, 'f'), exist_ok=True)
for f in sorted(set(FL) | set(HDS)):
    advance_to(f)
    if f in FL:
        t1 = time.time(); sc.frame_set(f); set_deposit(f); set_particles(f); sc.render.filepath = os.path.join(OUT, 'f', 'f_%04d.png' % f); bpy.ops.render.render(write_still=True)
        print('BILD', f, round(time.time() - t1, 1), 's', flush=True)
    if f in HDS:
        t1 = time.time(); sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.cycles.samples = int(E('HDSPP', '64')); sc.frame_set(f); set_deposit(f); set_particles(f)
        sc.render.filepath = os.path.join(OUT, 'hd.png' if len(HDS) == 1 else 'hd_%04d.png' % f); bpy.ops.render.render(write_still=True); print('HD', f, round(time.time() - t1, 1), 's', flush=True)
        sc.render.resolution_x, sc.render.resolution_y = RX, RY; sc.cycles.samples = int(E('SPP', '16'))
json.dump({'einschlag_bilder': [h['f'] for h in HITS], 'fps': 24, 'film_offset': OFF}, open(os.path.join(OUT, 'timing.json'), 'w'))
print('GESAMT_SEKUNDEN', round(time.time() - t0, 1), flush=True)
try:   # eigenen Cache aufraeumen (aufraeumen.py)
    import aufraeumen; aufraeumen.eigen(OUT)
except Exception as e: print('AUFR_FEHLER', e, flush=True)
