/* Leotio Studios – Farbwurf v6 · 06.12.2026
   Studios-Seite: Die fünf Farben fallen im gleichmäßigen Takt auf das geprägte Zeichen, Falz und Rahmen öffnen sich als
   saubere Bahn, das farbige Zeichen wandert verkleinert in den Kopf, das Papier weicht dem hellen Farbgrund, die Seite
   erscheint. Der Film läuft schon, während das Zeichen von seinem Platz auf der Startseite in die Mitte fährt, und noch,
   während es nach oben links fährt.
   Film (assets/studios/farbwurf-pack.mp4, 1440x720, 60 Bilder/s, ohne Ton): links Farbe (vormultipliziert), rechts
   Deckkraft; ein WebGL-Canvas legt ihn deckend über das echte Zeichen. Ton (farbwurf-ton.m4a) nur auf Wunsch: Dann
   richtet sich das Tempo des Films nach den Schlägen der Musik.
   Erster Besuch: ganzer Film. Danach Kurzfassung (etwa 2 s). Klick oder Taste überspringt. Klick auf das Logo im Kopf
   spielt den ganzen Film erneut. „Bewegung reduzieren“: ohne. */
(function (main) { var me = document.currentScript; function go() { main(me); } if (document.body) go(); else document.addEventListener('DOMContentLoaded', go); })(function (me) {
  var root = document.documentElement, KEY = 'leotio-studios-film', VON = 'leotio-zu-studios';
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var base = me ? me.src.replace(/farbwurf\.js.*$/, 'studios/') : 'assets/studios/';

  // ---------- Startseite: Klick auf „Studios“ ----------
  if (!root.classList.contains('fw')) {
    var warm = false;   // Film schon holen, sobald jemand auf „Studios“ zeigt: Dann beginnt er nach dem Wechsel ohne Wartezeit
    function waerme(ev) {
      if (warm || reduce || !(ev.target.closest && ev.target.closest('a[data-zu-studios]'))) return;
      warm = true; try { fetch(base + 'farbwurf-pack.mp4', { credentials: 'same-origin' }).catch(function () {}); } catch (e) {}
    }
    document.addEventListener('pointerover', waerme, { passive: true }); document.addEventListener('touchstart', waerme, { passive: true }); document.addEventListener('focusin', waerme);
    document.addEventListener('click', function (ev) {
      var a = ev.target.closest && ev.target.closest('a[data-zu-studios]');
      if (!a || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || reduce) return;
      var P = window.LeotioPapier, b = P && P.box();
      if (!b) return;
      ev.preventDefault();
      function merk() { try { sessionStorage.setItem(VON, JSON.stringify({ t: Date.now(), x: b.x - window.scrollX, y: b.y - window.scrollY, s: b.s, l: P.licht ? P.licht() : null })); } catch (e) {} }
      merk(); waerme(ev);
      root.classList.add('zu-studios');
      setTimeout(function () { merk(); location.href = a.href; }, 220);   // Stand des Lichts im Augenblick des Wechsels
    });
    window.addEventListener('pageshow', function (ev) { if (ev.persisted) root.classList.remove('zu-studios'); });
    return;
  }

  // ---------- Studios-Seite ----------
  var buehne = document.querySelector('.fw-buehne'), platz = document.querySelector('.fw-platz');
  var modus = root.classList.contains('fw-voll') ? 'voll' : root.classList.contains('fw-kurz') ? 'kurz' : 'aus';
  // Klick auf das Logo im Kopf: der ganze Film noch einmal (die Seite lädt dafür neu und beginnt im Modus „voll“)
  var logo = document.querySelector('.slogo');
  if (logo && !reduce) logo.addEventListener('click', function (ev) {
    if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || !root.classList.contains('fw-fertig')) return;
    ev.preventDefault();
    try { sessionStorage.setItem('leotio-studios-nochmal', '1'); } catch (e) {}
    root.classList.add('fw-geht'); root.classList.remove('fw-inhalt');
    setTimeout(function () { window.scrollTo(0, 0); location.reload(); }, 240);
  });
  function sofort() { if (buehne) buehne.remove(); root.classList.add('fw-inhalt', 'fw-fertig'); }
  if (modus === 'aus' || !buehne || !platz) { sofort(); return; }
  var z = buehne.querySelector('.zeichen');
  var de = (root.lang || '').indexOf('de') === 0;
  var T = de ? { an: 'Ton an', aus: 'Ton aus', weiter: 'Überspringen' } : { an: 'Sound on', aus: 'Sound off', weiter: 'Skip' };
  function el(tag, cls) { var e = document.createElement(tag); e.className = cls; return e; }
  var film = el('div', 'fw-film'), blatt = el('div', 'fw-blatt');
  var end = new Image(); end.alt = ''; end.decoding = 'async'; end.src = base + 'farbwurf-end-a.webp'; blatt.appendChild(end);
  film.setAttribute('aria-hidden', 'true'); blatt.setAttribute('aria-hidden', 'true');
  document.body.appendChild(film); document.body.appendChild(blatt);

  // Von der Startseite: Dort stand das Zeichen an anderer Stelle. Es beginnt hier genau dort und fährt in die Mitte.
  var von = null;
  try { von = JSON.parse(sessionStorage.getItem(VON) || 'null'); sessionStorage.removeItem(VON); } catch (e) {}
  if (!von || !(Date.now() - von.t < 8000) || !von.s) von = null;
  if (von && von.l && von.l.length === 2) window.LeotioLichtStart = von.l;
  function startPose(b) { return von ? [von.x - (b.x - window.scrollX), von.y - (b.y - window.scrollY), von.s / b.s] : [0, 0, 1]; }
  window.LeotioFlugStart = function (b) { if (!gleitet && !flieg) { pose = startPose(b); setz(pose); } return pose.slice(); };

  // Lage: Film und Endbild liegen auf dem Zeichen der Bühne; pose = Verschiebung und Maßstab (Bezug linke obere Ecke)
  var pose = [0, 0, 1], spaeter = null, gleit = null, gleitet = false, laeuft = false, flieg = null, fertigAb = 0, raf = 0, zu = false;
  function place() {
    var r = z.getBoundingClientRect(), x = r.left + window.scrollX, y = r.top + window.scrollY;
    [film, blatt].forEach(function (e) { e.style.left = x + 'px'; e.style.top = y + 'px'; e.style.width = r.width + 'px'; e.style.height = r.height + 'px'; });
    return { x: x, y: y, s: r.width };
  }
  function setz(v) { var s = 'translate(' + v[0] + 'px,' + v[1] + 'px) scale(' + v[2] + ')'; film.style.transform = s; blatt.style.transform = s; }
  // Die Prägung zeichnet erst im nächsten Bild: Film und Endbild folgen deshalb ein Bild später, so bleiben beide deckungsgleich.
  function stell(v, praeg) {
    pose = v; var P = window.LeotioPapier;
    if (P && P.flug) { P.flug(v[0], v[1], v[2]); if (praeg != null) P.praegung(praeg); spaeter = v; } else setz(v);
  }
  function weich(k) { return k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; }
  function takt(now) {
    raf = 0; if (zu) return;
    if (spaeter) { setz(spaeter); spaeter = null; }
    if (fertigAb) { if (++fertigAb > 2) { fertig(); return; } }
    if (gleit && !flieg) {
      var g = Math.min(1, (now - gleit.t0) / gleit.d), q = 1 - weich(g);
      stell([gleit.von[0] * q, gleit.von[1] * q, 1 + (gleit.von[2] - 1) * q]);
      if (g >= 1) gleit = null;
    }
    if (video && !flieg) { tonTakt(); if (video.currentTime >= FLUG_AB) flug(false); }
    if (flieg && !fertigAb) {
      var k = flieg.film ? (video.currentTime - FLUG_AB) / (FERTIG - FLUG_AB) : (now - flieg.t0) / flieg.d;
      if (flieg.film) { tonTakt(); if (now - flieg.t0 > 3500 || video.ended) k = 1; }
      k = Math.min(1, Math.max(0, k)); var e = weich(k), a = flieg.von, b = flieg.nach;
      stell([a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e, a[2] + (b[2] - a[2]) * e], flieg.p0 * (1 - Math.min(1, e * 1.6)));
      var Pb = window.LeotioPapier; if (Pb && Pb.blende) Pb.blende(1 - weich(Math.min(1, k / .8)));
      if (!flieg.inhalt && k >= .8) { flieg.inhalt = true; root.classList.add('fw-inhalt'); }
      if (k >= 1) fertigAb = 1;
    }
    raf = requestAnimationFrame(takt);
  }
  function lauf() { if (!raf && !zu) raf = requestAnimationFrame(takt); }
  window.addEventListener('resize', function () { if (!flieg) place(); });
  document.addEventListener('DOMContentLoaded', place); window.addEventListener('load', place);
  place();

  var video = null, audio = null, knoepfe = null, wd = 0;
  function fertig() {
    if (zu) return; zu = true;
    root.classList.add('fw-inhalt', 'fw-fertig');
    setTimeout(function () { var P = window.LeotioPapier; if (P && P.aus) P.aus(); }, 1200);   // der Farbgrund steht, das Papier ruht
    if (video) { try { video.pause(); } catch (e) {} }
    film.remove(); blatt.remove(); if (knoepfe) knoepfe.remove();
    document.removeEventListener('click', klick, true); document.removeEventListener('keydown', taste, true);
    try { localStorage.setItem(KEY, '1'); } catch (e) {}
  }
  // Flug in den Kopf. Im Film: Fortschritt nach der Filmzeit (der Falz reißt währenddessen auf). Sonst nach der Uhr.
  function flug(schnell, ohneFilm) {
    if (flieg) return; clearTimeout(wd);
    if (knoepfe) knoepfe.classList.add('weg');
    var b0 = place(), b = platz.getBoundingClientRect();
    var nach = [b.left + window.scrollX - b0.x, b.top + window.scrollY - b0.y, b.width / b0.s];
    var imFilm = !schnell && !ohneFilm && video && laeuft && film.style.display !== 'none';
    if (!imFilm) {   // Endbild statt Film: kurz einblenden, dann fliegen
      blatt.classList.add('da');
      if (audio) { try { audio.pause(); } catch (e) {} }
      setTimeout(function () { if (video) { try { video.pause(); } catch (e) {} } film.style.display = 'none'; }, 200);
    }
    root.classList.add('fw-flug');   // ab jetzt liegt der Farbgrund unter dem Papier, das im Flug ausblendet
    flieg = { film: imFilm, t0: performance.now() + (imFilm ? 0 : schnell ? 120 : 0), d: schnell ? 480 : 800, von: pose.slice(), nach: nach, p0: 1, inhalt: false };
    gleit = null; lauf();
  }
  function kurz() {
    if (flieg) return; clearTimeout(wd);
    laeuft = false; if (video) { try { video.pause(); } catch (e) {} film.style.display = 'none'; }
    if (knoepfe) knoepfe.classList.add('weg');
    place(); blatt.classList.add('langsam', 'da');
    wd = setTimeout(function () { flug(false, true); }, 950);
  }
  function klick(ev) {
    if (ev.target.closest && ev.target.closest('.fw-ton')) return;
    ev.preventDefault(); ev.stopPropagation(); flug(true);
  }
  function taste(ev) { if (ev.metaKey || ev.ctrlKey || ev.altKey || ev.key === 'Tab') return; flug(true); }
  document.addEventListener('click', klick, true); document.addEventListener('keydown', taste, true);

  function gleitLos() { if (!von || flieg) return; gleitet = true; var b = place(); gleit = { t0: performance.now(), d: 800, von: startPose(b) }; pose = gleit.von; setz(pose); lauf(); }

  if (modus === 'kurz') { gleit = null; setTimeout(function () { if (von) { gleitLos(); setTimeout(kurz, 500); } else kurz(); }, von ? 60 : 450); return; }

  // Film: Zeiten in Sekunden der Filmdatei (film9.py): Würfe ab 0,1 s alle 0,5 s, Bahn 2,65–3,4 s, Ende 3,75 s
  var FLUG_AB = 2.95, FERTIG = 3.7;
  // Ton: Schläge der Musik (a) und zugehörige Stellen im Film (v); dazwischen weich und monoton
  var TA = [0, 1.22, 2.23, 3.89, 4.89, 6.58, 7.47, 9.3, 10.6], TV = [0, .2, .7, 1.2, 1.7, 2.2, 2.65, 3.4, 3.75];
  var TM = (function () {   // Steigungen nach Fritsch-Carlson
    var n = TA.length, d = [], m = [], i;
    for (i = 0; i < n - 1; i++) d[i] = (TV[i + 1] - TV[i]) / (TA[i + 1] - TA[i]);
    m[0] = d[0]; m[n - 1] = d[n - 2];
    for (i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]);
    return m;
  })();
  function filmZu(a, abl) {
    var i = 0; while (i < TA.length - 2 && a > TA[i + 1]) i++;
    var h = TA[i + 1] - TA[i], t = Math.min(1, Math.max(0, (a - TA[i]) / h)), t2 = t * t, t3 = t2 * t;
    if (abl) return ((6 * t2 - 6 * t) * TV[i] + (3 * t2 - 4 * t + 1) * h * TM[i] + (-6 * t2 + 6 * t) * TV[i + 1] + (3 * t2 - 2 * t) * h * TM[i + 1]) / h;
    return (2 * t3 - 3 * t2 + 1) * TV[i] + (t3 - 2 * t2 + t) * h * TM[i] + (-2 * t3 + 3 * t2) * TV[i + 1] + (t3 - t2) * h * TM[i + 1];
  }
  function tonZu(v) { var lo = 0, hi = TA[TA.length - 1], i, mi; for (i = 0; i < 24; i++) { mi = (lo + hi) / 2; if (filmZu(mi) < v) lo = mi; else hi = mi; } return lo; }
  function tonTakt() {   // mit Ton folgt der Film der Musik: Tempo = Steigung der Kurve, kleine Abweichungen werden nachgeführt
    if (!audio || audio.paused || !video) return;
    var a = audio.currentTime, soll = filmZu(a), f = soll - video.currentTime;
    if (Math.abs(f) > .5) { try { video.currentTime = soll; } catch (e) {} f = 0; }
    try { video.playbackRate = Math.min(4, Math.max(.07, filmZu(a, true) + 2.5 * f)); } catch (e) {}
  }

  var cv = document.createElement('canvas'), gl = null;
  try { gl = cv.getContext('webgl', { premultipliedAlpha: true, alpha: true, antialias: false }); } catch (e) {}
  if (!gl) { gleit = null; setTimeout(kurz, 300); return; }
  (function () {
    function sh(t, q) { var o = gl.createShader(t); gl.shaderSource(o, q); gl.compileShader(o); return o; }
    var pr = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, 'attribute vec2 p;varying vec2 u;void main(){u=p*.5+.5;gl_Position=vec4(p,0.,1.);}'));
    gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, 'precision mediump float;varying vec2 u;uniform sampler2D t;void main(){vec2 q=vec2(u.x*.5,1.-u.y);' +
      'float a=texture2D(t,q+vec2(.5,0.)).r;gl_FragColor=vec4(min(texture2D(t,q).rgb,vec3(a)),a);}'));
    gl.bindAttribLocation(pr, 0, 'p'); gl.linkProgram(pr); gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  })();
  function mal() {
    if (zu || !video || film.style.display === 'none') return;
    var d = Math.min(2, window.devicePixelRatio || 1), n = Math.max(2, Math.round(film.offsetWidth * d));
    if (cv.width !== n) { cv.width = cv.height = n; gl.viewport(0, 0, n, n); }
    if (video.readyState >= 2) {
      try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, video); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } catch (e) { kurz(); return; }
    }
    if (video.requestVideoFrameCallback) video.requestVideoFrameCallback(mal); else requestAnimationFrame(mal);
  }
  video = document.createElement('video');
  video.muted = true; video.playsInline = true; video.setAttribute('playsinline', ''); video.setAttribute('muted', ''); video.preload = 'auto';
  video.src = base + 'farbwurf-pack.mp4';
  film.appendChild(cv); film.appendChild(video);
  knoepfe = el('div', 'fw-knoepfe');
  var ton = el('button', 'fw-ton'); ton.type = 'button'; ton.textContent = T.an; ton.setAttribute('aria-pressed', 'false');
  var weiter = el('button', 'fw-weiter'); weiter.type = 'button'; weiter.textContent = T.weiter;
  knoepfe.appendChild(ton); knoepfe.appendChild(weiter); document.body.appendChild(knoepfe);
  ton.addEventListener('click', function () {
    var an = !audio || audio.paused;
    if (an) {
      if (!audio) { audio = new Audio(base + 'farbwurf-ton.m4a'); audio.preload = 'auto'; }
      try { audio.currentTime = tonZu(video.currentTime); } catch (e) {}
      var p = audio.play(); if (p && p.catch) p.catch(function () {});
    } else { audio.pause(); video.playbackRate = 1; }
    ton.textContent = an ? T.aus : T.an; ton.setAttribute('aria-pressed', String(an));
  });
  video.addEventListener('ended', function () { if (!flieg) flug(false, true); });
  video.addEventListener('error', function () { gleit = null; kurz(); });
  function los() {
    if (flieg) return;
    if (von) gleitLos(); else place();
    var p; try { p = video.play(); } catch (e) { kurz(); return; }
    laeuft = true; mal(); lauf();
    if (p && p.catch) p.catch(function () { if (!flieg) kurz(); });
    wd = setTimeout(function () { if (video && video.currentTime < .1 && !flieg) kurz(); }, 5000);
  }
  setTimeout(los, von ? 30 : 450);
});
