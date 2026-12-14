# Entscheidungsvorlagen 14.12.2026 (T-0088)

Kurzform: Frage · Optionen · Empfehlung. Antworten bitte in TASK.md bei der
genannten Task-ID eintragen.

## 1. Tippziele der Abendachse (T-0099)

**Frage:** Die UI-Referenz verspricht 44 px Tippflaeche. Die Abendachse hat
elf Abende auf 339 px (375-px-Telefon) bzw. 284 px (320 px): je Spalte 31
bzw. 26 px breit, 200 px hoch. Elf mal 44 px sind 484 px - in der Breite
geht das geometrisch nicht. Was soll gelten?

**Faktenlage:** WCAG 2.2 verlangt in Stufe AA (2.5.8) mindestens 24 x 24 px,
44 px ist Stufe AAA (2.5.5) bzw. Apples Empfehlung. 31 x 200 und 26 x 200
erfuellen AA. Die Achse ist zusaetzlich per Tastatur bedienbar (T-0080).

| | Was | Preis |
|---|---|---|
| A | Ausnahme in `docs/ui-referenz.md` festschreiben: Achse >= 24 px breit (AA), volle Hoehe als Tippflaeche; dazu ein Test, der die Mindestbreite bei 320 px prueft | 30 min, Referenz bekommt eine Ausnahme |
| B | Achse auf dem Telefon waagrecht scrollbar, Spalten 44 px | 2-3 h; nicht alle elf Abende auf einen Blick, das war der Sinn der Achse |
| C | Auf dem Telefon nur sieben Abende zeigen | 1 h; die Tendenz-Abende 8-11 fallen weg |
| D | Nichts tun | Referenz und Seite widersprechen sich weiter |

**Empfehlung: A.** Die Achse lebt davon, alle Abende nebeneinander zu
zeigen; 31 x 200 px ist gross genug fuer einen Daumen, der Fehltipp kostet
nur eine andere Auswahl, keine Note. **Kippt, wenn** du auf dem Telefon
tatsaechlich danebentippst.

## 2. Nachtlauf: Startzeit (T-0100)

**Frage:** Soll der Nachhol-Lauf nach einem Ausfalltag statt um 02:20 erst
dann starten, wenn der 18z-Lauf des Vortags verfuegbar ist (ab ca. 04:20)?

**Faktenlage** (gezaehlt in `daten/alarm.log` und `alarm.log.1`, 09.10. bis
14.12.2026): Der 18z-Lauf des Vortags erschien in 62 von 62 Tagen fruehestens
um 04:20 Ortszeit (38x 04:20, 13x 05:20, 6x 06:20, 4x 07:20, 1x 09:20), nie
um 02:20 oder 03:20. Die zwei Nachtlaeufe (11.10., 25.11.) holten deshalb den
06z bzw. 12z, der Vormittagslauf danach den 18z: 0 Orte aus dem Blockcache,
jeder Nachtlauf kostete einen vollen Abruf zusaetzlich (der Vormittagslauf
danach holte 200 bzw. 87 Ortsabrufe neu). Die Cache-Teilung, auf die Option A vom 09.10.
hoffte, kommt mit 02:20 also nie zustande.

| | Was | Preis |
|---|---|---|
| A | Nachtfenster ab 05:20 statt 02:00 (nur nach Ausfalltag, wie bisher). Bekommt er den 18z, holt der Vormittagslauf alles aus dem Cache | 1 h + Test; Prognose nach Ausfall ~3 h spaeter als heute, aber ~5 h frueher als der Vormittagslauf; das Wecken um 02:00 muesste mitwandern |
| B | So lassen | ein voller Abruf mehr je Ausfalltag (zwei in neun Wochen) |
| C | Nachtlauf abschalten (`nachtlauf: false`) | Prognose nach Ausfalltag erst am Vormittag |

**Empfehlung: B.** Zwei Ausfalltage in neun Wochen machen den
Zusatzabruf billig; A spart ihn, verschiebt aber das Wecken und liefert die
Nachhol-Prognose spaeter. **Kippt, wenn** das Kontingent knapp wird
(Sperrzeilen im `alarm.log`) oder die Ausfalltage zunehmen - dann A.
