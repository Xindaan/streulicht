# Grundreview Streulicht, 14.12.2026

Urteil: Fable-Subagent, dem Code, Betriebsdaten (nur lesend) und 156 Roh-Prompts
(14.08.-11.10.2026) vorlagen, nicht die Schlussfolgerungen der Sitzung.
Nachgeprueft in der Sitzung: G4 (am Zustand und an `web/bisher.html`), G5 (am
Code, `alarm.py` Push-Fehlerzweig und Fensterbuchung). Die uebrigen Zahlen
sind Messungen des Subagenten. Folgetasks: T-0102 bis T-0107.

## Kurzfassung

- Der Betrieb laeuft stabil (64 von 66 Tagen mit Lauf, seit ~02.12. keine
  Kontingentabbrueche). Dem Outcome fehlt die Messung: die Bilanzseite rechnet
  weder Trefferquote noch Alarmrate, und die Noten sind seit Ende Oktober
  versiegt (November 1, Dezember 0 bei taeglicher Aufforderung).
- Die Abende, auf die es ankommt, sind unbewertet: beide Alarmabende ohne Note,
  von den sieben hoechsten Vorhersagen keine mit gueltiger Note.
- Der Alarm ist faktisch ein Am-Tag-Alarm: p >= 0,5 kam in 2.099
  Vorhersagen nur zweimal vor, beide bei Vorlauf 0.
- Zwei Fehler mit Wirkung: die Bilanzseite sagt oeffentlich Falsches ueber die
  Alarmabende (G4), ein gescheiterter Push am Abend selbst wird nie nachgeholt (G5).
- Rund 5.100 Zeilen Analyse-Skripte und rund 2.200 Zeilen WN3 tragen den Betrieb nicht.

## 1. Absicht und Abweichungen

Aus den Prompts: eine Demo fuer Freund:innen und ein Alarm fuer den
Maintainer selbst, "kein Produkt"; zwei bis zehn Tage voraus; zaehlen soll
nur, ob es ein toller Sonnenuntergang wird; ein spektakulaerer Abend soll in
jeder Jahreszeit als solcher gelten; Push "so kurz wie moeglich vorher"; aus
den Noten lernen; spaeter auch andere Orte.

| Absicht | Gebaut / gemessen |
|---|---|
| Alarm, der genutzt wird | 2 Pushs in 121 Tagen (26.09., 30.09.); hoechstes p am Abend selbst: Nov 0,14, Dez 0,00 |
| 2-10 Tage voraus | hoechstes p je Vorlauf: 0,39 (1 Tag), 0,49 (2), 0,35 (3), <= 0,24 ab Tag 4; README sagt das |
| "ob es toll wird" | bester Abend 25.08. (Note 4) mit p = 0,20 ohne Push; 16.09. und 25.09. (Note 4) mit p <= 0,02 |
| aus Noten lernen | Bilanzseite zeigt Karten und Platzhaltertext (`skripte/bisher.py:325-333`), keine Kennzahl |
| andere Orte | Seiten fest auf Berlin (`skripte/ausliefern.py:283-311`, `skripte/seite.py`) |

Lesart: gewollt ist ein Hinweis "heute lohnt der Blick" plus eine
vorzeigbare Seite. Gebaut wurde zusaetzlich ein Absicherungsapparat
(Kontingent, Sperren, Nachtlauf, WN3, 9.258 Testzeilen), der die Auslieferung
haertet, die Kernfrage "stimmt die Zahl?" aber offen laesst.

## 2. Was traegt das Outcome

**Traegt:** Laufkette (64/66 Tage), Auslieferung alle 10 min, Erinnerung an
119 von 121 Abenden, Archiv mit allen 51 Member-Scores je Lauf (wertvollste
Datenbasis). Konsistenz ueber den Vorlauf (Rangkorrelation Median Vorlauf k
gegen Vorlauf 0, n = 61-75): 0,94 (1 Tag), 0,87 (3), 0,74 (5), 0,63 (7),
0,37 (10) - Uebereinstimmung mit dem eigenen spaeteren Stand, nicht mit der
Wahrheit.

**Traegt nicht:**
- Noten: 39 Antworten, davon 10 "nicht gesehen", also 29 gueltige
  (1:10, 2:15, 3:1, 4:3). Antworten je Monat: Aug 10/15, Sep 14/30,
  Okt 14/31, Nov 1/30, Dez 0/13.
