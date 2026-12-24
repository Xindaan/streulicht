# Entscheidungsvorlagen 22.12.2026

Kurzform: Frage · Optionen · Empfehlung. **Entschieden vom Maintainer am
24.12.2026: beide wie empfohlen, jeweils A.**

## 1. Passt das Erfolgskriterium zur neuen Fragelast? (T-0105)

**Entscheidung: A**, mindestens 70 gueltige Noten bis 30.06.2027, darunter alle
Alarmabende; zwei Stichprobenabende je Woche bleiben.

**Frage:** Das Kriterium verlangt 100 gesehene, bewertete Abende bis
30.06.2027. Heute sind es 29, es fehlen 71. Seit T-0105 wird an gewoehnlichen
Abenden nur noch zweimal je Woche gefragt. Reicht das?

**Faktenlage:** Vom 23.12.2026 bis 30.06.2027 sind es 190 Abende. Rund 37 davon
duerften "auffaellig" oder "selten" werden (20 % der Klimatologie Januar bis
Juni; seit September gemessen 18 %), dazu rund 43 Stichprobenabende: etwa 80
Fragen. Fuer 71 gueltige Noten muessten 89 % beantwortet UND gesehen sein. Von
August bis Oktober, bei taeglicher Frage, waren es 37 % (76 Abende, 38
Antworten, davon 28 gesehen).

| | Was | Preis |
|---|---|---|
| A | Zwei Abende lassen, Kriterium auf 70 gueltige Noten senken, "darunter alle Alarmabende" bleibt | 41 weitere Noten aus rund 80 Fragen (51 %); breitere Unsicherheit in der Bilanz |
| B | Vier Abende je Woche, Kriterium bleibt bei 100 | rund 124 Fragen, 57 % muessten gueltig beantwortet werden; mehr leise Meldungen |
| C | Nichts aendern | das Kriterium wird voraussichtlich verfehlt |

**Empfehlung: A.** Die Trefferquote haengt an den Alarmabenden, und die werden
jetzt immer und hoerbar gefragt; zusaetzliche gewoehnliche Abende verbessern sie
nicht. **Kippt, wenn** dir vier Fragen je Woche nichts ausmachen, dann B
(`bewertung_tage_pro_woche` auf 4).

## 2. Welche Monate setzt der Vormittagslauf aus? (T-0106)

**Entscheidung: A**, November bis Januar.

**Frage:** Entschieden war "im Winter aussetzen", und zwar in den Monaten, in
denen er auf dem 18z-Lauf des Vortags rechnet. Das tut er aber in jedem Monat
(93 von 97 Laeufen vom 21.08. bis 21.12.2026). Welche Monate gelten?

**Faktenlage:** Gebaut ist der Abstand zum Abendlauf: liegt er im ganzen Monat
bei hoechstens 4 h, faellt der Vormittagslauf aus. Das trifft November, Dezember
und Januar (2,5 bis 3,5 h). Folge: ein Alarm fuer denselben Abend kommt dort
erst rund 2,5 h vor Sonnenuntergang. Der Alarm am 18.12.2026 kam vom
Vormittagslauf, 5,5 h vorher.

| | Was | Preis |
|---|---|---|
| A | November bis Januar aussetzen (eingebaut) | Alarm im Winter rund 3 h spaeter |
| B | Nicht aussetzen (`lauf_morgens_pause_monate` leer) | ein Rechenlauf mehr je Wintertag |

**Empfehlung: A.** Der Abendlauf rechnet auf frischeren Daten, und 2,5 h reichen
fuer einen Weg innerhalb der Stadt. **Kippt, wenn** du im Winter laengeren
Vorlauf fuer eine Fahrt brauchst, dann B; ein Wert in `konfig.json`, kein Umbau.
