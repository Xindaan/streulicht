"""T-0102: Die Bilanz rechnet Trefferquote, Alarmrate und Rangkorrelation.

Geprueft wird das Ergebnis an kleinen Faellen, deren Sollwerte von Hand oder
aus Tabellen stammen, nicht aus dem Code:

  A  Statistik: Wilson (Tabellenwert 1 von 2), Band einer Binomialsumme,
     Spearman mit Gleichstand.
  B  Archiv: welcher Lauf gilt fuer welchen Abend.
  C  Kennzahlen: Treffer = Note >= 4, "nicht gesehen" zaehlt nicht, heute
     zaehlt nicht, Erwartung aus der Monatsklimatologie.
  D  Seite: ohne Faelle "noch offen", mit Faellen Zahl, Nenner und Band.

Lauf:  .venv/bin/python3 skripte/test_bilanz.py
"""
import json
import os
import shutil
import sys
import tempfile
from datetime import date, datetime, timezone

BASIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASIS, "skripte"))
sys.path.insert(0, BASIS)

import bilanz  # noqa: E402
import bisher  # noqa: E402

fehler = []


def pruefe(bedingung, was):
    print("   %s %s" % ("ok  " if bedingung else "FEHL", was))
    if not bedingung:
        fehler.append(was)


def nahe(a, b, tol=5e-4):
    return abs(a - b) <= tol


print("A. Statistik")
u, o = bilanz.wilson(1, 2)
pruefe(nahe(u, 0.0945) and nahe(o, 0.9055), "Wilson 1 von 2: %.4f-%.4f" % (u, o))
u, o = bilanz.wilson(0, 10)
pruefe(u == 0 and nahe(o, 0.2775), "Wilson 0 von 10: %.4f-%.4f" % (u, o))
pruefe(bilanz.wilson(0, 0) is None, "Wilson ohne Faelle: keine Zahl")
# Binomial(10; 0,5): P(<=1) = 0,0107, P(<=2) = 0,0547, P(<=7) = 0,945, P(<=8) = 0,989
pruefe(bilanz.band_summe([0.5] * 10) == (2, 8),
       "Band Binomial(10; 0,5): %s" % (bilanz.band_summe([0.5] * 10),))
pruefe(bilanz.band_summe([0.0] * 5) == (0, 0) and bilanz.band_summe([1.0] * 5) == (5, 5),
       "Band ohne Streuung: 0 bzw. alle")
pruefe(bilanz.raenge([3, 1, 3, 2]) == [3.5, 1.0, 3.5, 2.0],
       "Gleichstand bekommt den mittleren Rang")
# Raenge y = 2 1 4 3 5: Summe d^2 = 4, rho = 1 - 6*4/(5*24) = 0,8
rho, u, o = bilanz.spearman([1, 2, 3, 4, 5], [2, 1, 4, 3, 5])
pruefe(nahe(rho, 0.8), "Spearman von Hand: %.3f" % rho)
# atanh(0,8) = 1,0986; Fehler sqrt(1,32/2) = 0,8124; Band 1,0986 -/+ 1,5923
pruefe(nahe(u, -0.4574, 2e-3) and nahe(o, 0.9909, 2e-3),
       "Band dazu: %.3f bis %.3f" % (u, o))
pruefe(bilanz.spearman([1, 2, 3, 4], [1, 2, 3, 4]) is None
       and bilanz.spearman([0] * 6, [1, 2, 3, 4, 5, 1]) is None,
       "zu wenige Paare oder konstante Prognose: keine Zahl")

print("B. Archiv")
AB = datetime(2026, 9, 4, 14, 50, tzinfo=timezone.utc)


def lauf(geholt, abende):
    return {"geholt": geholt, "schwelle_score": 0.7, "abende": {
        t: {"p": p, "median": m, "stunde_utc": 17.0,
            "member": [{"s": m}, {"s": m}, None]} for t, p, m in abende}}


ordner = tempfile.mkdtemp(prefix="bilanz_")
meldungen = []
try:
    for name, inhalt in {
            # vor der Advektionskorrektur: zaehlt nicht
            "2026-09-04_morgens.json": lauf("2026-09-04T09:20+00:00",
                                            [("2026-09-04", 0.9, 0.9)]),
            "2026-09-09_abends.json": lauf("2026-09-09T14:00+00:00",
                                           [("2026-09-10", 0.1, 0.1),
                                            ("2026-09-11", 0.6, 0.8)]),
            "2026-09-10_abends.json": lauf("2026-09-10T14:00+00:00",
                                           [("2026-09-10", 0.2, 0.2)]),
            # nach Sonnenuntergang (17 UTC) des 10.: gilt nur fuer den 12.
            "2026-09-10_vonhand.json": lauf("2026-09-10T18:00+00:00",
                                            [("2026-09-10", 0.99, 0.99),
                                             ("2026-09-12", 0.3, 0.3)]),
    }.items():
        with open(os.path.join(ordner, name), "w") as f:
            json.dump(inhalt, f)
    with open(os.path.join(ordner, "2026-09-11_abends.json"), "w") as f:
        f.write('{"geholt": "2026-')
    prog = bilanz.letzte_prognosen(ordner, AB, meldungen.append)
finally:
    shutil.rmtree(ordner, ignore_errors=True)
pruefe(sorted(prog) == ["2026-09-10", "2026-09-11", "2026-09-12"],
       "Laeufe vor der Advektionskorrektur zaehlen nicht")
