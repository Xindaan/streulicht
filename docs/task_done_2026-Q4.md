### T-0093 Seiten: Widersprueche (21.11.2026) -- **ERLEDIGT 24.12.2026**
Nachgemessen am Schnappschuss vom 24.12. (82 Abende, 208 Archivlaeufe).
- [x] "0 %" auf der Bewertungsseite gegen "< 6 %" auf der Prognoseseite: traf
      alle zehn Abende. Beide nehmen jetzt den Text aus `seite.wahrsch_text`.
- [x] "Bester Abend im Fenster": erst die Stufe, bei Gleichstand das Perzentil
      (`seite.bester_abend`). Nach Perzentil allein hatte 1 von 208 Laeufen
      einen "unauffaelligen" Besten neben einem "auffaelligen" (17.10.2026).
- [x] Beide Seiten zeigen nur Abende mit `p` UND `median` (im Zustand 0 Faelle).
- [x] Standzeile, Altersstreifen und "heute" der Prognoseseite rechnen in der
      Zone des Ortes statt in der des bauenden Rechners. Fest auf Berlin bleibt
      `lokalzeit` samt Koordinaten (T-0071).
- [x] Rangzahl lag bei Perzentil 0 auf dem Wochentag (breite Ansicht), steht
      dort jetzt ueber der Marke (`seite.rang_top`).
- [x] Ungelesenes entfernt: `wahrsch`/`vorlauf_h` in META, `.nurklein`,
      Konstante `ANZEIGE` samt Platzhalter; `bisher.py` nimmt
      `--breite-schmal`. Die uebrigen ungelesenen Tokens bleiben als Vokabular
      des Hausstandards, die `rgba(...)`-Stellen sind Durchsichtigkeiten.
- [x] `rueckschau.py`, `diagnose.py`, `absicht.py` liegen in `archiv/` (T-0106).
- Negativproben: 8 Brueche, jeder schlaegt an.

### T-0105 Noten dort holen, wo sie zaehlen (Grundreview G2, 14.12.2026) -- **ERLEDIGT 24.12.2026**
Noten je Monat Aug 10, Sep 14, Okt 14, Nov 1, Dez 0; beide Alarmabende und die
sieben hoechsten Vorhersagen ohne gueltige Note.
- [x] Abenderinnerung kommt am Telefon an (Maintainer 14.12.2026).
- [x] ENTSCHIEDEN 14.12.2026 (Maintainer, woertlich: "Entscheidungen: Wie empfohlen. Abenderinnerung kommt noch an"): an "auffaellig"/"selten"-Abenden immer mit normaler
      Prioritaet fragen, sonst zwei Stichprobenabende je Woche (`gezogen`).
- [x] 22.12.2026: `erinnerung.immer_fragen()` - Alarmabende und Stufe
      "auffaellig"/"selten" immer mit Prioritaet "default"; sonst zwei
      Stichprobenabende je Woche (`bewertung_tage_pro_woche` 7 -> 2), weiter
      "low". Der Grund steht je Aufforderung im Zustand, damit eine spaetere
      Auswertung die Schichten gewichten kann. Test `test_erinnerung.py`
      Abschnitt 9, Negativproben schlagen an.
- [x] ENTSCHIEDEN 24.12.2026 (Maintainer, "Beide wie empfohlen"): zwei
      Stichprobenabende bleiben, Erfolgskriterium 70 statt 100 gueltige Noten
      bis 30.06.2027, darunter alle Alarmabende
      (`docs/entscheidungen-2026-12-22.md` Nr. 1).

### T-0095 Tests: Geruest, Betriebsdaten, schwache Proben (21.11.2026) -- **ERLEDIGT 24.12.2026**
- [x] Testdatensatz `skripte/testdaten.py`: kuenstliche Klimatologie, Zustand
      und Archiv aus einem echten Alarmlauf auf erfundenem Wetter, ohne
      Messwerte und Noten. Alle 33 Testdateien laufen ohne `daten/`
      (`verify.py --ohne-daten`); vorher waren im nackten Baum acht rot oder
      brachen ab, `test_grib2.py` uebersprang still.
- [x] `archiv/test_grib2.py` baut Oberkante und Maske Byte fuer Byte nach;
      `archiv/test_phantomnullen.py` rechnet auf erfundenen Bloecken mit von
      Hand bekanntem Mittelrang. `verify` faehrt die Archivtests jetzt mit und
      prueft die Klimatologie-Dateien auf Phantomnullen (vorher im Codetest).
- [x] `negativ()` in `test_wn3.py` nennt die erwartete Ausnahme, jede andere
      zaehlt als kaputte Probe. Nur auf `park/wn3-2026-12` (`d77cf89`).
- [x] Quelltext-Matches ersetzt: `test_logbuch.py` fuehrt die
      `__main__`-Bloecke gegen Attrappen aus; Fokus, Tasten und Quittung prueft
      nur noch der Lauf in node (`test_ui_paket.py`,
      `test_bewertungsseite.js`); die Suche nach `noetig` in
      `test_score_distanz.py` entfaellt, Abschnitt 3 faengt die alte Formel.
