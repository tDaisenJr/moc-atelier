# Werkzeug

Braucht Python 3 mit `pillow`, `numpy` und `opencv-python-headless`, für Vektoren zusätzlich Node mit `potrace`.

1. Rohbilder als `raw/<Nummer>.png` und Schriften als `fonts/*.ttf` in diesen Ordner legen. Beides liegt nicht im Projekt. Die Schriften gibt es frei bei Google Fonts, die Bildstile stehen in `docs/prompts.md`.
2. `python build.py` erzeugt Druckmotive, `python mock.py` setzt sie auf die Teile, `python export.py` schreibt die Daten der Galerie.
3. Ergebnisse aus `site/` in den Hauptordner kopieren.