- Die sieben hoechsten Vorhersagen: 26.09., 30.09., 03.10., 29.11.
  unbewertet; 14.10., 27.08., 15.10. "nicht gesehen".
- Rangkorrelation Median gegen gueltige Note: Vorlauf 0 rho = 0,02 (n = 21),
  Vorlauf 1 rho = 0,03 (n = 22); Vertrauensband rund +/- 0,43 - kein Beleg
  fuer und keiner gegen Skill.
- Alarmrate: ueber 99 Abende erwartet die Monatsklimatologie 5,5 Abende
  >= s*, Alarme 2 (Poisson P(<= 2) = 0,09): eher unter der geeichten Rate,
  nicht belegt.

**Erfolgskriterium (STATE.md), Lesart: so nicht erreichbar.**
1. Trefferquote und Alarmrate sind auf der Bilanzseite nicht gebaut, "Treffer"
   ist nirgends definiert.
2. 6-8 Wochen ergeben bei 18,5/Jahr rund 3 Alarme (95-%-Band 0-6); eine
   Trefferquote auf +/- 20 Punkte braucht rund 20 bewertete Alarmabende, also
   mehr als ein Jahr.
3. Im Winter gibt es fast nichts zu messen: Anteil der Klimatologie >= s*
   im Dezember 4 %, Januar 0 %, Februar 3,5 %.
4. "Kein Tag ohne Lauf, ohne dass der Waechter es meldet": ob zu den zwei
   Ausfalltagen (10.10., 24.11.) Meldungen kamen, ist unbelegt.

## 3. Vereinfachung

| Was | Zeilen | Vorschlag |
|---|---|---|
| Analyse-Skripte ohne Betriebsbezug (abbruchtest, abbruchtest2, albumtest, ablation, absicht, aerosol, auswertung, diagnose, era5_nachtrag, fotos_*, icond2, icond2_test, interpolation, kalibriere_eis, kalibriere_eis2, oberkante, rueckschau, sichtfaktor_messung, termanalyse, wegterm, satellit, fensterterm) plus `sonnen/feuchte.py`, `grib2.py`, `score_distanz.py`, `score_niveaus.py` | ~5.100 + 818 + ~370 Tests | archivieren (Ordner oder Tag); `klimatologie.py` bleibt (erzeugt s*) |
| WN3: `wn3.py`, `wn3_quantil.py`, `wn3_vergleich.py`, Tests, Weg in `alarm.py` | ~2.200 | auf einen Branch parken; braucht Cloud und Geld und beantwortet die offene Frage (Skill gegen Noten) nicht |
| Nachtlauf in `alarm.py` und `test_nachtlauf.py` | ~65 + 291 | streichen: 2 Laeufe in 66 Tagen, 0 Cachetreffer (T-0100) |
| `fan_setzen` (`alarm.py:69-105`) | 37 | auf wenige Zeilen kuerzen |
| Rueckschau-Modus `seite.py:561-608` | ~55 | streichen, nur ein Test nutzt ihn |
| Kommentarlast `alarm.py` | ~45 % der Datei | Fallgeschichten nach `docs/`, im Code ein Satz plus Task-ID |
| Vormittagslauf im Winter | - | im Dezember rechnen 13/13 Vormittagslaeufe auf dem 18z des Vortags; voller Abruf fuer einen aelteren Stand, saisonal abschaltbar |

Summe gut 9.000 von rund 22.000 Python-Zeilen, ohne den Betrieb zu
beruehren. Unbelegt: ob einzelne Analyse-Skripte noch als Handwerkzeug dienen.

## 4. Befunde

**G1 (hoch) - Die Bilanzseite misst nichts.** `skripte/bisher.py:325-333`
ist fester Text; kein Code rechnet Trefferquote oder Alarmrate. Termin
16.-30.10. verstrichen, Livebetrieb 17 Wochen. -> T-0102

**G2 (hoch) - Noten fehlen dort, wo sie zaehlen, und versiegen.** Erinnerung
taeglich mit Prioritaet "low" (`skripte/erinnerung.py:129`), an p~0-Abenden
wie an Alarmabenden gleich. Unbelegt: ob sie auf dem Telefon noch ankommt.
-> T-0105