- [x] Arithmetik-Pruefung in `test_advektion.py` entfernt; Temp-Verzeichnisse
      raeumen sich auf (`testdaten.tempordner`); `test_ausliefern.py` wartet
      auf den Tod des Enkelprozesses statt fester 0,3 s.
- [x] Geruest: Basis, Seitenbau und erfundenes Netz liegen in `testdaten.py`
      statt in drei Tests und `test_abruf.py`. `pruefe()` bleibt je Datei:
      vier Zeilen, dafuer laeuft jeder Test allein.
- [x] Uhr rueckwaerts vor den Projektstart: bleibt, der Fall tritt nicht auf.
- Negativproben: 31 Brueche ueber alle geaenderten Tests, jeder schlaegt an.

### T-0102 Bilanz rechnen statt ankuendigen (Grundreview G1, 14.12.2026) -- **ERLEDIGT 22.12.2026**
`skripte/bisher.py:325-333` ist Platzhaltertext. Bilanzseite soll aus Archiv
und Noten rechnen: Alarme gegen Monatsklimatologie, Notenverteilung je Stufe,
Rangkorrelation mit Vertrauensband, Zahl der gueltigen Noten.
- [x] ENTSCHIEDEN 14.12.2026 (Maintainer, woertlich: "Entscheidungen: Wie empfohlen. Abenderinnerung kommt noch an"): Treffer = Note >= 4, "nicht gesehen" (Note 0) zaehlt nicht;
      Erfolgskriterium neu (steht in STATE.md "Ziel").
- [x] 22.12.2026: `skripte/bilanz.py` rechnet, `bisher.py` zeigt es ueber den
      Karten. Prognose eines Abends = letzter Archivlauf vor Sonnenuntergang
      nach der Advektionskorrektur. Stand der Betriebsdaten 22.12.: 29 gueltige
      Noten, 10 "nicht gesehen"; 3 Alarme (26.09., 30.09., 18.12.) an 108
      Abenden gegen 6,3 erwartete (95 %: 2-11), keiner mit Note; 2 Abende mit
      Note 4 ohne Alarm; Rangkorrelation +0,22 (-0,26 bis +0,62, n = 19).
      Test `test_bilanz.py` gegen Handrechnung, zehn Negativproben schlagen an.

### T-0103 Alarmabende nicht wegraeumen (Grundreview G4, 14.12.2026) -- **ERLEDIGT 14.12.2026**
`raeume()` in `alarm.py` loescht unbewertete Abende nach 30 Tagen auch dann,
wenn sie einen Eintrag in `alarme` haben; die Bilanz zeigt fuer 26.09. und
30.09. "keine Prognose ... gerechnet" (live nachgeprueft). Keine Entscheidung noetig.
- [x] `raeume()` behaelt Abende mit Alarm; Test in `test_zustandspflege.py`,
      Negativprobe (Bedingung entfernt -> 2 FEHL). 14.12.2026.
- [x] 26.09. und 30.09. aus dem Archiv unter Sperre nachgetragen (14.12.2026,
      letzter Lauf 14:20 UTC, p = 0,569 wie im Alarmeintrag).
- [x] 14.12.2026 in main gemergt; Nachtrag geprueft: beide Abende stehen (p = 0,569).

### T-0104 Push am Abend selbst nachholen, Vorab-Push klaeren (Grundreview G5, G3, 14.12.2026) -- **ERLEDIGT 22.12.2026**
G5: scheitert der Push im Abendlauf, wird der Alarm nicht gebucht, das
Fenster aber schon - kein Lauf holt ihn am selben Abend nach. G3: ein Push
bei Vorlauf >= 1 sperrt den Abend fuer jeden spaeteren Push.
- [x] G5 (14.12.2026): `alarm.nachsenden()` - jeder Leerlauf-Tick ab 07:00
      Ortszeit sendet einen unbedienten Alarm fuer HEUTE vor Sonnenuntergang
      nach, ohne Abruf, ueber `sende_einmal`. Das Fenster bleibt gebucht
      (T-0055). Kein Sofort-Retry im Prozess: ein Timeout kann zugestellt
      haben. Test `test_alarm_versand.py` Abschnitt 10; Negativproben: Aufruf,
      Nacht- und Sonnenuntergangs-Riegel schlagen an; die Vorpruefung auf
      `alarme` bleibt gruen, weil `sende_einmal` unter Sperre dasselbe prueft.
- [x] G3 ENTSCHIEDEN 14.12.2026 (Maintainer, woertlich: "Entscheidungen: Wie empfohlen. Abenderinnerung kommt noch an"): Vorab-Push bei Vorlauf >= 1 leise ("Tendenz"),
      der Lauf am Abend selbst pusht eigenstaendig.
