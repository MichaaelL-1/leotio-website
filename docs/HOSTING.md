# Hosting von leotio.com

Stand: 29.12.2026. Für Claude und Codex. Keine Zugangsdaten, keine Kundennummern hier eintragen.

## Kurzfassung

- Statische Seiten, **GitHub Pages**, Repo `MichaaelL-1/leotio-website`.
- **Live-Branch ist `gh-pages`**, nicht `main`. Was dort liegt, ist online.
- `main` ist Standardbranch und enthält Regeln (`AGENTS.md`, `CLAUDE.md`) und die ältere Quelle (`src/`, `build.py`). Sie ist **nicht der Live-Stand**: Seiten wie `/studios/`, `/foldfortune/` oder die App-Seiten wurden direkt auf `gh-pages` gepflegt. Vor Änderungen immer `origin/gh-pages` als Stand nehmen.
- Änderungen laufen per PR gegen `gh-pages`. Merge nach Michaels Regel selbst, sobald grün; Auto-Modus und Deployments brauchen sein Okay im Thread.
- Kein Build-Server, kein CI-Deploy: Merge in `gh-pages` veröffentlicht automatisch (Pages, „Deploy from branch“), Dauer meist 1 bis 2 Minuten.
- Die Pages-Einstellungen (Branch, Domain, HTTPS) kann nur Michael im GitHub-UI ändern; die Pages-API ist über den Agenten-Proxy gesperrt.

## Domain und DNS

| Domain | Wo | Verhalten |
|---|---|---|
| `leotio.com` | Strato (DNS) | Hauptdomain, zeigt auf GitHub Pages. Datei `CNAME` im Repo-Root enthält `leotio.com`. HTTPS erzwungen (Zertifikat von GitHub). |
| `www.leotio.com` | Strato (DNS) | CNAME auf `michaaell-1.github.io`. |
| `leotio.de` | Strato | 301-Weiterleitung auf `https://leotio.com/de/`. Liegt nicht im Repo. |

DNS-Einträge für `leotio.com` (Strato). Stand laut Projektnotizen, nicht live geprüft:

- `A` auf `185.199.108.153`
- `AAAA` auf `2606:50c0:8000::153`
- `CNAME` `www` auf `michaaell-1.github.io`
- `MX` und weitere Mail-Einträge bleiben bei Strato (Postfächer wie `michael@`, `info@`, `apps@`). Nicht anfassen, sonst fällt Mail aus.

Domain-Vertrag und Domaininhaber (Leotio GmbH) liegen bei Strato. Zugang hat nur Michael.

## Struktur der Seite

- Englisch im Root (`/`, `/privacy/`, `/imprint/`), Deutsch unter `/de/` (`/de/datenschutz/`, `/de/impressum/`).
- Zweisprachig mit `hreflang`; `sitemap.xml` und `robots.txt` im Root.
- `.nojekyll` ist gesetzt: Pages liefert die Dateien unverändert aus, es gibt keine Jekyll-Verarbeitung. Jede Datei im Branch ist öffentlich abrufbar (auch `.md`). Interne Doku deshalb nur auf `main`, nie auf `gh-pages`.
- Startseite: WebGL-Papier (`assets/papier.js`, `assets/style.css`), Schriften selbst gehostet unter `assets/fonts/`. Keine Dienste Dritter einbinden.
- Unterseiten für Apps: `/foldfortune/`, `/ai-run-coach/` (alt `/my-ai-running-coach/`), `/dejawhen/`, `/photos-when-where/`, `/fotodetektiv/`, `/when-in-history/`, je mit Support und Datenschutz (DE unter `/de/…`). Sie sind für App-Store-Einträge nötig und von der Startseite nicht verlinkt.
- `/studios/` (Leotio Studios, Farbwurf-Startanimation, `assets/farbwurf.js`, Medien in `assets/studios/`) wird von der Startseite verlinkt; `/foldfortune/` nicht.
- `/desk/` ist intern, `noindex`.
- `app-ads.txt`, `BingSiteAuth.xml` und die Prüfdatei `d473…txt` sind Verifizierungsdateien: nicht löschen.
- `404.html` ist die Fehlerseite.

## Regeln für Inhalte

- Startseite bleibt im Stealth-Modus: nichts Konkretes zu Apps oder Geschäft.
- Keine Telefonnummer im Impressum.
- Michaels Name steht nur im Impressum (Geschäftsführer), nicht in Fußzeilen oder Datenschutz.
- Anbieter: Leotio GmbH, HRB 115069 (AG Düsseldorf). Die USt-IdNr. kommt erst nach Michaels Okay ins Impressum.
- Tonalität und Markenregeln: `AGENTS.md`, `CLAUDE.md` und zentrales Repo `MichaaelL-1/klassikkult-app`.

## Änderung veröffentlichen

1. `git fetch origin gh-pages`, Branch von `origin/gh-pages` abzweigen.
2. Dateien direkt ändern (keine Build-Pipeline für den Live-Stand).
3. PR gegen `gh-pages`, Draft, kurz erklärt.
4. Nach Merge 1 bis 2 Minuten warten, dann `https://leotio.com/…` prüfen (Cache: hart neu laden).

## Prüfen, ob Hosting stimmt

```
curl -sI https://leotio.com | head -5      # 200, server: GitHub.com
curl -sI http://leotio.de | head -5        # 301 auf https://leotio.com/de/
```

## Offene Punkte

- `README.md` und `build.py` auf `main` beschreiben den alten Vor-Go-live-Stand und sind nicht der Live-Stand. Sie in eine eigene Aufgabe überführen: entweder `main` zur Quelle machen oder `gh-pages` als einzige Quelle festlegen.