pruefe(prog["2026-09-10"]["p"] == 0.2,
       "der letzte Lauf VOR Sonnenuntergang gilt (p = %s)" % prog["2026-09-10"]["p"])
pruefe(prog["2026-09-11"]["scores"] == [0.8, 0.8], "fehlende Member fallen weg")
pruefe(len(meldungen) == 1 and "2026-09-11_abends.json" in meldungen[0],
       "kaputte Archivdatei: gemeldet, der Rest steht")

print("C. Kennzahlen")
# September: 1 von 4 Abenden >= 0,7; Oktober: 2 von 4.  80. Perzentil bei 0,9.
KLIMA = {"2022-09-01": {"s": 0.1}, "2022-09-02": {"s": 0.2},
         "2022-09-03": {"s": 0.3}, "2022-09-04": {"s": 0.8},
         "2022-10-01": {"s": 0.1}, "2022-10-02": {"s": 0.2},
         "2022-10-03": {"s": 0.7}, "2022-10-04": {"s": 0.9}}


def prognose(p, m):
    return {"geholt": AB, "p": p, "median": m, "scores": [m] * 3, "schwelle": 0.7}


PROG = {"2026-09-10": prognose(0.6, 0.80), "2026-09-11": prognose(0.7, 0.85),
        "2026-09-12": prognose(0.0, 0.10), "2026-09-13": prognose(0.0, 0.10),
        "2026-10-01": prognose(0.0, 0.95),
        "2026-10-02": prognose(0.0, 0.20), "2026-10-03": prognose(0.8, 0.90),
        "2026-10-05": prognose(0.0, 0.30)}
ZUSTAND = {
    "abende": {"2026-08-20": {"bewertung": 4},      # ohne gueltige Prognose
               "2026-09-10": {"bewertung": 4},      # Alarm, Treffer
               "2026-09-11": {"bewertung": 3},      # Alarm, kein Treffer
               "2026-09-12": {"bewertung": 1},
               "2026-10-01": {"bewertung": 5},      # verpasst
               "2026-10-02": {"bewertung": 2},
               "2026-10-03": {"bewertung": 0},      # Alarm, nicht gesehen
               "2026-10-04": {"bewertung": "5"},    # unbrauchbar
               "2026-10-05": {"bewertung": None}},
    "alarme": {"2026-09-10": {}, "2026-09-11": {}, "2026-10-03": {},
               "2026-10-05": {}}}
b = bilanz.rechne(ZUSTAND, PROG, KLIMA, 0.5, date(2026, 10, 5))
pruefe((b["noten"], b["nicht_gesehen"]) == (6, 1),
       "6 gueltige Noten, 1 nicht gesehen, Unbrauchbares keins von beiden")
pruefe((b["alarme"], b["alarm_noten"], b["treffer"]) == (3, 2, 1),
       "Treffer ist Note >= 4: 1 von 2 bewerteten, 3 vergangene Alarme (%s)"
       % ((b["alarme"], b["alarm_noten"], b["treffer"]),))
pruefe(b["verpasst"] == 1, "Note 5 ohne Alarm ist verpasst; vor der Korrektur nicht")
pruefe((b["abende"], b["alarme_dabei"]) == (7, 3), "der heutige Abend zaehlt nicht")
pruefe(nahe(b["erwartet"], 4 * 0.25 + 3 * 0.5),
       "Erwartung je Monat: 4 x 1/4 + 3 x 2/4 = %.2f" % b["erwartet"])
pruefe(b["je_stufe"] == {"selten": [0, 0, 1, 1, 0], "auffaellig": [0, 0, 0, 0, 1],
                         "unauffaellig": [1, 1, 0, 0, 0]},
       "Noten je Stufe: %s" % b["je_stufe"])
# Median 0,80 0,85 0,10 0,95 0,20 gegen 4 3 1 5 2: Raenge 3 4 1 5 2 gegen 4 3 1 5 2
pruefe(b["paare"] == 5 and nahe(b["rang"][0], 0.9),
       "Rangkorrelation ueber 5 Paare: %.2f" % b["rang"][0])

print("D. Seite")
h = bisher.bilanz_html(b)
pruefe("50&nbsp;%" in h and "1 von 2 bewerteten" in h and "9 bis 91&nbsp;%" in h,
       "Trefferquote mit Nenner und Band")
pruefe("w&auml;ren 2,5 zu erwarten" in h, "erwartete Alarme stehen da")
leer = bilanz.rechne({}, {}, KLIMA, 0.5, date(2026, 10, 5))
h = bisher.bilanz_html(leer)
pruefe(h.count("noch offen") == 2 and "Noch kein Alarm" in h
       and "0&nbsp;%" not in h, "ohne Faelle keine Quote, sondern noch offen")
nur_alarm = bilanz.rechne({"alarme": {"2026-09-10": {}}}, PROG, KLIMA, 0.5,
                          date(2026, 10, 5))
pruefe("1 Alarmabend, davon keiner mit Note" in bisher.bilanz_html(nur_alarm),
       "Alarm ohne Note: benannt statt 0 %")
pruefe(bisher._rho(-0.264) == "&minus;0,26" and bisher._rho(-0.001) == "0,00",
       "Vorzeichen der Korrelation")

print()
if fehler:
    print("FEHLGESCHLAGEN: %d" % len(fehler))
    sys.exit(1)
print("alles in Ordnung")
