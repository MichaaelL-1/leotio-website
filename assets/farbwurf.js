/* Leotio Studios – Farbwurf v3 · 05.12.2026
   Studios-Seite: Das geprägte Zeichen steht in der Fenstermitte (wie am Ende des Auftakts der Startseite), der Film wirft
   die fünf Farben darauf, der Falz wird frei, das farbige Blatt wandert verkleinert in den Kopf, die Seite erscheint.
   Erster Besuch: ganzer Film (stumm, mit Ton-Knopf). Danach Kurzfassung (etwa 2 s). Klick oder Taste überspringt.
   „Bewegung reduzieren“: ohne Animation. Der Film trägt links die Farbe (vormultipliziert), rechts die Deckkraft (1440x720, 300/7 Bilder je s: bei 1,4-fachem Tempo genau 60): ein WebGL-Canvas legt die Farbe
   deckend über das echte geprägte Zeichen, am Ende gibt sie Falz und Rahmen wieder frei. Stumm läuft er 1,4-fach.
   Startseite: Der Link „Studios“ lässt das Zeichen erst in die Mitte gleiten, dann öffnet sich die Studios-Seite nahtlos. */
(function () {
  var root = document.documentElement, KEY = 'leotio-studios-film', VON = 'leotio-zu-studios';
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var me = document.currentScript, base = me ? me.src.replace(/farbwurf\.js.*$/, 'studios/') : 'assets/studios/';

  // ---------- Startseite: Übergang ----------
  if (!root.classList.contains('fw')) {
    document.addEventListener('click', function (ev) {
      var a = ev.target.closest && ev.target.closest('a[data-zu-studios]');
      if (!a || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || reduce) return;
      var P = window.LeotioPapier;
      if (!P || !P.box()) return;
      ev.preventDefault();
      try { sessionStorage.setItem(VON, String(Date.now())); } catch (e) {}
      var l = document.createElement('link'); l.rel = 'preload'; l.as = 'video';
      l.href = base + 'farbwurf-pack.mp4'; document.head.appendChild(l);
      root.classList.add('zu-studios'); window.scrollTo({ top: 0, behavior: 'smooth' });
      P.mitte(750, function () { location.href = a.href; });
    });
    window.addEventListener('pageshow', function (ev) {
      if (ev.persisted) { root.classList.remove('zu-studios'); if (window.LeotioPapier) window.LeotioPapier.zurueck(); }
    });
    return;
  }

  // ---------- Studios-Seite ----------
  var buehne = document.querySelector('.fw-buehne'), platz = document.querySelector('.fw-platz');
  var modus = root.classList.contains('fw-voll') ? 'voll' : root.classList.contains('fw-kurz') ? 'kurz' : 'aus';
  function sofort() { if (buehne) buehne.remove(); root.classList.add('fw-inhalt', 'fw-fertig'); }
  if (modus === 'aus' || !buehne || !platz || !document.body.animate) { sofort(); return; }
  var z = buehne.querySelector('.zeichen');
  var de = (root.lang || '').indexOf('de') === 0;
  var T = de ? { an: 'Ton an', aus: 'Ton aus', weiter: 'Überspringen' } : { an: 'Sound on', aus: 'Sound off', weiter: 'Skip' };
  function el(tag, cls) { var e = document.createElement(tag); e.className = cls; return e; }
  var film = el('div', 'fw-film'), blatt = el('div', 'fw-blatt');
  var end = new Image(); end.alt = ''; end.decoding = 'async'; end.src = base + 'farbwurf-end-a.webp'; blatt.appendChild(end);
  film.setAttribute('aria-hidden', 'true'); blatt.setAttribute('aria-hidden', 'true');
  document.body.appendChild(film); document.body.appendChild(blatt);
  function place() {
    var r = z.getBoundingClientRect();
    [film, blatt].forEach(function (e) {
      e.style.left = (r.left + window.scrollX) + 'px'; e.style.top = (r.top + window.scrollY) + 'px';
      e.style.width = r.width + 'px'; e.style.height = r.height + 'px';
    });
  }
  place(); window.addEventListener('resize', function () { if (!fliegt) place(); });
  // papier.js setzt die Größe des Zeichens erst beim Start (Klasse .papier): danach neu ausrichten
  document.addEventListener('DOMContentLoaded', place); window.addEventListener('load', place);
  var fliegt = false, video = null, knoepfe = null, wd = 0;
  function fertig() {
    root.classList.add('fw-inhalt', 'fw-fertig');
    film.remove(); blatt.remove(); if (knoepfe) knoepfe.remove();
    document.removeEventListener('click', klick, true); document.removeEventListener('keydown', taste, true);
    try { localStorage.setItem(KEY, '1'); } catch (e) {}
  }
  // Flug: Farbblatt und geprägtes Zeichen wandern gemeinsam verkleinert in den Kopf; die Prägung läuft dabei aus.
  function flug(schnell) {
    if (fliegt) return; fliegt = true; clearTimeout(wd);
    var amEnde = video && video.currentTime >= ENDE - .05;
    if (knoepfe) knoepfe.classList.add('weg');
    if (amEnde) blatt.classList.add('gleich');
    blatt.classList.add('da');
    setTimeout(function () {
      if (video) { try { video.pause(); } catch (e) {} }
      film.style.display = 'none';
      var a = blatt.getBoundingClientRect(), b = platz.getBoundingClientRect(), dauer = schnell ? 480 : 800;
      var dx = b.left - a.left, dy = b.top - a.top, ds = b.width / a.width - 1, P = window.LeotioPapier, t0 = performance.now(), alt = null, inhalt = false;
      function setz(v) { blatt.style.transform = 'translate(' + v[0] + 'px,' + v[1] + 'px) scale(' + v[2] + ')'; }
      (function f(n) {   // ein Takt für beide: die Prägung zeichnet erst im nächsten Bild, das Blatt folgt deshalb ein Bild später
        var k = Math.min(1, Math.max(0, (n - t0) / dauer)), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
        var v = [dx * e, dy * e, 1 + ds * e], mit = P && P.flug;
        if (mit) { P.flug(v[0], v[1], v[2]); P.praegung(1 - Math.min(1, e * 1.6)); if (alt) setz(alt); } else { setz(v); if (P) P.praegung(0); }
        alt = v;
        if (!inhalt && k >= .68) { inhalt = true; root.classList.add('fw-inhalt'); }
        if (k < 1) requestAnimationFrame(f); else requestAnimationFrame(function () { setz(v); requestAnimationFrame(fertig); });
      })(t0);
    }, amEnde ? 60 : 220);
  }
  function kurz() {
    if (fliegt) return; clearTimeout(wd);
    if (video) { try { video.pause(); } catch (e) {} film.style.display = 'none'; video = null; }
    if (knoepfe) knoepfe.classList.add('weg');
    place(); blatt.classList.add('langsam', 'da');
    wd = setTimeout(function () { flug(false); }, 950);
  }
  function klick(ev) {
    if (ev.target.closest && ev.target.closest('.fw-ton')) return;
    ev.preventDefault(); ev.stopPropagation(); flug(true);
  }
  function taste(ev) { if (ev.metaKey || ev.ctrlKey || ev.altKey || ev.key === 'Tab') return; flug(true); }
  document.addEventListener('click', klick, true); document.addEventListener('keydown', taste, true);

  var vonStart = false;
  try { var t = +sessionStorage.getItem(VON); vonStart = t && Date.now() - t < 8000; sessionStorage.removeItem(VON); } catch (e) {}

  if (modus === 'kurz') { setTimeout(kurz, vonStart ? 100 : 450); return; }

  // Film: links Farbe, rechts Deckkraft. Ohne WebGL gibt es die Kurzfassung.
  var cv = document.createElement('canvas'), gl = null, tex, TEMPO = 1.4, AB = .9, ENDE = 9.35;
  try { gl = cv.getContext('webgl', { premultipliedAlpha: true, alpha: true, antialias: false }); } catch (e) {}
  if (!gl) { setTimeout(kurz, 300); return; }
  (function () {
    function sh(t, q) { var o = gl.createShader(t); gl.shaderSource(o, q); gl.compileShader(o); return o; }
    var pr = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, 'attribute vec2 p;varying vec2 u;void main(){u=p*.5+.5;gl_Position=vec4(p,0.,1.);}'));
    gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, 'precision mediump float;varying vec2 u;uniform sampler2D t;void main(){vec2 q=vec2(u.x*.5,1.-u.y);' +
      'float a=texture2D(t,q+vec2(.5,0.)).r;gl_FragColor=vec4(min(texture2D(t,q).rgb,vec3(a)),a);}'));
    gl.linkProgram(pr); gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'p'); gl.linkProgram(pr); gl.useProgram(pr);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  })();
  function mal() {
    if (!video || fliegt && film.style.display === 'none') return;
    var r = film.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), n = Math.max(2, Math.round(r.width * d));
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
    video.muted = !video.muted; video.playbackRate = video.muted ? TEMPO : 1; ton.textContent = video.muted ? T.an : T.aus; ton.setAttribute('aria-pressed', String(!video.muted));
  });
  video.addEventListener('timeupdate', function () { if (video && video.currentTime >= (video.muted ? ENDE : 10.35)) flug(false); });
  video.addEventListener('ended', function () { flug(false); });
  video.addEventListener('error', kurz);
  function los() {
    place();
    var p; try { video.currentTime = AB; video.playbackRate = TEMPO; p = video.play(); } catch (e) { kurz(); return; }
    mal();
    if (p && p.catch) p.catch(kurz);
    wd = setTimeout(function () { if (video && video.currentTime < .2) kurz(); }, 5000);
  }
  setTimeout(los, vonStart ? 100 : 450);
})();
