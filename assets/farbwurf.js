/* Leotio Studios – Farbwurf v1 · 05.12.2026
   Studios-Seite: Das geprägte Zeichen steht in der Fenstermitte (wie am Ende des Auftakts der Startseite), der Film wirft
   die fünf Farben darauf, der Falz wird frei, das farbige Blatt wandert verkleinert in den Kopf, die Seite erscheint.
   Erster Besuch: ganzer Film (stumm, mit Ton-Knopf). Danach Kurzfassung (etwa 2 s). Klick oder Taste überspringt.
   „Bewegung reduzieren“: ohne Animation. Hell: Farbschicht per multiply über dem echten Zeichen. Dunkel: Film mit Papier.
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
      l.href = base + (matchMedia('(prefers-color-scheme: dark)').matches ? 'farbwurf-film.mp4' : 'farbwurf-web.mp4'); document.head.appendChild(l);
      root.classList.add('zu-studios'); window.scrollTo({ top: 0, behavior: 'smooth' });
      P.mitte(900, function () { location.href = a.href; });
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
  var dunkel = matchMedia('(prefers-color-scheme: dark)').matches;
  var de = (root.lang || '').indexOf('de') === 0;
  var T = de ? { an: 'Ton an', aus: 'Ton aus', weiter: 'Überspringen' } : { an: 'Sound on', aus: 'Sound off', weiter: 'Skip' };
  function el(tag, cls) { var e = document.createElement(tag); e.className = cls; return e; }
  var film = el('div', 'fw-film' + (dunkel ? ' fw-deckend' : '')), blatt = el('div', 'fw-blatt');
  var end = new Image(); end.alt = ''; end.decoding = 'async'; end.src = base + 'farbwurf-end.webp'; blatt.appendChild(end);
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
  function flug(schnell) {
    if (fliegt) return; fliegt = true; clearTimeout(wd);
    if (knoepfe) knoepfe.classList.add('weg');
    blatt.classList.add('da');
    setTimeout(function () {
      if (video) { try { video.pause(); } catch (e) {} }
      film.style.display = 'none';
      if (window.LeotioPapier) window.LeotioPapier.praegung(0);
      z.style.opacity = '0';
      var a = blatt.getBoundingClientRect(), b = platz.getBoundingClientRect(), dauer = schnell ? 520 : 1000;
      var an = blatt.animate([{ transform: 'none' }, { transform: 'translate(' + (b.left - a.left) + 'px,' + (b.top - a.top) + 'px) scale(' + (b.width / a.width) + ')' }],
        { duration: dauer, easing: 'cubic-bezier(.45,0,.15,1)', fill: 'forwards' });
      setTimeout(function () { root.classList.add('fw-inhalt'); }, dauer * .5);
      an.onfinish = fertig;
    }, schnell ? 200 : 420);
  }
  function kurz() {
    if (fliegt) return; clearTimeout(wd);
    if (video) { try { video.pause(); } catch (e) {} film.style.display = 'none'; video = null; }
    if (knoepfe) knoepfe.classList.add('weg');
    place(); blatt.classList.add('langsam', 'da');
    wd = setTimeout(function () { flug(false); }, 1050);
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

  video = document.createElement('video');
  video.muted = true; video.playsInline = true; video.setAttribute('playsinline', ''); video.setAttribute('muted', ''); video.preload = 'auto';
  video.src = base + (dunkel ? 'farbwurf-film.mp4' : 'farbwurf-web.mp4');
  film.appendChild(video);
  knoepfe = el('div', 'fw-knoepfe');
  var ton = el('button', 'fw-ton'); ton.type = 'button'; ton.textContent = T.an; ton.setAttribute('aria-pressed', 'false');
  var weiter = el('button', 'fw-weiter'); weiter.type = 'button'; weiter.textContent = T.weiter;
  knoepfe.appendChild(ton); knoepfe.appendChild(weiter); document.body.appendChild(knoepfe);
  ton.addEventListener('click', function () {
    video.muted = !video.muted; ton.textContent = video.muted ? T.an : T.aus; ton.setAttribute('aria-pressed', String(!video.muted));
  });
  video.addEventListener('timeupdate', function () { if (video.currentTime >= (video.muted ? 9.5 : 10.35)) flug(false); });
  video.addEventListener('ended', function () { flug(false); });
  video.addEventListener('error', kurz);
  function los() {
    place();
    var p; try { p = video.play(); } catch (e) { kurz(); return; }
    film.classList.add('laeuft');
    if (p && p.catch) p.catch(kurz);
    wd = setTimeout(function () { if (video && video.currentTime < .2) kurz(); }, 5000);
  }
  setTimeout(los, vonStart ? 150 : 700);
})();
