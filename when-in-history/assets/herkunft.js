/* Kampagnen-Herkunft weiterreichen, ohne Cookies und ohne Speicher.
   utm_* (oder die Kurzform k=<kürzel>) aus der Adresse werden an interne Links gehängt, damit sie den Weg bis zum Store-Knopf überleben.
   App-Store-Links bekommen ct=<source>-<medium> (max. 40 Zeichen) und pt (Provider-ID aus App Store Connect).
   Vorbild: klassikkult.de/assets/herkunft.js. Siehe Messkonzept When in History. */
(function () {
  var PT = ''; // Provider-ID (pt) aus App Store Connect → App Analytics → Kampagnenlink eintragen
  var q = new URLSearchParams(location.search), u = new URLSearchParams();
  q.forEach(function (v, k) { if (/^utm_/.test(k)) u.set(k, v.toLowerCase()); });
  // Kurzform für persönliche Mails: ?k=sch entspricht utm_source=sch, utm_medium=email.
  var von = (q.get('k') || '').toLowerCase();
  if (!u.get('utm_source') && /^[a-z0-9-]{1,20}$/.test(von)) {
    u = new URLSearchParams(); u.set('k', von);
    var soz = { tt: 'tiktok', ig: 'instagram', yt: 'youtube', fb: 'facebook', wa: 'whatsapp', li: 'linkedin' }[von];
    var src = soz || von, med = soz ? 'social' : von === 'museum' ? 'verweis' : 'email';
  } else {
    var src = u.get('utm_source'), med = u.get('utm_medium');
  }
  if (!src) return;
  document.querySelectorAll('a[href]').forEach(function (a) {
    var h = a.getAttribute('href');
    if (/^(mailto:|tel:|#)/.test(h)) return;
    var l = new URL(a.href, location.href);
    if (l.origin === location.origin) {
      u.forEach(function (v, k) { l.searchParams.set(k, v); });
      a.href = l.href;
    } else if (/(^|\.)apps\.apple\.com$/.test(l.hostname)) {
      l.searchParams.set('ct', (src + (med ? '-' + med : '')).slice(0, 40));
      if (PT) l.searchParams.set('pt', PT);
      a.href = l.href;
    }
  });
})();