- [x] G3 (22.12.2026): `alarm.push_art()` - vor dem Tag des Abends hoechstens
      eine "Tendenz" (ntfy "low", Buchung in `tendenzen`), am Tag selbst der
      Alarm ("high", `alarme`), unabhaengig von der Tendenz. Entscheidend ist
      das Ortsdatum des Laufs; auch der Vormittagslauf am selben Tag alarmiert
      (so am 18.12.). `nachsenden()` verlangt jetzt einen Lauf von heute, sonst
      haette der 07:20-Tick aus einer Tendenz von gestern einen Alarm gemacht.
      Seitentext und README nachgezogen; der Text "wie oft er kommt, ist noch
      nicht gemessen" verweist auf die Bilanz (T-0102). Test
      `test_alarm_versand.py` Abschnitt 11, sechs Negativproben schlagen an.
      Der Test stand auf der echten Uhr und waere nach Sonnenuntergang rot
      geworden; er laeuft jetzt auf 10:00 UTC.

### T-0106 Ballast abwerfen (Grundreview Abschnitt 3, 14.12.2026) -- **ERLEDIGT 22.12.2026**
- [x] Archiviert (22.12.2026): 24 Analyse-Skripte, vier `sonnen/`-Helfer und
      ihre Tests liegen in `archiv/` (Uebersicht `archiv/README.md`). Beleg:
      Importgraph und Namenssuche ueber `betrieb/`, `.github/`, `tools/`,
      `.claude/`, `web/`, `stil/`, `skripte/`; kein Lauf braucht sie. Alle
      laden am neuen Ort, die vier Archivtests sind gruen, die Seiten bis auf
      einen Kommentar bytegleich. `klimatologie.py` bleibt.
- [x] ENTSCHIEDEN 14.12.2026 (Maintainer, woertlich: "Entscheidungen: Wie empfohlen. Abenderinnerung kommt noch an"): WN3 auf Branch parken (T-0072 ruht, Geldfrage entfaellt).
- [x] WN3 geparkt (22.12.2026): Leser, Quantil- und Vergleichsskript, der
      Zweig in `alarm.py` und drei Testdateien liegen vollstaendig auf dem
      lokalen Branch `park/wn3-2026-12` (Commit `ff010f5`). Im Betrieb bleibt
      nur der Riegel `schwelle_passt` (Modell und Schwelle muessen
      zusammenpassen), jetzt geprueft in `test_ausfall.py` Abschnitt f.
- [x] Nachtlauf gestrichen (22.12.2026), samt `test_nachtlauf.py` und Schalter
      `nachtlauf`. Der Vormittagslauf springt auch in der Winterpause ein, wenn
      der Abendlauf des Vortags ausfiel; damit bleibt kein Ausfalltag laenger
      als bis 09:20 UTC ohne Zahlen.
- [x] Rueckschau-Modus in `seite.py` gestrichen, `fan_setzen` auf den Riegel
      gekuerzt (22.12.2026).
- [x] ENTSCHIEDEN 14.12.2026 (Maintainer, woertlich: "Entscheidungen: Wie empfohlen. Abenderinnerung kommt noch an"): Vormittagslauf im Winter aussetzen.
- [x] 22.12.2026 umgesetzt: `lauf_morgens_pause_monate` = November bis Januar.
      Das vorgesehene Kriterium traegt nicht: der Vormittagslauf rechnet in
      JEDEM Monat auf dem 18z des Vortags (93 von 97 Laeufen). Genommen ist der
      Abstand zum Abendlauf, im ganzen Monat hoechstens 4 h (Nov-Jan 2,5-3,5 h;
      Feb und Okt bis 4,4 h). Preis: ein Alarm kommt dann erst rund 2,5 h vor
      Sonnenuntergang statt 5,5 h (so am 18.12.). Test `test_lauffenster.py`
      Abschnitt 2 und 8.
- [x] ENTSCHIEDEN 24.12.2026 (Maintainer, "Beide wie empfohlen"): Pause
      November bis Januar bestaetigt (`docs/entscheidungen-2026-12-22.md` Nr. 2);
      `konfig.json` steht auf [11, 12, 1].
- [x] Gate 22.12.2026 ueber `fe6e422..4a5ea2f`: nichts blockierend. Behoben:
      ein Handlauf am Vortag zaehlt nicht mehr als Abendlauf
      (`vormittag_pausiert`), alte tmp-Reste harter Abbrueche werden beim
      naechsten Schreiben geraeumt, zwei Textstellen. Bleibt so: in den
      Pausenmonaten meldet der Waechter schon einen einzelnen ausgefallenen
      Abendlauf (Grenze 30 h unveraendert).

### T-0100 Nachtlauf teilt nie den Cache mit dem Vormittagslauf (14.12.2026) -- **ERLEDIGT 22.12.2026** (Nachtlauf gestrichen, T-0106)
Aus T-0088 (Nachzaehlung zu T-0087). 09.10.-14.12.: 18z des Vortags erst ab
04:20 Ortszeit (62 von 62 Tagen), die zwei Nachtlaeufe (11.10., 25.11.)
hatten 0 Orte aus dem Blockcache. Vorlage: `docs/entscheidungen-2026-12-14.md`
Nr. 2, Empfehlung B (so lassen; A = Nachtfenster ab 05:20).
- [x] ENTSCHIEDEN 14.12.2026 (Maintainer, woertlich: "Entscheidungen: Wie empfohlen. Abenderinnerung kommt noch an"): B (so lassen). Fuer den Nachtlauf gilt T-0106.

