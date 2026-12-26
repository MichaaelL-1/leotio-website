// Drei Läufer auf der Bahn (Marc, der Läufer in der Mitte, Jana) als echte 3D-Figuren: je ein Modell mit Skelett und einer Laufbewegung,
// live gezeichnet. Die Kamera sitzt genau dort, wo auch die gekippte Bahn (CSS perspective) ihren Blickpunkt hat.
// Dadurch stimmt jeder Blickwinkel von selbst, es wird nichts zusammengesetzt oder überblendet.
import { WebGLRenderer, Scene, PerspectiveCamera, OrthographicCamera, Group, Mesh, PlaneGeometry, MeshBasicMaterial, AnimationMixer, HemisphereLight, DirectionalLight, CanvasTexture, Vector3, GLTFLoader, clone, MeshoptDecoder } from './lib/drei.js';

const MITTE = 0.55;          // Drehpunkt der Bahn (transform-origin 50% 55%)
const SPUR_L = 0.013, SPUR_T = 0.027, SPUR_J = 0.041, VORSPRUNG = 0.04;   // Marc innen, der Läufer in der Mitte, Jana außen; je VORSPRUNG versetzt
const GROSS = 1.8;           // Die Modelle sind in Metern gebaut: Läufer 1,80 m, Jana 1,72 m

// Ort und Laufrichtung für den Anteil u der Runde, in Bildpunkten der flachen Bahn (y nach unten).
function ort(u, w, h, spur) {
  const d = w * spur, r = h / 2 - d, g = w - h, bog = Math.PI * r, lang = 2 * g + 2 * bog;
  let weg = ((u % 1) + 1) % 1 * lang, x, y, kurs, kurve = 0;
  if (weg < g) { x = h / 2 + weg; y = h - d; kurs = 0; }
  else if ((weg -= g) < bog) { const p = Math.PI / 2 - weg / r; x = w - h / 2 + r * Math.cos(p); y = h / 2 + r * Math.sin(p); kurs = -weg / r; kurve = 1; }
  else if ((weg -= bog) < g) { x = w - h / 2 - weg; y = d; kurs = -Math.PI; }
  else { weg -= g; const p = -Math.PI / 2 - weg / r; x = h / 2 + r * Math.cos(p); y = h / 2 + r * Math.sin(p); kurs = -Math.PI - weg / r; kurve = 1; }
  return { x, y, kurs, kurve, lang, g };
}

// Weicher Bodenschatten als kleine Textur.
function schattenBild() {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const x = c.getContext('2d'), v = x.createRadialGradient(32, 32, 2, 32, 32, 31);
  v.addColorStop(0, 'rgba(42,33,28,0.5)'); v.addColorStop(0.55, 'rgba(42,33,28,0.22)'); v.addColorStop(1, 'rgba(42,33,28,0)');
  x.fillStyle = v; x.fillRect(0, 0, 64, 64);
  return new CanvasTexture(c);
}

// Wie schnell der Fuß am Boden nach hinten wandert (Modell-Einheiten je Sekunde). Daraus folgt das Lauftempo,
// bei dem die Füße nicht rutschen.
function bodentempo(gltf) {
  const o = clone(gltf.scene), m = new AnimationMixer(o), clip = gltf.animations[0];
  m.clipAction(clip).play();
  let fuss = null; o.traverse(k => { if (k.isBone && /LeftFoot$/i.test(k.name)) fuss = k; });
  if (!fuss) return 0;
  const n = 48, p = new Vector3(), pkt = [];
  for (let i = 0; i <= n; i++) { m.setTime(clip.duration * i / n); o.updateMatrixWorld(true); fuss.getWorldPosition(p); pkt.push([p.y, p.z]); }
  const ys = pkt.map(q => q[0]), tief = Math.min(...ys), hub = Math.max(...ys) - tief, v = [];
  for (let i = 0; i < n; i++) if (pkt[i][0] < tief + hub * 0.12 && pkt[i + 1][0] < tief + hub * 0.12) v.push((pkt[i][1] - pkt[i + 1][1]) / (clip.duration / n));
  v.sort((a, b) => a - b);
  return v.length ? Math.max(0, v[Math.floor(v.length / 2)]) : 0;
}

