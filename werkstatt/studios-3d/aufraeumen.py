# Leotio Studios Aufraeumen v1.1 · 28.11.2026 (Michael: "Laeufe raeumen ihre Caches selbst auf")
# Gemeinsame Aufraeumfunktion der Rechenskripte (flow_test.py v0.6, flow_story.py v0.6, flow_epic.py v0.8):
#   alt(out)  am START eines Laufs: loescht alte Mantaflow-Caches frueherer Laeufe (Mindestalter 30 Min, nie den eigenen und nie laufende)
#   eigen(out) am ENDE eines Laufs: loescht den eigenen Cache (OUT/cache), nachdem alle Ergebnisse geschrieben sind. KEEP=1 laesst ihn stehen.
# Streng begrenzt: nur Verzeichnisse namens 'cache' direkt unter ~/Developer/leotio-3d/<lauf>/, deren aufgeloester Pfad unter dem Werkstatt-Ordner liegt,
# keine Symlinks, nur mit Mantaflow-Inhalt (Unterordner data oder config). Bilder, Videos, Skripte, Logs bleiben immer. CLEANCACHE=0 schaltet alles ab, AUFR_DRYRUN=1 zeigt nur an.
# Von Hand: python3 aufraeumen.py --alle   (listet zuerst alle Cache-Pfade, loescht dann, nur wenn kein Rechenlauf laeuft)
import os, shutil, time, glob, subprocess
ROOT = os.path.realpath(os.path.expanduser(os.environ.get('AUFR_ROOT', '~/Developer/leotio-3d')))
def _groesse(p):
    n = 0
    for dp, dn, fn in os.walk(p):
        for f in fn:
            try: n += os.path.getsize(os.path.join(dp, f))
            except OSError: pass
    return n
def _gueltig(c):   # genau .../<lauf>/cache, aufgeloester Pfad unter dem Werkstatt-Ordner, kein Symlink, Mantaflow-Inhalt
    if os.path.basename(c) != 'cache' or os.path.islink(c) or os.path.islink(os.path.dirname(c)) or not os.path.isdir(c): return False
    r = os.path.realpath(c)
    if os.path.dirname(os.path.dirname(r)) != ROOT: return False
    return os.path.isdir(os.path.join(r, 'data')) or os.path.isdir(os.path.join(r, 'config'))
def _weg(c, dry):
    g = _groesse(c); print('AUFR', 'WUERDE_LOESCHEN' if dry else 'LOESCHE', c, round(g / 1e6), 'MB', flush=True)
    if not dry: shutil.rmtree(c, ignore_errors=True)
    return g
def _dry(): return os.environ.get('AUFR_DRYRUN') == '1'
def alt(out_dir, min_alter_min=30):
    if os.environ.get('CLEANCACHE', '1') != '1': return 0
    eigen = os.path.realpath(os.path.join(out_dir, 'cache')); frei = 0
    for c in sorted(glob.glob(os.path.join(ROOT, '*', 'cache'))):
        if os.path.realpath(c) == eigen or not _gueltig(c): continue
        if time.time() - os.path.getmtime(c) < min_alter_min * 60: continue
        frei += _weg(c, _dry())
    print('AUFR_ALT_MB', round(frei / 1e6), flush=True); return frei
def eigen(out_dir):
    if os.environ.get('CLEANCACHE', '1') != '1' or os.environ.get('KEEP') == '1': print('AUFR_EIGENER_CACHE_BLEIBT', flush=True); return 0
    c = os.path.join(os.path.abspath(out_dir), 'cache'); f = _weg(c, _dry()) if _gueltig(c) else 0
    print('AUFR_EIGEN_MB', round(f / 1e6), flush=True); return f
def aufraeumen(out_dir): return eigen(out_dir)
if __name__ == '__main__':
    import sys
    if '--alle' not in sys.argv: print(__doc__); sys.exit(0)
    laeuft = subprocess.run(['pgrep', '-f', 'flow_(epic|story|test)\\.py'], capture_output=True, text=True).stdout.strip()
    if laeuft: print('ABBRUCH: ein Rechenlauf laeuft noch (pgrep):', laeuft.replace('\n', ' ')); sys.exit(1)
    cs = [c for c in sorted(glob.glob(os.path.join(ROOT, '*', 'cache'))) if _gueltig(c)]
    print('Gefundene Caches:'); [print(' ', c, round(_groesse(c) / 1e6), 'MB') for c in cs]
    frei = sum(_weg(c, _dry()) for c in cs); print('GESAMT_MB', round(frei / 1e6), 'DRYRUN' if _dry() else 'geloescht')
    print(subprocess.run(['df', '-h', ROOT], capture_output=True, text=True).stdout)