### T-0107 Kleinbefunde aus dem Grundreview (G6-G9, 14.12.2026) -- **ERLEDIGT 22.12.2026**
- [x] G6 `bewertungen_holen.py`: Netzfehler gibt eine Logzeile und Exit 0, die
      Noten der uebrigen Orte kommen an. HTTP-Fehler von ntfy (z. B. 403)
      ebenfalls eine Zeile, aber Exit 1: das ist kein Netzausfall.
- [x] G7 `stufen.stufe_eintrag`: `p >= p*` heisst "selten", auch ohne Memberanteil.
- [x] G8 README-Stand und `_hinweis_lauf_morgens`: der Vormittagslauf ist ein
      eigener voller Abruf (93 von 97 auf dem 18z des Vortags, in jedem Monat).
- [x] G9 toter Vortagszweig in `erinnerung.py` entfernt.

### T-0091 Push-Pfad: Guard laesst bei technischem Fehler durch, Auslieferung ohne Prognoseseite (21.11.2026) -- **ERLEDIGT 22.12.2026**
- [x] Erledigt 21.11.2026 (e2deb7b): der Guard verweigert, sobald eine
      Pruefung technisch scheitert (grep/git grep >= 2, rev-list, log,
      ls-tree, diff-tree); Test `skripte/test_push_guard.py` gegen einen
      Wegwerf-Remote, gegen den alten Guard 5 von 8 Faellen rot.
      Befund war: `tools/public_push_guard.sh:91`, `:98-100`, `:119`: `git grep ...
      2>/dev/null | head -25 || true` macht einen git-grep-Fehler
      ununterscheidbar von "kein Treffer". Gemessen: `git grep -nIE '(' HEAD`
      endet mit Exitcode 128 ("unmatched ( for expression group"), der
      Treffertext ist leer - der Guard meldete "sauber". Der Kopf (`:10-11`)
      verspricht das Gegenteil. Dieselbe Form bei `git rev-list ... || neu=""`
      (`:50`, `:57`): schlaegt die Bereichsbestimmung fehl, wird nichts
      geprueft. Akzeptanz: Guard mit `LM_HART_RE='('` gegen einen
      Wegwerf-Remote verweigert den Push.
- [x] Geschlossen 22.12.2026, bleibt so: ein ganzer Baum kostet 28 ms je
      Commit und Suche (115 Dateien, gemessen), und der Vollscan findet auch
      Marker, die erst spaeter in die Liste kamen. Befund war:
      `tools/public_push_guard.sh:85-91`, `:109`: je Commit der ganze Baum
      statt des Diffs; Aufwand waechst mit Commits x Dateien.
- [x] Erledigt 08.12.2026: kein Push ohne `index.html`, `bisher.html` und
      eine `bewerten-*.html`; Fingerabdruck mit Name+Laenge, Stempel atomar;
      `baue()` ohne Parameter, Kommentar berichtigt. Test
      `test_ausliefern.py` 10-11. Erster Lauf nach dem Merge pusht einmal
      (neues Fingerabdruck-Format).
      Befund war: `ausliefern.py:204-211`, `:243-256`: `gh-pages` wird mit genau den
      Seiten neu geschrieben, die in `web/` liegen. Fehlt `web/index.html`
      (frischer Klon; die Datei ist gitignoriert), wird trotzdem gepusht und
      die Prognoseseite ist aus dem Netz. Abbruch nur bei ganz leerer Liste.
- [x] `ausliefern.py:224-228`: der Fingerabdruck hasht nur Inhalte, keine
      Dateinamen. `:257-258`: der Stempel wird nicht atomar geschrieben.
