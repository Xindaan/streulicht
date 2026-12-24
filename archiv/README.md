# Archiv: Analyse- und Forschungsskripte

Hier liegt, was einmal gemessen oder entschieden hat und den Betrieb nicht
traegt: kein geplanter Lauf, keine Seite und kein Test in `skripte/` braucht
diese Dateien. `verify.py` faehrt die vier Tests hier mit; von den uebrigen
Dateien prueft es nur, dass sie sich uebersetzen lassen
(`skripte/test_syntax.py`).

Gestartet werden sie aus dem Repo-Wurzelverzeichnis, die Daten bleiben unter
`daten/`:

```bash
.venv/bin/python3 archiv/auswertung.py
```

`numpy` brauchen `grib2.py` und `kalibriere_eis2.py`, `matplotlib` braucht
`auswertung.py`.

Neue Schwelle s\*: erst `skripte/klimatologie.py` (bleibt im Betriebsordner),
dann `archiv/auswertung.py`.

| Datei | Zweck |
|---|---|
| `abbruchtest.py` | Validierung gegen Fotoarchiv |
| `abbruchtest2.py` | Abbruchtest, zweiter Anlauf: Vergleich innerhalb der Draussen-Abende |
| `ablation.py` | T-0006: traegt die 3-Schicht-Variante dieselbe Rangfolge wie die niveauaufgeloeste? |
| `absicht.py` | T-0001b: trennt der Score innerhalb der Draussen-Abende? |
| `aerosol.py` | misst den Aerosol-Term, den E0 verworfen hat |
| `albumtest.py` | Validierung: kuratiertes Album gegen die Klimatologie, Presence-Only |
| `auswertung.py` | Verteilung → s\*, Plot |
| `diagnose.py` | erzeugt die lokale Seite `web/diagnose.html`: Foto neben Vertikalschnitt; wird nicht ausgeliefert |
| `era5_nachtrag.py` | traegt einzelne Abende in die Klimatologie nach; Daten sind IFS-Analysen, kein ERA5 |
| `fensterterm.py` | Fensterterm gegen die Maske: Phantom oder bestaetigt (T-0027) |
| `feuchte.py` | Wolkendiagnostik (kalibriert, siehe Modulkopf) |
| `fotos_detail.py` | erweiterte Fotoextraktion: Favoriten, Minutenabstand zum Sonnenuntergang |
| `fotos_spotlight.py` | Fotogate ohne Mediathek-Zugriff: geotaggte Bilder per Spotlight |
| `fotos_zaehlen.py` | Gate: wie viele geotaggte Abendfotos liegen in der Fotomediathek? |
| `grib2.py` | GRIB2-Leser fuer die Wolkenmaske, ohne Fremdbibliothek |
| `icond2.py` | ICON-D2-Abruf fuer den Aufloesungstest |
| `icond2_test.py` | wertet den Aufloesungstest aus: ICON-D2 gegen die Klimatologie-Daten |
| `interpolation.py` | T-0005: Messung, ob lineare Zeitinterpolation taugt oder Advektion noetig ist |
| `kalibriere_eis.py` | kalibriert den Eiszweig der Wolkendiagnostik gegen GFS |
| `kalibriere_eis2.py` | Kalibrierung, zweiter Anlauf, mit Trainings-/Testtrennung |
| `oberkante.py` | T-0028: liegt die Wolkenoberkante am Lichtweg ueber oder unter dem Strahl? |
| `rueckschau.py` | erzeugt die lokale Seite `web/rueckschau.html`: Score an vergangenen Abenden; wird nicht ausgeliefert |
| `satellit.py` | MSG-Wolkenmaske als Beobachtungswahrheit |
| `score_distanz.py` | Score mit Schirm in Entfernung, enthaelt die Henyey-Greenstein-Phasenfunktion |
| `score_niveaus.py` | Score, niveauaufgeloest (kuenftig) |
| `sichtfaktor_messung.py` | Analyse: Sichtfaktor gleich oder raumwinkelgewichtet, Klimatologie aus `daten/roh/` neu gerechnet, Haeufigkeit des Falls, Albumprobe; aendert `score.py` nicht (T-0086) |
| `termanalyse.py` | aendert der Fensterterm die Rangfolge? Offline, kein Kontingent |
| `test_grib2.py` | GRIB2-Leser an nachgebauten Nachrichten; echte MSG-Produkte zusaetzlich, wenn vorhanden |
| `test_phantomnullen.py` | Datenluecken im Aufloesungstest (T-0060), an erfundenen Abenden |
| `test_score_distanz.py` | Deckung und Luecken in `score_distanz.py` (T-0061) |
| `test_score_niveaus.py` | `score_niveaus.py` behandelt Luecken wie `sonnen/score.py` (T-0054) |
| `wegterm.py` | Wegterm anders aggregiert, fuenf Varianten gegen Album/Referenz (T-0029) |
