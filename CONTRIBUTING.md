# Mitmachen

1. Einladung annehmen: https://github.com/tDaisenJr/moc-atelier/invitations
2. Eine offene Aufgabe nehmen oder eine [Idee anlegen](https://github.com/tDaisenJr/moc-atelier/issues/new?template=idee.yml).
3. Datei auf einem eigenen Branch ändern und einen Pull Request öffnen.

## Neues Design

1. Motiv als PNG auf reinem Weiß ablegen (einfarbig) oder auf Schwarz (Nachtspiel).
2. Zeile in `werkzeug/designs.py` ergänzen: Nummer, Datei, Name, Teil, Stofffarbe, Druckfarbe, Breite, Text, Technik, Idee.
3. `build.py`, `mock.py` und `export.py` nacheinander starten. Was dafür nötig ist, steht in `werkzeug/LIESMICH.md`.

## Schnellster Weg: Runde drei

1. Zeichnung in `quelle/` ablegen: schwarz auf weiß, sechs pro Bogen (zwei Reihen, drei Spalten).
2. Zeile in `werkzeug/neu_d.py` (Zeichnung) oder `werkzeug/neu_t.py` (nur Schrift) ergänzen.
3. `python3 werkzeug/runde3.py`, danach `python3 werkzeug/export.py`.

## Hausregeln

- Heller Druck auf dunklem Stoff braucht die umgekehrte Fassung (`vektor/<Nummer>_hell.svg`), sonst sieht das Motiv aus wie ein Fotonegativ.
- Ein Stoff, eine Druckfarbe.
- Rauer Tuschestrich, Fehler bleiben drin. Gesichter bleiben leer.
- Text kurz, trocken, Englisch. Höchstens zwei Schriften, immer als echte Schrift gesetzt, nie generiert.
- Mehrfarbige Bilder gehören ins Archiv.
- Keine fremden Figuren, Logos oder Markenzeichen. Referenzen liefern das Prinzip, nie das Motiv.