- [x] `ausliefern.py:85`, `:315`: Parameter `trocken` von `baue()` ungenutzt,
      Rueckgabe `prognose` verworfen. `:219` ("Seit der Agent stuendlich
      laeuft ... 24 Force-Pushs am Tag") ist falsch: der Seiten-Agent laeuft
      alle 10 Minuten (`betrieb/...seite.plist`, 144 Termine), `:48` sagt es
      richtig.

### T-0092 Alarmkern: Deckel 320 gegen 200, UTC- gegen Ortsdatum, Dopplungen (21.11.2026) -- **ERLEDIGT 22.12.2026**
- [x] Erledigt 21.11.2026 (924720a): Rueckfall 200 = Betriebswert,
      Kommentar mit der Kontingentrechnung; `test_kontingent` prueft
      Rueckfall gegen `konfig.json`. Befund war:
      `alarm.py:648-660`: der Kommentar begruendet `PASS2_MAX_ZELLEN = 320`
      ("ein Deckel unter 320 wuerde schon viele Oktoberlaeufe beschneiden");
      der Betrieb faehrt seit 13.10. mit `pass2_max_zellen: 200`
      (`konfig.json:16-17`). Faellt der Schluessel weg, gilt still 320.
      Entscheidung: Default und Begruendung an 200 angleichen oder den
      Rueckfall streichen.
- [x] Erledigt 22.12.2026: die Verlaufszeile traegt den Ortstag wie `laeufe`,
      Archivname und `nachsenden` (`test_ausfall.py` g). Die Abendliste
      beginnt weiter am UTC-Tag, weil der Abruf dort beginnt; ein Handlauf
      zwischen 22 und 24 UTC rechnet deshalb einen Abend weniger voraus.
      Befund war: `alarm.py:707`, `:1428` (UTC-Datum) gegen `:1071`, `:1495`, `:1517`
      (Ortsdatum): Abendliste und Verlaufszeile gegen `laeufe` und Archivname.
      Zwischen 22:00 und 24:00 UTC meinen beide verschiedene Tage; ob ein
      Lauffenster dort liegen kann, ist nicht gemessen. Einordnung 21.11.
      (nur aus der Konfig gelesen, nicht im Log gemessen): fuer Berlin liegt
      kein geplantes Fenster dort (Abendlauf ~3 h vor Sonnenuntergang,
      Vormittag 09:20 UTC, Nachtlauf nie vor 00 UTC); ein Handlauf kann.
- [x] Erledigt 22.12.2026 (`test_ausfall.py` h). Befund war:
      `alarm.py:776-784`: der Wind wird immer geholt und sein Fehlen bricht
      immer ab, auch bei `advektion: false`.
- [x] Erledigt 22.12.2026: Sonnenuntergang als Zeitpunkt steht einmal in
      `sonnen/geometrie.untergang_utc` (Alarm, Erinnerung, Notenabruf), der
      Alarm liest den Zustand ueber `zustandsdatei.lade`. Bewusst belassen:
      Faecherpunkte in `alarm.py` (braucht die Koordinaten je Schluessel) und
      der eigene Schreibweg in `sicherung.py` (kopiert Bytes, Rechte 0600).
      Befund war: Dopplungen: Faecherpunkte `alarm.py:740-745` und
      `sonnen/score_niveaus.py:212-217` neben `sonnen/score.py:87-97`;
      Sonnenuntergang als UTC-Zeitpunkt siebenmal (`alarm.py:733`,
      `:792-793`, `:1078`, `:1196-1197`, `erinnerung.py:65-66`, `:90-91`,
      `bewertungen_holen.py:127-128`); Zustand lesen `alarm.py:1297-1300`
      neben `zustandsdatei.lade`; atomar schreiben `sicherung.py:49-64` ohne
      Verzeichnis-fsync neben `zustandsdatei.py:33-64`.
- [x] Erledigt 22.12.2026, Verdacht bestaetigt: mit festem Namen scheitert der
      erste Schreiber mit FileNotFoundError, sobald ein zweiter dazwischen
      fertig wird. Jetzt eigener Name je Schreibvorgang
      (`test_zustandsdatei.py` 1b). Befund war:
      `zustandsdatei.py:44`: fester tmp-Name; Archiv (`alarm.py:174`) und
      Blockcache (`:520`) schreiben ohne Sperre - zwei gleichzeitige Laeufe
      teilen sich die tmp-Datei (Verdacht, nicht reproduziert).
- [x] Erledigt 22.12.2026. Befund war: Kommentare in `alarm.py`, die dem Code widersprechen: `:6` (Wind "an den
      Fanpunkten", geholt wird nur die Heimatzelle `:748-777`), `:926`/`:934`
      ("bester Member", seit T-0064 der Median `:576-588`), `:1412`
      (`alt = ...` wird nie gelesen); `erinnerung.py:15-16` ("vier Stunden"
      gegen "fuenfeinhalb" in `alarm.py:1063-1064`), `:35`/`:37` (`urllib.parse`,
      `date` ungenutzt).

### T-0099 Tippziele der Abendachse: 44 px gegen elf Spalten (14.12.2026) -- **ERLEDIGT 14.12.2026**
Aus T-0088 (Rest von T-0080, uiux#13). Elf Abende auf 339 px ergeben 31 px
Spaltenbreite (26 px bei 320 px); 44 px passt geometrisch nicht.
Vorlage: `docs/entscheidungen-2026-12-14.md` Nr. 1, Empfehlung A (Ausnahme
>= 24 px nach WCAG 2.5.8 in `docs/ui-referenz.md` plus Breitentest).
- [x] ENTSCHIEDEN 14.12.2026 (Maintainer, woertlich: "Entscheidungen: Wie empfohlen. Abenderinnerung kommt noch an"): A (Ausnahme >= 24 px plus Breitentest).
- [x] Umgesetzt: Ausnahme in `docs/ui-referenz.md`, Breitentest in
      `test_ui_paket.py` (25,8 px bei 320 px); Negativprobe Rand 40 px -> FEHL.

### T-0088 Restpunkte aus dem Review-Block (21.10.2026) -- **ERLEDIGT 14.12.2026**
- bewertung#4: Note 1 vom 18.08. (erfasst 04:26 Ortszeit, gemeint der 17.08.)
  im Live-Zustand unter Sperre (`zustandsdatei.aktualisiere`) auf den 17.08.
  umgebucht, am 18.08. `bewertung_korrektur` vermerkt. Geprueft: nur die
  Bewertungsfelder beider Abende geaendert, Bilanz fuehrt 17.08. mit Note 1.
- Tippziele -> T-0099, Cache-Teilung Nachtlauf -> T-0100 (je Vorlage),
  Q-Neumessung -> T-0101 (mit Zwischenstand).

### T-0098 Home-Pfad aus den plist-Vorlagen (09.12.2026) -- **ERLEDIGT 09.12.2026**

Die vier Vorlagen in `betrieb/` trugen den Home-Pfad des Maintainers (public
Repo). Jetzt Platzhalter `BENUTZER` im Home-Pfad, README-Dateitabelle sagt, dass er
vor dem Installieren ersetzt wird. Installierte Kopien in
`~/Library/LaunchAgents` unveraendert. `test_logbuch.py` und
`test_lauffenster.py` gruen, `plutil -lint` ok. Der alte Pfad bleibt in der
Historie.

### 21.11.2026 &mdash; Maintainer-Freigaben aus dem Aufraeumlauf

- T-0091 (Teil): pre-push-Guard fail-closed bei technischem Fehler, Test
  `skripte/test_push_guard.py` (9 Pruefungen, Wegwerf-Remote). Rest offen.
- T-0094 (Teil): `wn3.py` ohne Vorgabe `gardena-wetter`, Abrechnungsprojekt
  Pflicht (`--projekt`/`WN3_PROJEKT`). Rest offen.
- T-0092 (Teil): Rueckfall Pass-2-Deckel 200 = Betriebswert. Rest offen.

### 21.11.2026 &mdash; Aufraeumlauf (Branch `aufraeumen-fable-2026-11`)

Lesepass ueber den ganzen Code, Befunde nachgemessen, belegbare behoben;
alles andere steht als T-0090 bis T-0096 im Backlog. Jede Aenderung lief vor
dem Commit durch `.claude/skills/verify` (Bau im Sandkasten + alle Tests),
jeder Fix hat eine Negativprobe im Wegwerf-Worktree.
- verify-Skill: ein Befehl baut die Seiten aus einem Schnappschuss der
  Betriebsdaten und faehrt alle Tests, ohne Netz und ohne Push.
- Fehler: "EIN ABENDE" auf der Prognoseseite; ein Ort ohne `name` kippte alle
  Bewertungsseiten (KeyError); eine ntfy-Nachricht ohne `time` oder eine
  JSON-Zeile, die kein Objekt ist, riss den Notenabruf ab und verwarf die
  guten Noten derselben Antwort; `ablation.py` druckte bei leerer Menge
  nichts statt "-".
- Tests: `test_phantomnullen` pruefte eine Kopie des Klimatologie-Rumpfs
  (blieb gruen, wenn der Riegel in `klimatologie.py` fehlte) - jetzt
  `klimatologie.buche_abend()` selbst; eine immer wahre Pruefung in
  `test_zustandsdatei` entfernt; `test_seiten` meldet eine fehlende Seite
  als Pruefzeile.
- Toter Code: drei Funktionen ohne Aufrufer, zehn ungenutzte Importe,
  `skripte/ueber_nacht.sh`, der nie gelesene Schluessel `stufe_neu`.
- Dopplungen im Seitenbau zusammengelegt (`schnitt.py`, Farbmischung und
  Tokenzugriff in `tokens.py`); die erzeugten Seiten und SVGs sind byteweise
  gleich geblieben.
- Kommentare, Docstrings und README-Tatsachen an den Code angeglichen
  (Syntaxbaum ohne Docstrings unveraendert).
- Teststand: 917 Python-Pruefungen in 31 Dateien + 64 JS gruen.

### 13.10.2026 &mdash; Gesamtreview umgesetzt (T-0074 bis T-0087)

Bericht `docs/review-2026-10-09.md`, Entscheidungen `docs/entscheidungen-2026-10-09.md`.
Bloecke unveraendert aus Next/Backlog hierher verschoben; offene Restpunkte stehen in den
jeweiligen Stand-Zeilen.

### T-0074 Abruf inkrementell und gedeckelt (Kontingent) - aus Review 09.10.2026
Seit 16.09. gelangen 18 von 76 Fensterlaeufen; an 13 von 38 Abenden seit 01.09.
fehlt der Abendlauf. Ein 429 (Stunde/Tag) verwirft alles Geholte, jeder
stuendliche Nachhol-Tick zahlt Pass 1 und Pass 2 erneut. Der Lauf wuchs von 217
auf 378-383 Ortsabrufe, getrieben vom saisonalen Abstand Sonnenuntergang zu
Modellschritt (Spitze Anfang Oktober, wieder Maerz/Juni), Pass 2 ohne Deckel.
Befunde alarm#1, #2, #3, #4, #10, #12, tests#6 in `docs/review-2026-10-09.md`.
- Blockcache je Modelllauf/Variablen/Zellen: ein Retry holt nur Fehlendes.
- Nach "Hourly" Sperrvermerk bis zur vollen Stunde, nach "Daily" bis 00 UTC,
  im Zustand; Ticks davor beenden sich ohne Abruf.
- Obergrenze fuer Pass 2 mit lauter Logzeile; Kostenzahlen in README, STATE
  (Abschnitt Kontingent, "Memberzahl multipliziert NICHT") und alarm.py auf die
  Messung bringen.
- Akzeptanz: Verhaltenstest "429 mitten in Pass 2, Folge-Tick holt nur die
  fehlenden Bloecke", mit Negativprobe je Waechter.
- Stand 09.10.2026: umgesetzt - Blockcache je Modelllauf
  (`daten/cache/abruf/`), Kontingentsperre im Zustand (`_kontingent`),
  Pass-2-Deckel `pass2_max_zellen` = 320, eigenes Wartebudget fuer
  Minutenlimit/concurrent; Test `skripte/test_kontingent.py` mit 18
  Negativproben (Commit c493481).
- Stand 09.10.2026: umgesetzt - Gate-Nachbesserung: Cacheschluessel traegt
  jetzt auch den UTC-Abruftag (`daten/cache/abruf/<Modelllauf>/<JJJJMMTT>/`),
  weil Open-Meteo die Zeitachse ohne Startdatum am Abruftag beginnt; derselbe
  Modelllauf nach Mitternacht UTC haette sonst den Windblock vom Vortag
  bekommen. Test h) in `test_kontingent.py` (Folgecommit zu c493481).
- STATE.md (Abschnitt Kontingent) sagte "Die Memberzahl multipliziert NICHT" -
  widerspricht README/alarm.py und dem Log (alarm#3); am 09.10.2026 mit einem
  datierten Hinweis versehen (Formel ungeklaert). Der Done-Block "Kontingent vollstaendig vermessen" ("210.000
  im Monat - es passt") beruht auf 216 Ortsabrufen; er bleibt als
  Zeitdokument stehen, gueltig ist README "Was die Grenze kostet". Die
  Gewichtung selbst bleibt ungemessen (alarm#4).
Stand 11.10.2026: Pass-2-Deckel von 320 auf 120 gesenkt (Maintainer, Commit 11b2e25) - ein
voller Lauf kostete 5.900 Einheiten (Member zaehlen mit) und passte weder in eine
Stunde noch zweimal in einen Tag; der Waechter (T-0075) hatte die Seite am 10.10. als
31,7 h alt gemeldet. Wirkung an den naechsten Tagen im alarm.log pruefen.
Stand 13.10.2026: Deckel auf 200 angehoben - mit 120 liefen 11.-13.10. alle Laeufe
durch, aber schon der uebernaechste Abend verlor die Advektion; 200 = 4.160 Einheiten
je Lauf, zwei Laeufe 8.320. Seit 11.10. kein Kontingentabbruch, Waechter gruen.

### T-0075 Ausfall sichtbar machen (ergaenzt T-0040) - aus Review 09.10.2026
Kein Melder; `last exit code` wird vom naechsten Leerlauf-Tick mit 0
ueberschrieben; ein Waechter auf dem Mac faellt mit dem Mac aus. Der
Altersstreifen entsteht nur beim Bauen - Mac ganz aus heisst alte Seite ohne
Warnung. Befunde alarm#5, #6, #8, seiten#1, betrieb#3, tests#10.
- Seite traegt den Abrufzeitpunkt maschinenlesbar, ein kleines Skript
  vergleicht ihn mit der Uhr der Betrachter:innen.
- Waechter AUSSERHALB des Macs (Mac-Ausfall ist die haeufigste Ursache).
- Ein Lauf ohne ein einziges Ergebnis darf nicht als Erfolg gebucht werden
  (alarm#8); die Nachtluecke nach zwei gescheiterten Laeufen entscheiden
  (alarm#6).
Stand 09.10.2026: umgesetzt - Lauf ohne Ergebnis wird nicht gebucht (Exit 1,
leere Bloecke nicht gecacht, Wind paarweise, Abend ohne Wind uebersprungen);
Seite traegt `streulicht-geholt` und prueft ihr Alter im Browser; Waechter
`.github/workflows/waechter.yml` auf GitHub (bb686b7). Offen: Secret
`NTFY_WAECHTER` (Maintainer), alarm#6 Nachtluecke nicht entschieden.

### 09.10.2026 &mdash; Aus Doing und Next hierher verschoben (Review architektur#1, T-0082)

Inhalt unveraendert, nur die Ueberschriftsebene ist tiefer. T-0006 war
entschieden (Antwort NEIN), T-0003 steht oben als erledigt (20.08.2026) und
der Doing-Entwurf ist ueberholt, T-0014 laeuft laut `skripte/alarm.py`
(`member_liste`, Zwei-Pass-Advektion) und laut Done-Bullet "E2 gebaut".

#### T-0006 Ablation 3-Schicht gegen niveauaufgeloest
**GERECHNET 14.08.2026, Antwort: NEIN (Befund 31).** rho = +0.697
[0.499, 0.826], Top-15-%-Ueberlappung 4 von 6, Verteilungen verschoben.
s\* muss bei einem Wechsel neu hergeleitet werden. **Sommerfenster am selben
Abend nachgeholt** (01.06.-12.07.2023, 8 Ereignisse): dort rho = +0.504 und
nur 1 von 6 Spitzenabenden gemeinsam. Mit s\* = 0.7065 loest die 3-Schicht
dreimal aus, die niveauaufgeloeste kein einziges Mal - ihr Maximum (0.488)
liegt unter der Schwelle. Fuer gleiche Rate braeuchte es dort s\* ~ 0.4224.
Historisch: `historical-forecast-api` war frei.
**Vorher war das Skript verzerrt** — es zaehlte Abende ohne Daten als 0.0,
wo BEIDE Verfahren uebereinstimmen, was rho nach oben trieb und damit genau
auf 'die Rangfolgen fallen zusammen' zeigte. Behoben, siehe Befunde 27b.
Load-bearing: s\* UND der Betrieb laufen beide auf der 3-Schicht-Variante
(`alarm.py` importiert `sonnen.score`, siehe Modulkopf dort). Hier stand bis
zum 23.08.2026 "der Betrieb laeuft niveauaufgeloest" - das war falsch und hat
die Dringlichkeit dieses Tasks ueberzeichnet. Richtig ist: die Rangfolgen
entscheiden, ob s\* beim geplanten WECHSEL uebertragbar waere, nicht ob der
laufende Betrieb einen falschen Schwellwert benutzt.

**VERMERK 23.08.2026 zur Lueckenbehandlung (Entscheidung: NICHT neu
rechnen).** Die Zahlen oben sind unter ASYMMETRISCHER Lueckenbehandlung
entstanden: `ablation.py:173` verwarf schon immer Abende, bei denen eine der
beiden Varianten `detail is None` lieferte - aber `score_niveaus` gab bei
einer TEILluecke (Daten nur im Nahbereich) noch ein Detail zurueck, wo
`score` verwarf. Solche Abende blieben also in der Stichprobe, mit einem
ueberhoehten Niveaus-Wert. Seit T-0054 verwerfen beide gleich.

Wie viele Abende das in den ERA5-Daten 2022-2025 betrifft, ist **nicht
gemessen** - der historische Abruf kostet Kontingent. Nicht neu gerechnet,
weil die Richtung des Fehlers gegen die Antwort spricht, nicht fuer sie: ein
ueberhoehter Niveaus-Wert bei Teilluecken konnte zufaellig mit der
3-Schicht-Variante uebereinstimmen und rho damit nach OBEN ziehen. Das
gemessene rho ist also eher eine Obergrenze, und mit +0.697 bzw. +0.504 im
Sommerfenster liegt schon die Obergrenze weit unter jeder Wechselschwelle.
Die Antwort "NEIN" wird durch den Fix fester, nicht wackliger.

Wer den Wechsel doch ernsthaft erwaegt, rechnet vorher neu - dann aber mit
der heutigen Fassung beider Scorer, und der Vermerk hier faellt weg.
- [ ] Spearman rho und Top-15-%-Ueberlappung ueber 42 Abende

**NACHTRAG 09.10.2026 (Review physik#13 / methodik#F1; Original oben
unveraendert):** `sonnen/score_niveaus.py` mittelt Term A UNGEWICHTET ueber
die Nahpunkte (= GEWICHTUNG "punkt"), `sonnen/score.py` rechnet seit dem
14.08.2026 raumwinkelgewichtet. Die Ablation verglich damit zwei verschieden
gewichtete Scores. Neu gerechnet im Review mit raumwinkelgewichtetem Term A:
Sommer rho +0.690 (statt +0.504), Niveau-Maximum im Sommer 0.808 (statt 0.488,
also ein Abend >= s*, 3-Schicht loest 2-mal aus, nicht 3-mal), Herbst rho
+0.651 (statt +0.697), Top-6 bleibt 4/6 bzw. 1/6. "Kein einziger Abend",
"zwei Massstaebe" und "s* ~ 0.4224" tragen bezueglich der Gewichtung nicht
(0.4224 ist der dritthoechste Niveau-Wert; fuer gleiche Rate ergibt sich
0.511). Die **Kernaussage NEIN haelt**. Auch "rho eher Obergrenze / NEIN wird
fester" (Vermerk 23.08.) gilt nur mit dieser Einschraenkung. Auf den
Live-Betrieb ohne Einfluss; `icond2_test.py` erbt dieselbe Mittelung.

#### T-0003-alt (ueberholt) Taegliche Ensemble-Archivierung &mdash; Entwurf aus Doing
Das Ensemble-Archiv reicht nur 93 Tage zurueck und wandert. Ein Cron, der
nichts tut ausser den Tagesabzug wegschreiben. Haengt an keiner Entscheidung.
- [ ] ECMWF ENS, native 3-h-Schritte, Fanpunkte, taeglich nach dem 00z-Lauf

#### T-0014 Score pro Member und Zwei-Pass-Advektion verdrahten
Die Score-Formeln stehen (`sonnen/score_niveaus.py`), es fehlt die
Betriebsschleife: pro Member rechnen (nie aus Mittelfeldern, Jensen), Felder
semi-Lagrangesch auf die Sonnenuntergangszeit advehieren.

