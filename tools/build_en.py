#!/usr/bin/env python3
"""Erzeugt en/index.html aus index.html (Deutsch ist die Vorlage).

Aufruf im Repo-Ordner:  python3 tools/build_en.py
Texte stehen in index.html im Block "const T" (de/en). Nach jeder Änderung an index.html
dieses Skript laufen lassen und beide Dateien committen.
"""
import html, json, re, subprocess, sys, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
src = (root / 'index.html').read_text(encoding='utf-8')

# T-Objekt (de/en) per Node auslesen
m = re.search(r'const T=(\{.*?\n\});', src, re.S)
js = 'const T=' + m.group(1).rstrip(';') + ';process.stdout.write(JSON.stringify(T.en))'
en = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)

out = src

# 1) data-i Elemente: Text ersetzen
def sub_i(mm):
    key = mm.group(3)
    if key not in en:
        return mm.group(0)
    return mm.group(1) + html.escape(en[key], quote=False) + mm.group(5)
out = re.sub(r'(<(\w+)\b[^>]*\bdata-i="(\w+)"[^>]*>)(.*?)(</\2>)', sub_i, out, flags=re.S)

# 2) feste Strings (Head, Alt-Texte, Labels)
pairs = [
 ('<html lang="de">', '<html lang="en">'),
 ('<title>CELL209 – Melodeath &amp; Groovemetal Band aus Luzern | Booking</title>',
  '<title>CELL209 – Melodeath &amp; Groove Metal Band from Lucerne | Booking</title>'),
 ('content="CELL209: Melodeath- &amp; Groovemetal-Band aus Luzern. Twin-Gitarren, tiefe Riffs, Screams. Für Konzerte, Clubshows und Festivals buchbar – Anfrage direkt hier."',
  'content="CELL209: melodeath &amp; groove metal band from Lucerne, Switzerland. Twin guitars, deep riffs, screams. Available for concerts, club shows and festivals – send your booking enquiry here."'),
 ('<link rel="canonical" href="https://cell209.ch/">', '<link rel="canonical" href="https://cell209.ch/en/">'),
 ('<meta property="og:title" content="CELL209 – Melodeath &amp; Groovemetal aus Luzern">', '<meta property="og:title" content="CELL209 – Melodeath &amp; Groove Metal from Lucerne">'),
 ('<meta property="og:description" content="Twin-Gitarren, tiefe Riffs, Screams und Refrains. Jetzt hören und für Konzerte &amp; Festivals anfragen.">',
  '<meta property="og:description" content="Twin guitars, deep riffs, screams and hooks. Listen now and book us for concerts &amp; festivals.">'),
 ('<meta property="og:url" content="https://cell209.ch/">', '<meta property="og:url" content="https://cell209.ch/en/">'),
 ('content="CELL209 – Melodeath- und Groovemetal-Band aus Luzern">', 'content="CELL209 – melodeath and groove metal band from Lucerne">'),
 ('<meta property="og:locale" content="de_CH">\n<meta property="og:locale:alternate" content="en_GB">', '<meta property="og:locale" content="en_GB">\n<meta property="og:locale:alternate" content="de_CH">'),
 ('<meta name="twitter:title" content="CELL209 – Melodeath &amp; Groovemetal aus Luzern">', '<meta name="twitter:title" content="CELL209 – Melodeath &amp; Groove Metal from Lucerne">'),
 ('<meta name="twitter:description" content="Twin-Gitarren, tiefe Riffs, Screams und Refrains. Jetzt hören und für Konzerte &amp; Festivals anfragen.">',
  '<meta name="twitter:description" content="Twin guitars, deep riffs, screams and hooks. Listen now and book us for concerts &amp; festivals.">'),
 # JSON-LD
 ('"description": "CELL209 ist eine Melodeath- und Groovemetal-Band aus Luzern mit Twin-Gitarren, tiefen Riffs, Screams und Refrains. Buchbar für Konzerte, Clubshows und Festivals."',
  '"description": "CELL209 is a melodeath and groove metal band from Lucerne, Switzerland, with twin guitars, deep riffs, screams and hooks. Available for concerts, club shows and festivals."'),
 ('"name": "Luzern"', '"name": "Lucerne"'),
 ('"addressLocality": "Luzern"', '"addressLocality": "Lucerne"'),
 ('"roleName": "Gitarre"', '"roleName": "Guitar"'),
 ('"description": "Konzert von CELL209 (Melodeath & Groovemetal aus Luzern) im Sedel. Uhrzeit folgt."',
  '"description": "CELL209 (melodeath & groove metal from Lucerne) live at Sedel. Start time to be announced."'),
 ('"url": "https://cell209.ch/#contact"', '"url": "https://cell209.ch/en/#contact"'),
 # Alt-Texte
 ('alt="CELL209 Artwork – Cover zu Smoke und Split"', 'alt="CELL209 artwork – cover for Smoke and Split"'),
 ('alt="CELL209 – Bandfoto der Melodeath- und Groovemetal-Band aus Luzern"', 'alt="CELL209 – band photo of the melodeath and groove metal band from Lucerne"'),
 ('alt="Sef (Gitarre) – CELL209"', 'alt="Sef (guitar) – CELL209"'),
 ('alt="Lee (Gitarre) – CELL209"', 'alt="Lee (guitar) – CELL209"'),
 # statische Texte ohne data-i
 # Umschalter
 ('<a href="/" hreflang="de" lang="de" class="on">DE</a><span>|</span><a href="/en/" hreflang="en" lang="en">EN</a>',
  '<a href="/" hreflang="de" lang="de">DE</a><span>|</span><a href="/en/" hreflang="en" lang="en" class="on">EN</a>'),
 ('aria-label="Menü"', 'aria-label="Menu"'),
 ('aria-label="Sprache / Language"', 'aria-label="Language / Sprache"'),
 ('aria-label="Schliessen"', 'aria-label="Close"'),
 ('aria-label="Smoke abspielen"', 'aria-label="Play Smoke"'),
 ('aria-label="Split abspielen"', 'aria-label="Play Split"'),
 ('>Tour</h2><span>Live</span>', '>Shows</h2><span>Live</span>'),
]
for a, b in pairs:
    if a not in out:
        sys.exit(f'FEHLER: nicht gefunden: {a[:80]!r}')
    out = out.replace(a, b)

# 4) Pfade absolut machen (Seite liegt unter /en/)
out = out.replace('src="img/', 'src="/img/')

(root / 'en').mkdir(exist_ok=True)
(root / 'en' / 'index.html').write_text(out, encoding='utf-8')
print('en/index.html geschrieben', len(out), 'Bytes')