**G3 (mittel) - Ein Alarm je Abend, vergeben vom ersten Lauf ueber der
Schwelle** (`alarm.py:1575-1576`). Pusht ein Lauf bei Vorlauf 2, kommt am Tag
selbst nichts mehr, egal wie p sich aendert. Bisher nicht eingetreten.
Widerspricht "so kurz wie moeglich vorher". -> T-0104

**G4 (mittel, live sichtbar, nachgeprueft) - Bilanzseite behauptet Falsches
ueber die Alarmabende.** `raeume()` (`alarm.py:1336-1357`) loescht
unbewertete Abende nach 30 Tagen, auch alarmierte; `bisher.py` schreibt dann
"keine Prognose fuer diesen Abend gerechnet". Live: 26.09. und 30.09. fehlen
unter `abende`, die Bilanz zeigt den Satz; im Archiv stehen sie (p = 0,57).
-> T-0103

**G5 (mittel, am Code nachgeprueft) - Gescheiterter Push am Abend selbst wird
nie nachgeholt.** Der Fehlerzweig (`alarm.py:1606-1615`) bucht den Alarm
nicht ("naechster Lauf versucht es erneut"), `einmerge` bucht das Fenster
trotzdem, `im_laufenster` bietet "abends" danach nicht mehr an;
`versand.sende` versucht einmal. Szenario: Abendlauf, p = 0,57,
ntfy-Timeout -> naechster Lauf am Folgetag, der Abend ist vorbei. -> T-0104

**G6 (niedrig) - Notenabruf ohne Wiederholung.** 145 Abbrueche mit Traceback
in `bewertung.log` seit Oktober (Timeout, DNS, Netz aus); dank 12-h-Fenster
bisher ohne belegten Notenverlust. -> T-0107

**G7 (niedrig) - Stufen-Rueckfall kann "auffaellig" zeigen, obwohl gepusht
wurde** (`stufen.py:122-135`): ohne Memberanteil gilt Median-Rang >= 0,95,
s* liegt bei Rang 0,9493. -> T-0107

**G8 (niedrig) - Doku und Betrieb auseinander.** README-Stand 09.10. nennt
erledigte Tasks als offen; STATE fuehrt WN3 als Next action 1, obwohl es an
einer Geldentscheidung haengt; Erinnerung laeuft ueber das oeffentliche Topic
(T-0077); `konfig.json` `_hinweis_lauf_morgens` nennt den Wintervormittagslauf
"redundant", er ist ein eigener voller Abruf. -> T-0107

**G9 (niedrig, toter Pfad)** - `erinnerung.py:167-170` (Vortag pruefen) ist
fuer Berlin unerreichbar. -> T-0107

Ohne Befund geprueft: Sperre und Sofortbuchung in `versand`, Merge gegen
frischen Zustand, Advektionsvorzeichen, Heimatzelle im Faecher,
Platzhalter-Reihenfolge in `seite.py`, Seitenliste und Force-Push-Riegel in
`ausliefern.py`, Notenpruefung in `bewertungen_holen.py`.

## 5. Schritte mit dem groessten Hebel

1. **Bilanz rechnen statt ankuendigen** (0,5-1 Tag, T-0102, mit G4/T-0103).
   Entscheidung: was ist ein Treffer (Vorschlag: Note >= 4, "nicht gesehen"
   zaehlt nicht), und das Erfolgskriterium neu fassen, etwa "bis 30.06.2027
   mindestens 100 gesehene, bewertete Abende, darunter alle Alarmabende; die
   Bilanzseite zeigt die Kennzahlen mit Unsicherheit".
2. **Noten dort holen, wo sie entscheiden** (0,5 Tag, T-0105): an
   "auffaellig"- und "selten"-Abenden immer fragen, mit normaler Prioritaet;
   sonst zwei Stichprobenabende je Woche (vorhandene Funktion `gezogen`).
   Entscheidung: zweite, leise Push-Stufe ja/nein; Antwortlast je Woche.
3. **Alarmpfad zum Abend hin ausrichten** (2-3 h, T-0104): G5, G3.
4. **Ballast abwerfen** (0,5 Tag, T-0106). Entscheidung: WN3 parken (dann
   entfaellt die Geldfrage zu Vehikel und Bucket), T-0100.
5. **Im Fruehjahr Schwelle und Q an den Daten setzen** (T-0020, T-0101).
   Entscheidung: Zielrate des Alarms; die eigenen Noten >= 4 liegen bei 3 von
   29 gesehenen Abenden, etwa doppelt so oft wie die geeichten 18,5 je Jahr.
