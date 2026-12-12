/* Zählt Klicks auf App-Store- und Google-Play-Knöpfe sowie Aufrufe, Scrolltiefe und Verweildauer (nur Stufen), ohne Cookies, ohne Speicher, ohne Kennung.
   Gesendet wird nur: Ereignis, Store, Seite (Pfad), Quelle (utm/?k= oder Herkunftsgruppe wie google/instagram/direkt).
   Keine IP, kein User-Agent wird gespeichert (siehe messkonzept/worker.js, Worker wih-messung). Vorbild: klassikkult.de/assets/messung.js. Google Play bekommt referrer=utm_… mit. */
(function () {
  var q = new URLSearchParams(location.search);
  // Kurzformen: ?k=<kürzel> = Mail-Kürzel (Medium email); ?k=tt/ig/yt/fb/wa/li = Profil-Links der sozialen Kanäle (Medium social).
  var SOZ = { tt: 'tiktok', ig: 'instagram', yt: 'youtube', fb: 'facebook', wa: 'whatsapp', li: 'linkedin' };
  // ?k=mail = Mailbrücke, ?k=museum = Museumsseiten.
  var k = (q.get('k') || '').toLowerCase();
  if (!/^[a-z0-9-]{1,20}$/.test(k)) k = '';
  var src = (q.get('utm_source') || SOZ[k] || k).toLowerCase().slice(0, 20);
  var med = (q.get('utm_medium') || (k ? (SOZ[k] ? 'social' : k === 'museum' ? 'verweis' : 'email') : '')).toLowerCase().slice(0, 20);
  var cmp = (q.get('utm_campaign') || '').toLowerCase().slice(0, 30);
  // Herkunft des Aufrufs: eigene Seite = Folgeseite (kein neuer Besuch), sonst Einstieg von außen.
  var h = '', app = '';
  try { var ru = new URL(document.referrer); h = ru.hostname.replace(/^(www|m|l|lm|out)\./, ''); if (ru.protocol === 'android-app:') app = ru.hostname; } catch (e) {}
  var intern = h === location.hostname.replace(/^www\./, '');
  if (!src) {
    var g = { 'bing.com': 'bing', 'duckduckgo.com': 'duckduckgo', 'ecosia.org': 'ecosia', 'startpage.com': 'startpage', 'search.brave.com': 'brave', 'qwant.com': 'qwant',
      'instagram.com': 'instagram', 'tiktok.com': 'tiktok', 'youtube.com': 'youtube', 'youtu.be': 'youtube', 'facebook.com': 'facebook', 'reddit.com': 'reddit', 'gutefrage.net': 'gutefrage',
      't.co': 'x', 'x.com': 'x', 'linkedin.com': 'linkedin', 'lnkd.in': 'linkedin', 'pinterest.com': 'pinterest', 'pinterest.de': 'pinterest', 'snapchat.com': 'snapchat', 'linktr.ee': 'linktree',
      'whatsapp.com': 'whatsapp', 't.me': 'telegram', 'chatgpt.com': 'chatgpt', 'chat.openai.com': 'chatgpt', 'perplexity.ai': 'perplexity', 'claude.ai': 'claude', 'gemini.google.com': 'gemini', 'copilot.microsoft.com': 'copilot',
      'com.zhiliaoapp.musically': 'tiktok', 'com.ss.android.ugc.trill': 'tiktok', 'com.instagram.android': 'instagram', 'com.google.android.googlequicksearchbox': 'google', 'com.google.android.gm': 'gmail', 'com.google.android.youtube': 'youtube', 'com.whatsapp': 'whatsapp', 'com.facebook.katana': 'facebook', 'org.telegram.messenger': 'telegram' };
    var su = /google|bing|duckduckgo|ecosia|startpage|brave|qwant|yahoo/, ki = /chatgpt|perplexity|claude|gemini|copilot/;
    src = !h ? 'direkt' : intern ? '' : (g[app || h] || (/(^|\.)google\./.test(h) ? 'google' : /(^|\.)yahoo\./.test(h) ? 'yahoo' : h.slice(0, 40)));
    med = src === 'direkt' ? 'none' : !src ? '' : su.test(src) ? 'organisch' : ki.test(src) ? 'ki' : /tiktok|instagram|youtube|facebook|^x$|linkedin|pinterest|snapchat|reddit|whatsapp|telegram/.test(src) ? 'social' : 'verweis';
  }
  var m = 'https://wih-messung.michaelleicht.workers.dev/';
  function senden(e, store) {
    var d = JSON.stringify({ e: e, s: store || '', p: location.pathname.slice(0, 80), q: src, m: med, c: cmp });
    try { if (navigator.sendBeacon && navigator.sendBeacon(m, new Blob([d], { type: 'text/plain' }))) return; } catch (x) {}
    try { fetch(m, { method: 'POST', body: d, keepalive: true, headers: { 'Content-Type': 'text/plain' } }); } catch (x) {}
  }
  // Google Play: Herkunft über den Play-Referrer weitergeben (utm_source/medium/campaign).
  if (src) document.querySelectorAll('a[href*="play.google.com"]').forEach(function (a) {
    try {
      var l = new URL(a.href);
      var r = 'utm_source=' + encodeURIComponent(src) + '&utm_medium=' + encodeURIComponent(med || 'none') + (cmp ? '&utm_campaign=' + encodeURIComponent(cmp) : '');
      l.searchParams.set('referrer', r); a.href = l.href;
    } catch (x) {}
  });
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href]');
    if (!a) return;
    var host = a.hostname;
    if (/(^|\.)apps\.apple\.com$/.test(host)) senden('store_klick', 'ios');
    else if (/(^|\.)play\.google\.com$/.test(host)) senden('store_klick', 'play');
  }, true);
  // Landung mit Kampagnenkennung (Web Analytics sieht keine Parameter): einmal je Seitenaufruf zählen.
  if (q.get('k') || q.get('utm_source')) senden('landung', '');
  // Engagement: Aufruf je Seite und Quelle, am Ende einmal Scrolltiefe (0/25/50/75/100) und sichtbare Zeit (Stufe z1–z5).
  senden('ansicht', '');
  if (!intern) senden('besuch', ''); // Einstieg von außen = ein Besuch (ohne Wiedererkennung)
  var tief = 0, sicht = 0, seit = document.visibilityState === 'visible' ? Date.now() : 0, fertig = false;
  function messen() {
    var d = document.documentElement, h = d.scrollHeight - innerHeight;
    var t = h <= 0 ? 100 : Math.min(100, Math.round((scrollY || d.scrollTop) / h * 100));
    if (t > tief) tief = t;
  }
  addEventListener('scroll', messen, { passive: true }); messen();
  function ende() {
    if (seit) { sicht += Date.now() - seit; seit = 0; }
    if (fertig) return; fertig = true;
    var sek = sicht / 1000, z = sek < 10 ? 'z1' : sek < 30 ? 'z2' : sek < 60 ? 'z3' : sek < 180 ? 'z4' : 'z5';
    senden('ende', (tief >= 100 ? 100 : tief >= 75 ? 75 : tief >= 50 ? 50 : tief >= 25 ? 25 : 0) + '-' + z);
  }
  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'hidden') ende(); else if (!fertig) seit = Date.now();
  });
  addEventListener('pagehide', ende);
})();
