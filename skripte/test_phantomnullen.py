"""T-0060: eine Datenluecke darf nicht als Score 0.0 in die Klimatologie.

`score()` liefert `(s, detail)`.  `detail is None` heisst "nicht auswertbar",
der Score ist dann 0.0.  Wer nur `[0]` nimmt, verwandelt eine Luecke still in
eine Null - und die verschiebt die Verteilung, aus der s* = 0.7065 kommt.

Die Pruefungen fuer den Aufloesungstest (ICON-D2) liegen mit ihm im Archiv:
archiv/test_phantomnullen.py.

Ob die vorliegenden Klimatologie-Dateien frei von Phantomnullen sind, ist eine
Frage an die Betriebsdaten, nicht an den Code: das prueft verify.py.

Lauf:  python3 skripte/test_phantomnullen.py
"""
import os
import sys

BASIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASIS, "skripte"))
sys.path.insert(0, BASIS)

fehler = []


def pruefe(bed, text):
    print("   %s  %s" % ("ok  " if bed else "FEHL", text))
    if not bed:
        fehler.append(text)


print("T-0060  Datenluecken werden nicht zu Nullen")
print("\n1. Klimatologie: buche_abend() verwirft den Abend")
# Aus dieser Verteilung kommt s* = 0.7065.
# Eine Phantomnull sitzt am UNTEREN Ende und verschiebt die Perzentile -
# ein Abend ohne Daten wuerde den Schwellwert mitbestimmen, den er nie
# gesehen hat.  Ausgefuehrt wird klimatologie.buche_abend() selbst - der
# Rumpf, den main() je Abend aufruft -, nicht eine Kopie davon.  Der Import
# hat keine Nebenwirkung (main() laeuft nur unter __main__).
import klimatologie                                           # noqa: E402
from sonnen.score import score as score3                     # noqa: E402

leer, ohne = {}, []
klimatologie.buche_abend(leer, ohne, "tag", lambda d, dv, schicht: None)
pruefe(not leer and ohne == ["tag"],
       "ein Abend ohne Daten landet NICHT als 0.0 in der Klimatologie")
voll_hole = lambda d, dv, schicht: 0.9                        # noqa: E731
voll, ohne2 = {}, []
klimatologie.buche_abend(voll, ohne2, "tag", voll_hole)
pruefe(bool(voll) and not ohne2,
       "ein belegter Abend landet weiterhin drin (S = %.4f)"
       % voll["tag"]["s"])
pruefe(voll["tag"]["s"] == score3(voll_hole)[0],
       "und behaelt den Wert, den sonnen.score.score liefert (%.4f)"
       % score3(voll_hole)[0])

print()
if fehler:
    print("FEHLGESCHLAGEN: %d" % len(fehler))
    raise SystemExit(1)
print("alle Pruefungen bestanden")
