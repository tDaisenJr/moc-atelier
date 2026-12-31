# Werkzeug

Braucht Python 3 mit `pillow`, `numpy` und `opencv-python-headless`, für Vektoren zusätzlich Node mit `potrace`.

Zwei Dinge liegen nicht im Projekt:

- **Schriften** als `fonts/*.ttf` in diesem Ordner. Alle gibt es frei bei Google Fonts. Welche Datei wie heißen muss, steht oben in `typo2.py` und `build.py`.
- **Fotos der leeren Teile** und ältere Rohbilder als `raw/<Nummer>.png`. Die Nummern stehen in `mock.py` und `designs.py`.

## Runde drei (T und D)

| Skript | Aufgabe |
|---|---|
| `typo2.py` | setzt die 40 Schrift-Designs |
| `spots.py` | schneidet Tuschebögen aus `quelle/` und kombiniert sie mit Schrift |
| `neu_t.py`, `neu_d.py` | Listen mit Name, Teil, Farben, Breite und Idee |
| `runde3.py` | baut Druckmotive, Ansichten und die Sammelbilder für die Galerie |

Zeichnung und Text ausprobieren geht auch ohne die Fotos: `from spots import make; make('uni',[(207,1)],'Home office').save('test.png')`

## Kollektion Rückgrat (K)

| Skript | Aufgabe |
|---|---|
| `koll_art.py` | setzt die 30 Schriftmotive, Ausgabe nach `out/k/` |
| `koll_d.py` | Liste mit Name, Szene, Druckfarbe, Breite und Idee |
| `koll.py` | legt die Motive in die leeren Fotos aus `quelle/kollektion/`, mit Falten, Licht und Webstruktur |

## Runde eins und zwei

`build.py` erzeugt Druckmotive, `mock.py` setzt sie auf die Teile, `export.py` schreibt die Daten der Galerie. Ergebnisse aus `site/` danach in den Hauptordner kopieren.