function figur(gltf, schatten) {
  const modell = clone(gltf.scene);
  modell.traverse(k => { if (k.isMesh) { k.frustumCulled = false; k.material.roughness = 1; k.material.metalness = 0; } });
  const neig = new Group(), auf = new Group(), halter = new Group();
  neig.add(modell); auf.add(neig); halter.add(auf);
  auf.rotation.x = Math.PI / 2;   // Modell steht auf y, die Bahn liegt in x/y
  const mixer = new AnimationMixer(modell); mixer.clipAction(gltf.animations[0]).play();
  const boden = new Mesh(new PlaneGeometry(1, 1), new MeshBasicMaterial({ map: schatten, transparent: true, depthWrite: false }));
  boden.renderOrder = -1;
  return { modell, neig, auf, halter, mixer, boden, dauer: gltf.animations[0].duration, neigung: 0 };
}

const licht = (ziel, x, y, z) => {
  ziel.add(new HemisphereLight(0xffffff, 0xcdb9a3, 2.5));
  const sonne = new DirectionalLight(0xfff1dd, 1.5); sonne.position.set(x, y, z); ziel.add(sonne); ziel.add(sonne.target);
};

export async function starte({ buehne, bahn, kopf, kopfbahn, winkel, P, ruhig }) {
  const lader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const [mann, jana, gast] = await Promise.all([lader.loadAsync('modell/marc.glb'), lader.loadAsync('modell/jana.glb'), lader.loadAsync('modell/laeufer.glb')]);
  const schatten = schattenBild(), tempo = bodentempo(mann) || 2.4, tempoJ = bodentempo(jana) || tempo, tempoT = bodentempo(gast) || tempo;
  const dpr = Math.min(2, devicePixelRatio || 1);

  // Große Bahn.
  const lw = document.createElement('canvas'); lw.className = 'laeufer dreid'; lw.setAttribute('aria-hidden', 'true'); buehne.appendChild(lw);
  const zeichner = new WebGLRenderer({ canvas: lw, alpha: true, antialias: true }); zeichner.setPixelRatio(dpr);
  const szene = new Scene(), kamera = new PerspectiveCamera(), ebene = new Group();
  kamera.position.set(0, 0, P); szene.add(ebene); licht(ebene, -0.5, -0.6, 1);
  const L = figur(mann, schatten), J = figur(jana, schatten), T = figur(gast, schatten);
  [L, T, J].forEach(f => { ebene.add(f.boden); ebene.add(f.halter); });
  J.mixer.setTime(J.dauer * 0.37); T.mixer.setTime(T.dauer * 0.7);

  let w = 0, h = 0, u = 0.02, sichtbar = true, zuletzt = null, lauftempo = 0;
  L.schritt = J.schritt = T.schritt = 1;
  const messen = () => {
    w = bahn.offsetWidth; h = bahn.offsetHeight; if (!w) return;
    // Die Leinwand ragt über die Bahn hinaus, damit Köpfe und Kurven nicht abgeschnitten werden.
    const links = -w * 0.08, rechts = w * 1.08, oben = -w * 0.24, unten = h + w * 0.07, oy = h * MITTE, n = 20;
    lw.style.left = links + 'px'; lw.style.top = oben + 'px';
    zeichner.setSize(rechts - links, unten - oben);
    kamera.projectionMatrix.makePerspective((links - w / 2) * n / P, (rechts - w / 2) * n / P, (oy - oben) * n / P, (oy - unten) * n / P, n, P * 4);
    kamera.projectionMatrixInverse.copy(kamera.projectionMatrix).invert();
    const hm = Math.max(56, w * 0.17);
    [L, T, J].forEach(f => f.modell.scale.setScalar(hm / GROSS));
    [L, T, J].forEach(f => f.boden.scale.set(hm * 0.62, hm * 0.3, 1));
    // Der Schritt bestimmt das Tempo: so schnell, wie der Fuß am Boden nach hinten wandert.
    const wunsch = (w - h) / 1.2, natur = tempo * hm / GROSS;
    L.schritt = Math.max(0.85, Math.min(1.2, wunsch / natur)); lauftempo = natur * L.schritt;
    J.schritt = lauftempo / (tempoJ * hm / GROSS); T.schritt = lauftempo / (tempoT * hm / GROSS);   // Jana hat ihre eigene Bewegung, läuft aber dasselbe Tempo
    if (ruhig) male(0);
  };
  const stelle = (f, o, dt) => {
    f.halter.position.set(o.x - w / 2, -(o.y - h * MITTE), 0);
    f.halter.rotation.z = -o.kurs + Math.PI / 2;
    f.neigung += (o.kurve * 0.09 - f.neigung) * Math.min(1, dt * 5);   // legt sich weich in die Kurve
    f.neig.rotation.z = -f.neigung;
    f.boden.position.set(f.halter.position.x, f.halter.position.y, 0.6);
    f.boden.rotation.z = -o.kurs;
    f.mixer.update(dt * f.schritt);
  };
  const male = dt => {
    ebene.rotation.x = -winkel();
    const p = ort(u, w, h, SPUR_L), m = ort(u + VORSPRUNG, w, h, SPUR_T), q = ort(u + 2 * VORSPRUNG, w, h, SPUR_J);
    u = (u + dt * lauftempo / p.lang) % 1;
    stelle(L, p, dt); stelle(T, m, dt); stelle(J, q, dt);
    zeichner.render(szene, kamera);
  };

  // Titelzeile: dieselben Figuren, klein und von der Seite, laufen über die feine Linie.
  let oben = null, anteil = 0.2;
  const kopfzeile = () => {
    const c = document.createElement('canvas'); c.className = 'laeufer klein3d'; c.setAttribute('aria-hidden', 'true'); kopfbahn.appendChild(c);
    const z = new WebGLRenderer({ canvas: c, alpha: true, antialias: true }); z.setPixelRatio(dpr);
    const s = new Scene(), k = new OrthographicCamera(0, 1, 1, 0, 1, 400), fl = figur(mann, schatten), fj = figur(jana, schatten), ft = figur(gast, schatten);
    k.position.set(0, 0, 200); licht(s, -0.4, 1, 0.8);
    [fl, ft, fj].forEach(f => { s.add(f.modell); f.modell.rotation.y = Math.PI / 2 - 0.22; });
    fj.mixer.setTime(fj.dauer * 0.37); ft.mixer.setTime(ft.dauer * 0.7);
    return { c, z, s, k, fl, fj, ft, b: 0, hk: 0, fh: 38 };
  };
  const maleOben = dt => {
    if (!oben) { oben = kopfzeile(); kopf.classList.add('laeuft'); }
    const bk = kopfbahn.offsetWidth, hk = kopfbahn.offsetHeight || 44, rand = 40, lauf = bk + 2 * rand;
    if (oben.b !== bk || oben.hk !== hk) {
      oben.b = bk; oben.hk = hk; oben.fh = Math.max(8, Math.min(38, hk - 4));
      oben.z.setSize(bk, hk); oben.k.right = bk; oben.k.top = hk; oben.k.updateProjectionMatrix();
      [oben.fl, oben.ft, oben.fj].forEach(f => f.modell.scale.setScalar(oben.fh / GROSS));
    }
    const tk = tempo * oben.fh / GROSS;
    anteil = (anteil + tk * dt / lauf) % 1;
    const x = anteil * lauf - rand;
    oben.fl.modell.position.set(x, 1, 0); oben.ft.modell.position.set(x + 19, 1, -6); oben.fj.modell.position.set(x + 38, 1, -12);
    oben.fl.mixer.update(dt); oben.ft.mixer.update(dt * tempo / tempoT); oben.fj.mixer.update(dt * tempo / tempoJ);
    oben.z.render(oben.s, oben.k);
  };

  const bild = t => {
    const dt = zuletzt === null ? 0 : Math.min(0.05, (t - zuletzt) / 1000); zuletzt = t;
    if (sichtbar && w) male(dt);
    if (kopfbahn && kopf && kopf.classList.contains('angedockt')) maleOben(dt);
    requestAnimationFrame(bild);
  };
  messen();
  if ('ResizeObserver' in window) new ResizeObserver(messen).observe(bahn);
  if ('IntersectionObserver' in window) new IntersectionObserver(es => { sichtbar = es[0].isIntersecting; }).observe(buehne);
  lw.classList.add('da');
  if (ruhig) { u = 0.06; male(0); } else requestAnimationFrame(bild);
  return { male, maleOben, setze: v => { u = v; } };
}
