/* Leotio – „Papier und Licht“. Startseite: Bühne mit Zeichen. Unterseiten (ohne .zeichen): nur der Bogen, fest im Fenster,
   die Faser wandert beim Scrollen mit, das Licht steht je nach Tageszeit oben links bis oben rechts und folgt Maus oder Finger.
   Die Seite ist ein Bogen Baumwollpapier (WebGL). Das Zeichen ist vertieft geprägt (Tiefdruck), das Licht steht
   schräg oben links und folgt Maus oder Finger. Auftakt einmal pro Sitzung: Bleistift zeichnet die Konstruktion
   (Außenkontur, Zirkel 1 : √2, Lote, Innenkonturen), das Zeichen wird ins Papier gedrückt, dann erscheint der Druck.
   Klick oder Taste überspringt, Klick auf das kleine Logo oben links spielt erneut (nur hier auf der Startseite), ebenso Adresse #intro.
   Ohne WebGL2 bleibt die CSS-Prägung, bei „Bewegung reduzieren“ entfällt der Auftakt. */
// Im Kopf geladen (Studios) wartet das Skript auf den Seitenaufbau und zeichnet noch vor dem ersten Bild.
(function (main) { if (document.body) main(); else document.addEventListener('DOMContentLoaded', main); })(function () {
  var root = document.documentElement;
  var fig = document.querySelector('.hero .figure'), z = fig && fig.querySelector('.zeichen');
  var sheet = !z;
  if (root.classList.contains('fw') && (root.classList.contains('fw-fertig') || root.classList.contains('fw-nochmal'))) return;   // Studios ohne Film: Farbgrund statt Papier
  function plain() { root.classList.remove('intro', 'papier'); }
  var cv = document.createElement('canvas');
  cv.className = 'papier-bg'; cv.setAttribute('aria-hidden', 'true');
  var gl = cv.getContext('webgl2', { antialias: false, premultipliedAlpha: false });
  if (!gl) { plain(); return; }
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var darkQ = matchMedia('(prefers-color-scheme: dark)');

  // ---------- Shader ----------
  var vs = '#version 300 es\nin vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  var fs = '#version 300 es\nprecision highp float;\n' +
    'uniform sampler2D uH;uniform vec4 uTex;uniform vec2 uVp,uOff,uAmb;uniform vec3 uL;uniform float uI,uNight,uDpr,uP;out vec4 o;\n' +
    'float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}\n' +
    'float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}\n' +
    // Baumwollpapier: weiche Wolken, Fasern, feines Korn
    'float paper(vec2 q){vec2 p=q/uDpr;float n=vn(p*.02)*.5+vn(p*.06)*.25;\n' +
    '  float fib=vn(vec2(p.x*1.4,p.y*.18)+vn(p*.04)*7.)*.5+vn(vec2(p.y*1.2,p.x*.15)+3.)*.5;\n' +
    '  return n*.35+fib*.22+vn(p*1.6)*.16+vn(p*.45)*.1;}\n' +
    'vec4 T(vec2 q){vec2 u=(q-uTex.xy)/uTex.zw;if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)return vec4(0.);return texture(uH,u);}\n' +
    // Höhe: R = Zeichen (vertieft), A = breite Mulde, die dicker Karton beim Prägen bildet
    'float Ht(vec2 q){vec4 t=T(q);return -smoothstep(.12,.88,t.r)*3.6*uP-t.a*.22*uP;}\n' +
    'float H(vec2 q){return paper(q+uOff)*.42+Ht(q);}\n' +
    'void main(){vec2 q=gl_FragCoord.xy;vec4 t=T(q);\n' +
    '  float hx=H(q+vec2(1,0))-H(q-vec2(1,0)),hy=H(q+vec2(0,1))-H(q-vec2(0,1));\n' +
    '  vec3 N=normalize(vec3(-hx*.9/uDpr,-hy*.9/uDpr,1.));\n' +
    '  vec3 Lv=vec3(uL.xy-q,uL.z);float d=length(Lv);vec3 L=Lv/d;\n' +
    '  float diff=max(dot(N,L),0.),flat0=max(L.z,.05);\n' +
    '  float att=1./(1.+pow(d/(max(uVp.x,uVp.y)*.7),2.));\n' +
    '  vec3 Hh=normalize(L+vec3(0,0,1));\n' +
    '  vec3 paperC=mix(vec3(.988,.988,.98),vec3(.089,.093,.099),uNight);\n' +
    '  float rel=min(diff/flat0,1.25);float amb=mix(uAmb.x,uAmb.y,uNight);\n' +
    '  float lit=amb+(1.-amb)*att*uI*mix(1.,2.6,uNight);\n' +
    '  vec3 col=paperC*(lit*mix(1.,.3+.7*rel,.8*uI+.2));\n' +
    // Schlagschatten in der Vertiefung: die dem Licht zugewandte Kante wirft Schatten auf den Grund
    '  vec2 ld=normalize(uL.xy-q+1e-3);float sl=uL.z/max(length(uL.xy-q),1.);float h0=Ht(q),occ=0.;\n' +
    '  for(int i=1;i<=6;i++){float dd=float(i)*1.6*uDpr;occ=max(occ,Ht(q+ld*dd)-h0-sl*dd*.8/uDpr);}\n' +
    '  col*=1.-.5*smoothstep(0.,1.2,occ)*uI;\n' +
    '  col*=1.-.22*smoothstep(.12,.88,t.r)*uP;\n' +
    '  col+=pow(max(dot(N,Hh),0.),30.)*mix(.05,.12,uNight)*att*uI;\n' +
    '  col+=(h2(q)-.5)/255.*2.;o=vec4(col,1.);}';
  function sh(type, src) { var x = gl.createShader(type); gl.shaderSource(x, src); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; }
  var pr;
  try {
    pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw new Error('link');
  } catch (e) { plain(); return; }
  gl.useProgram(pr);
  var buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  var loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  var U = {}; ['uH', 'uTex', 'uVp', 'uOff', 'uAmb', 'uL', 'uI', 'uNight', 'uDpr', 'uP'].forEach(function (n) { U[n] = gl.getUniformLocation(pr, n); });
  gl.uniform1i(U.uH, 0);

  document.body.insertBefore(cv, document.body.firstChild);
  root.classList.add('papier');
  if (sheet) cv.style.position = 'fixed';

  // ---------- Zeichen-Geometrie (wie das SVG: Linie 0,0394, Teilung 1 : √2) ----------
  var Q = Math.SQRT1_2, B = 1 - Q, SWR = 0.0394;
  function markQ(c, x, y, s, sw) {
    c.rect(x, y, s, sw); c.rect(x, y + s - sw, s, sw); c.rect(x, y, sw, s); c.rect(x + s - sw, y, sw, s);
    c.rect(x + s * B - sw / 2, y, sw, s * Q + sw / 2); c.rect(x + s * B - sw / 2, y + s * Q - sw / 2, s - s * B + sw / 2, sw);
  }
  function blur(a, w, h, r) { // dreifacher Box-Blur, nähert eine Gauß-Kurve an
    var t = new Float32Array(a.length), pass, x, y, acc, row;
    for (pass = 0; pass < 3; pass++) {
      for (y = 0; y < h; y++) { acc = 0; row = y * w; for (x = -r; x <= r; x++) acc += a[row + Math.min(w - 1, Math.max(0, x))];
        for (x = 0; x < w; x++) { t[row + x] = acc / (2 * r + 1); acc += a[row + Math.min(w - 1, x + r + 1)] - a[row + Math.max(0, x - r)]; } }
      for (x = 0; x < w; x++) { acc = 0; for (y = -r; y <= r; y++) acc += t[Math.min(h - 1, Math.max(0, y)) * w + x];
        for (y = 0; y < h; y++) { a[y * w + x] = acc / (2 * r + 1); acc += t[Math.min(h - 1, y + r + 1) * w + x] - t[Math.max(0, y - r) * w + x]; } }
    }
  }

  // ---------- Aufbau: Leinwand über die ganze Seite, Höhenkarte nur um das Zeichen ----------
  var W = 0, H = 0, dpr = 1, box = null, tex = null, texRect = [0, 0, 1, 1], off = [0, 0], cur = [0, 0];
  function build() {
    // Immer mindestens doppelt rechnen: auf 1x-Bildschirmen (große Monitore) wird das Papier überabgetastet,
    // Korn und Faser werden feiner, die Prägekante glatter. Obergrenze 2 hält Telefone mit 3x schnell.
    dpr = 2;
    if (sheet) { // Bogen ohne Prägung: Leinwand so groß wie das Fenster, leere Höhenkarte
      var vw0 = document.documentElement.clientWidth, vh0 = window.innerHeight;
      W = Math.round(vw0 * dpr); H = Math.round(vh0 * dpr);
      cv.width = W; cv.height = H; cv.style.width = vw0 + 'px'; cv.style.height = vh0 + 'px';
      box = { x: vw0 * .2, y: vh0 * .06, s: 0 };
      if (!tex) { tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); }
      texRect = [-9, -9, 1, 1]; gl.viewport(0, 0, W, H); return;
    }
    var cw = document.documentElement.clientWidth;
    cv.style.height = '0px'; stift.setAttribute('height', '0');
    var ch = Math.max(document.documentElement.scrollHeight, window.innerHeight);
    W = Math.round(cw * dpr); H = Math.round(ch * dpr);
    cv.width = W; cv.height = H; cv.style.width = cw + 'px'; cv.style.height = ch + 'px';
    var r = z.getBoundingClientRect();
    box = { x: r.left + window.scrollX, y: r.top + window.scrollY, s: r.width };
    if (typeof window.LeotioFlugStart === 'function') { FL = window.LeotioFlugStart(box) || null; window.LeotioFlugStart = null; }   // Studios: Zeichen beginnt an der Stelle der Startseite
    var m = box.s * 0.12, side = Math.max(8, Math.round((box.s + 2 * m) * dpr));
    var c = document.createElement('canvas'); c.width = side; c.height = side;
    var x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, side, side); x.fillStyle = '#fff';
    var k = side / (box.s + 2 * m); x.scale(k, k); x.beginPath(); markQ(x, m, m, box.s, box.s * SWR); x.fill('nonzero');
    var d = x.getImageData(0, 0, side, side).data, n = side * side, emb = new Float32Array(n), i;
    for (i = 0; i < n; i++) emb[i] = d[i * 4] / 255;
    blur(emb, side, side, Math.max(1, Math.round(box.s * 0.0022 * dpr)));
    var wide = new Float32Array(emb); blur(wide, side, side, Math.max(3, Math.round(box.s * 0.012 * dpr)));
    var px = new Float32Array(n * 4);
    for (i = 0; i < n; i++) { px[i * 4] = emb[i]; px[i * 4 + 3] = wide[i]; }
    if (tex) gl.deleteTexture(tex);
    tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, side, side, 0, gl.RGBA, gl.FLOAT, px);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    texRect = [(box.x - m) * dpr, H - (box.y + box.s + m) * dpr, side, side];
    gl.viewport(0, 0, W, H);
    stift.setAttribute('width', cw); stift.setAttribute('height', ch); stift.setAttribute('viewBox', '0 0 ' + cw + ' ' + ch);
  }

  // ---------- Bleistift ----------
  var NS = 'http://www.w3.org/2000/svg';
  var stift = document.createElementNS(NS, 'svg');
  stift.setAttribute('class', 'papier-stift'); stift.setAttribute('aria-hidden', 'true'); stift.setAttribute('focusable', 'false');
  stift.innerHTML = '<defs><filter id="graphit" x="-2%" y="-2%" width="104%" height="104%">' +
    '<feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="2" seed="4" result="n"/>' +
    '<feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" xChannelSelector="R" yChannelSelector="G" result="d"/>' +
    '<feTurbulence type="fractalNoise" baseFrequency="1.9" numOctaves="1" seed="11" result="g"/>' +
    '<feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  3 0 0 0 -.75" result="ga"/>' +
    '<feComposite in="d" in2="ga" operator="in"/></filter></defs><g filter="url(#graphit)"></g>';
  if (!sheet) document.body.insertBefore(stift, cv.nextSibling);
  var pg = stift.querySelector('g'), anims = [];
  function pencil() {
    pg.innerHTML = ''; anims.forEach(function (a) { a.cancel(); }); anims = [];
    if (!box || !pg.animate) return;
    var x0 = box.x + off[0], y0 = box.y + off[1], S = box.s, T = SWR, X = .07;
    var P = function (a, b) { return (x0 + a * S).toFixed(1) + ',' + (y0 + b * S).toFixed(1); };
    var gw = Math.max(.7, S * .0018), cw = Math.max(1.1, S * .0028), ez = 'cubic-bezier(.4,0,.3,1)';
    function add(d, w, op, at, dur, dash) {
      var e = document.createElementNS(NS, 'path'); e.setAttribute('d', d); e.style.strokeWidth = w; e.style.opacity = op;
      if (dash) { e.style.strokeDasharray = dash; anims.push(e.animate([{ opacity: 0 }, { opacity: op }], { duration: dur, delay: at, fill: 'both' })); }
      else { e.setAttribute('pathLength', '1'); e.style.strokeDasharray = '1 1';
        anims.push(e.animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], { duration: dur, delay: at, fill: 'both', easing: ez })); }
      pg.appendChild(e);
    }
    // Hilfslinien: Kanten des Quadrats, über die Ecken hinaus
    var G = ST.g; add('M' + P(-X, 0) + ' L' + P(1 + X, 0), gw, .5, G[0], G[2]); add('M' + P(1, -X) + ' L' + P(1, 1 + X), gw, .5, G[0] + G[1], G[2]);
    add('M' + P(1 + X, 1) + ' L' + P(-X, 1), gw, .5, G[0] + 2 * G[1], G[2]); add('M' + P(0, 1 + X) + ' L' + P(0, -X), gw, .5, G[0] + 3 * G[1], G[2]);
    // Außenkontur
    add('M' + P(0, 0) + ' L' + P(1, 0) + ' L' + P(1, 1) + ' L' + P(0, 1) + ' Z', cw, .85, ST.out[0], ST.out[1]);
    // Zirkel: Einstich oben rechts, Radius = Seite, Bogen bis zur Diagonalen
    var c = document.createElementNS(NS, 'circle'); c.setAttribute('cx', (x0 + S).toFixed(1)); c.setAttribute('cy', y0.toFixed(1));
    c.setAttribute('r', Math.max(2.5, S * .008)); c.style.strokeWidth = gw; pg.appendChild(c);
    anims.push(c.animate([{ opacity: 0 }, { opacity: .6 }], { duration: 200, delay: ST.dot, fill: 'both' }));
    add('M' + P(1, 1) + ' A' + S.toFixed(1) + ',' + S.toFixed(1) + ' 0 0 1 ' + P(B, Q), gw, .55, ST.arc[0], ST.arc[1]);
    if (ST.dia) add('M' + P(1, 0) + ' L' + P(B, Q), gw, .45, ST.dia[0], ST.dia[1], (S * .012).toFixed(1) + ' ' + (S * .012).toFixed(1));
    // Lote durch den Schnittpunkt = Mittellinien des L
    add('M' + P(B, -X) + ' L' + P(B, 1 + X), gw, .45, ST.lot[0], ST.lot[2]); add('M' + P(-X, Q) + ' L' + P(1 + X, Q), gw, .45, ST.lot[1], ST.lot[2]);
    // Innenkonturen beidseits der Mittellinien
    add('M' + P(T, T) + ' L' + P(B - T / 2, T) + ' L' + P(B - T / 2, Q + T / 2) + ' L' + P(1 - T, Q + T / 2) + ' L' + P(1 - T, 1 - T) + ' L' + P(T, 1 - T) + ' Z', cw, .85, ST.in1[0], ST.in1[1]);
    add('M' + P(B + T / 2, T) + ' L' + P(1 - T, T) + ' L' + P(1 - T, Q - T / 2) + ' L' + P(B + T / 2, Q - T / 2) + ' Z', cw, .85, ST.in2[0], ST.in2[1]);
    // Bleistift verblasst, während das Zeichen ins Papier sinkt
    anims.push(pg.animate([{ opacity: 1 }, { opacity: 0 }], { duration: PRESS_DUR, delay: PRESS, fill: 'both' }));
  }

  // ---------- Ablauf ----------
  // Auftakt in der Fenstermitte, nach dem Prägen gleitet der Bogen mit dem Zeichen an seinen Platz
  // Takt (ms): Zeichnen bis 3,5 s · Prägen 3,6–4,5 s, der Bleistift verblasst gleichzeitig · kurzes Innehalten ·
  // Gleiten 4,8–6,1 s, sanft anfahren, lang auslaufen · der Eintrag erscheint im Auslaufen, wenn das Zeichen
  // seinen Weg fast zurückgelegt hat (Desktop und Handy gleich; auf dem Handy ist es dann über dem Text hinaus).
  // Drei Takte. „heute“ ist der Stand vom 06.11.2026. „kurz“ lässt die gestrichelte Diagonale weg, zieht die
  // Hilfslinien fast gleichzeitig und streicht die Wartezeiten; jede einzelne Bewegung bleibt fast so ruhig wie heute,
  // Prägen, Gleiten und Eintrag folgen weiter nacheinander. „platz“ zeichnet gleich am endgültigen Ort, ohne Gleiten.
  var TAKTE = {
    heute: { g: [200, 130, 420], out: [720, 700], dot: 1400, arc: [1500, 850], dia: [2250, 300], lot: [2400, 2480, 420], in1: [2800, 650], in2: [3000, 500],
      press: [3600, 900], slide: [4800, 1300], done: 6900, ramp: 3200 },
    kurz: { g: [0, 60, 380], out: [280, 560], dot: 800, arc: [860, 640], dia: null, lot: [1400, 1440, 360], in1: [1700, 560], in2: [1820, 440],
      press: [2300, 800], slide: [3200, 1200], done: 5000, ramp: 2100 },
    platz: { g: [0, 60, 380], out: [280, 560], dot: 800, arc: [860, 640], dia: null, lot: [1400, 1440, 360], in1: [1700, 560], in2: [1820, 440],
      press: [2300, 800], slide: [3150, 0], done: 3900, ramp: 2100 }
  };
  var TAKT = 'kurz';
  var ST, PRESS, PRESS_DUR, SLIDE, SLIDE_DUR, REVEAL, DONE, RAMP, GLEITEN;
  function takt() {
    ST = TAKTE[window.LEOTIO_TAKT] || TAKTE[TAKT];
    PRESS = ST.press[0]; PRESS_DUR = ST.press[1]; SLIDE = ST.slide[0]; GLEITEN = ST.slide[1] > 0; SLIDE_DUR = ST.slide[1] || 1;
    REVEAL = SLIDE + 0.55 * SLIDE_DUR; DONE = ST.done; RAMP = ST.ramp;
  }
  takt();
  // Gleiten: cubic-bezier(.45, 0, .15, 1)
  function glide(x) {
    function c(a, b, t) { return 3 * a * t * (1 - t) * (1 - t) + 3 * b * t * t * (1 - t) + t * t * t; }
    var lo = 0, hi = 1, t = x;
    for (var i = 0; i < 20; i++) { if (c(.45, .15, t) < x) lo = t; else hi = t; t = (lo + hi) / 2; }
    return c(0, 1, t);
  }
  var iS = -1e9, playing = false, revealed = true;
  // Leotio Studios (assets/farbwurf.js): Das Zeichen gleitet in die Fenstermitte (Übergang von der Startseite),
  // und die Prägung lässt sich ausblenden, sobald das farbige Blatt in den Kopf wandert.
  var PM = 1, FL = null, tot = false, going = false, gS = 0, gD = 1, gOff = [0, 0], gCb = null;
  function clamp(v) { return Math.max(0, Math.min(1, v)); }
  function play() {
    try { sessionStorage.setItem('leotio-intro', '1'); } catch (e) {}
    if (reduce) { finish(); return; }
    takt(); root.classList.add('intro'); revealed = false; playing = true; iS = performance.now(); center(); pencil(); kick();
  }
  function center() {
    if (!box) return;
    if (!GLEITEN) { off = [0, 0]; return; }
    off = [document.documentElement.clientWidth / 2 - (box.x + box.s / 2), window.scrollY + window.innerHeight / 2 - (box.y + box.s / 2)];
  }
  function reveal() { if (!revealed) { revealed = true; root.classList.remove('intro'); } }
  // Neu abspielen: Erst geht das Alte. Der Eintrag blendet aus, die Prägung hebt sich aus dem Papier, das Licht nimmt sich zurück.
  // Nach einem kurzen Innehalten auf dem leeren Bogen beginnt der Bleistift.
  var leaving = false, lS = 0, lt = 0, LEAVE = 550, LEAVE_GAP = 200;
  function again() {
    if (leaving || playing) return;
    if (reduce) { finish(); return; }
    leaving = true; lS = performance.now(); revealed = false; root.classList.add('intro', 'abgang'); kick();
    lt = setTimeout(function () { leaving = false; root.classList.remove('abgang'); play(); }, LEAVE + LEAVE_GAP);
  }
  function finish() { clearTimeout(lt); leaving = false; root.classList.remove('abgang'); playing = false; iS = -1e9; anims.forEach(function (a) { a.finish(); }); reveal(); kick(); }

  // ---------- Licht ----------
  var tx = null, ty = null, lx = 0, ly = 0, night = darkQ.matches ? 1 : 0, raf = 0, first = true;
  // Licht nach Tageszeit: Es steht bei Sonnenaufgang schräg oben links (wie bisher), mittags über dem Zeichen und
  // bei Sonnenuntergang schräg oben rechts. Sonnenstand für Düsseldorf (51,2° N, 6,8° O) aus Datum und Weltzeit,
  // ohne Zeitgleichung; nachts ruht es wieder links. Zum Ansehen: ?licht=0 (Aufgang) bis ?licht=1 (Untergang).
  function sun() {
    if (typeof window.LEOTIO_LICHT === 'number') return clamp(window.LEOTIO_LICHT);
    var m = /[?&]licht=([\d.]+)/.exec(location.search); if (m) return clamp(parseFloat(m[1]) || 0);
    var d = new Date(), day = (Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()) - Date.UTC(d.getUTCFullYear(), 0, 0)) / 864e5;
    var dec = -23.44 * Math.cos(2 * Math.PI * (day + 10) / 365) * Math.PI / 180, lat = 51.2 * Math.PI / 180;
    var half = Math.acos(clamp2(-Math.tan(lat) * Math.tan(dec))) * 12 / Math.PI;   // halbe Tageslänge in Stunden
    var t = (d.getUTCHours() + d.getUTCMinutes() / 60 - (12 - 6.8 / 15 - half)) / (2 * half);
    return t < 0 || t > 1 ? 0 : t;
  }
  // Tiefe der Prägung nach Tageszeit: Steht das Licht seitlich (morgens, abends, nachts), wirft die Prägung längere Schatten
  // und wirkt tiefer. Die Tiefe gleicht das aus: 0,35 bei seitlichem Licht, 0,5 am Mittag (1 = Stand vor dem 10.11.2026).
  // Zum Vergleichen fest: ?tiefe=0.67 (10.11.) oder ?tiefe=1.
  var TIEFE = (function () { var m = /[?&]tiefe=([\d.]+)/.exec(location.search); return m ? Math.max(.2, Math.min(1.5, parseFloat(m[1]) || 1)) : 0; })();
  function tiefe() { return window.LEOTIO_TIEFE || TIEFE || .35 + .15 * Math.sin(Math.PI * sun()); }
  function clamp2(v) { return Math.max(-1, Math.min(1, v)); }
  function rest() {
    var t = sun(), up = Math.sin(Math.PI * t);
    if (sheet) return [box.x + t * document.documentElement.clientWidth * .6, box.y];
    return [box.x + cur[0] + (-0.36 + 1.72 * t) * box.s, box.y + cur[1] - (0.26 + 0.16 * up) * box.s];
  }
  function kick() { if (!raf) raf = requestAnimationFrame(frame); }
  function frame(now) {
    raf = 0; if (!box || tot) return;
    var e = playing ? now - iS : DONE + 1, more = false, I = 1, Pp = 1, kp;
    if (playing) {
      if (e >= REVEAL) reveal();
      if (e >= DONE) playing = false; else more = true;
      I = Math.min(1, .25 + e / RAMP);
      kp = clamp((e - PRESS) / PRESS_DUR); Pp = kp * kp * (3 - 2 * kp);
    }
    if (leaving) { kp = clamp((now - lS) / LEAVE); kp = kp * kp * (3 - 2 * kp); Pp = 1 - kp; I = 1 - .75 * kp; more = true; }
    var sp = playing ? glide(clamp((e - SLIDE) / SLIDE_DUR)) : 1;
    cur = [off[0] * (1 - sp), off[1] * (1 - sp)];
    if (gCb || going || gOff[0] || gOff[1]) {
      var gt = going ? glide(clamp((now - gS) / gD)) : 1; cur = [gOff[0] * gt, gOff[1] * gt];
      if (going) { if (now - gS >= gD) { going = false; var cb = gCb; gCb = null; if (cb) setTimeout(cb, 0); } else more = true; }
    }
    var r = rest(), ax = r[0], ay = r[1];
    if (!playing && tx !== null) { ax = tx; ay = ty; }
    if (first) { first = false; lx = ax; ly = ay;
      var ls = window.LeotioLichtStart;   // Studios: Das Licht steht zuerst dort, wo es auf der Startseite stand
      if (ls) { window.LeotioLichtStart = null; lx = tx = ls[0] + window.scrollX; ly = ty = ls[1] + window.scrollY; } }
    var f = reduce || (playing && e < SLIDE + SLIDE_DUR) ? 1 : .12; lx += (ax - lx) * f; ly += (ay - ly) * f;
    var nt = darkQ.matches ? 1 : 0; night += (nt - night) * (reduce ? 1 : .08);
    if (Math.abs(ax - lx) + Math.abs(ay - ly) > .3 || Math.abs(nt - night) > .002) more = true;
    var vw = window.innerWidth * dpr, vh = window.innerHeight * dpr;
    if (FL && box) { var fm = box.s * .12;   // Flug: Zeichen verschoben und verkleinert (Bezug: linke obere Ecke)
      gl.uniform4f(U.uTex, (box.x + cur[0] + FL[0] - fm * FL[2]) * dpr, H - (box.y + cur[1] + FL[1] + (box.s + fm) * FL[2]) * dpr, texRect[2] * FL[2], texRect[3] * FL[2]);
    } else gl.uniform4f(U.uTex, texRect[0] + cur[0] * dpr, texRect[1] - cur[1] * dpr, texRect[2], texRect[3]);
    gl.uniform2f(U.uVp, vw, vh);
    gl.uniform2f(U.uOff, sheet ? 0 : -cur[0] * dpr, sheet ? -Math.round(window.scrollY * dpr) : cur[1] * dpr);   // Faser gleitet mit dem Zeichen
    if (sheet) gl.uniform2f(U.uAmb, .9, .3); else gl.uniform2f(U.uAmb, .74, .16);
    gl.uniform3f(U.uL, lx * dpr, H - ly * dpr, Math.max(Math.min(vw, vh) * .42, Math.max(vw, vh) * .3));
    gl.uniform1f(U.uI, I); gl.uniform1f(U.uNight, night); gl.uniform1f(U.uDpr, dpr); gl.uniform1f(U.uP, Pp * tiefe() * PM);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (more) kick();
  }
  function pt(ev) { tx = sheet ? ev.clientX : ev.pageX; ty = sheet ? ev.clientY : ev.pageY; kick(); }
  if (sheet) window.addEventListener('scroll', kick, { passive: true });
  // Bei „Bewegung reduzieren“ steht das Licht still
  if (!reduce) {
    window.addEventListener('pointermove', pt, { passive: true });
    window.addEventListener('pointerdown', pt, { passive: true });
  }
  document.addEventListener('mouseleave', function () { tx = ty = null; kick(); });
  if (darkQ.addEventListener) darkQ.addEventListener('change', kick);

  // Überspringen und erneut abspielen
  // Ein Link (außer dem kleinen Logo) öffnet sich auch während des Auftakts sofort
  document.addEventListener('click', function (ev) {
    if (!playing && !leaving) return;
    var a = ev.target.closest && ev.target.closest('a[href]');
    finish();
    if (!a || a.classList.contains('home-link')) { ev.preventDefault(); ev.stopPropagation(); }
  }, true);
  document.addEventListener('keydown', function () { if (playing || leaving) finish(); });
  if (!reduce && !sheet && !root.classList.contains('fw')) {
    var home = document.querySelector('.top .home-link');
    if (home) home.addEventListener('click', function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || playing || leaving) return;
      e.preventDefault(); window.scrollTo(0, 0); again();
    });
  }

  // Handy: Die Adressleiste ändert beim Laden und Scrollen nur die Fensterhöhe. Während des Auftakts nichts neu
  // aufbauen, sonst beginnt der Bleistift von vorn, während Prägen und Gleiten weiterlaufen.
  // Ändert sich die Breite (Drehen), Zeichnung neu aufbauen und auf den laufenden Takt setzen.
  var rt, lastW = window.innerWidth;
  window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () {
    var wChanged = window.innerWidth !== lastW; lastW = window.innerWidth;
    if (playing && !wChanged) { kick(); return; }
    build();
    if (playing) { center(); pencil(); var el = performance.now() - iS; anims.forEach(function (a) { a.currentTime = el; }); }
    kick();
  }, 150); });
  window.LeotioPapier = {
    box: function () { return box && !sheet ? { x: box.x + cur[0], y: box.y + cur[1], s: box.s } : null; },
    praegung: function (v) { PM = v; kick(); },
    flug: function (dx, dy, sc) { FL = dx || dy || sc !== 1 ? [dx, dy, sc] : null; kick(); },
    mitte: function (dur, cb) {
      if (!box || sheet) { if (cb) cb(); return; }
      if (playing || leaving) finish();
      gOff = [document.documentElement.clientWidth / 2 - (box.x + box.s / 2), window.scrollY + window.innerHeight / 2 - (box.y + box.s / 2)];
      going = true; gS = performance.now(); gD = Math.max(1, dur); gCb = cb || null; kick();
    },
    zurueck: function () { going = false; gCb = null; gOff = [0, 0]; kick(); },
    licht: function () { return [lx - window.scrollX, ly - window.scrollY]; },
    blende: function (v) { cv.style.opacity = v; },
    aus: function () { tot = true; cv.style.display = 'none'; },
    neu: function () { build(); kick(); }
  };
  var started = false;
  function go() {
    if (started) return; started = true;
    build();
    if (sheet) { finish(); return; }
    if ((root.classList.contains('intro') || location.hash === '#intro') && !reduce) play(); else finish();
  }
  // Studios: sofort zeichnen, damit beim Wechsel von der Startseite kein leeres Bild steht (die Bühne hängt nicht an der Schrift)
  if (root.classList.contains('fw')) { go(); if (box) frame(performance.now()); }
  else if (document.fonts && document.fonts.ready) document.fonts.ready.then(go, go);
  setTimeout(go, 1500);
});
