"""T-0060: eine Datenluecke darf nicht als Score 0.0 in die Klimatologie.

`score()` liefert `(s, detail)`.  `detail is None` heisst "nicht auswertbar",
der Score ist dann 0.0.  Wer nur `[0]` nimmt, verwandelt eine Luecke still in
eine Null - und die verschiebt die Verteilung, aus der s* = 0.7065 kommt.

Die Pruefungen fuer den Aufloesungstest (ICON-D2) liegen mit ihm im Archiv:
archiv/test_phantomnullen.py.

Lauf:  python3 skripte/test_phantomnullen.py
"""
import json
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

print("\n2. Die vorliegenden Klimatologien sind nicht betroffen")
# Ohne diese Messung waere der Fix eine Behauptung ueber s*.  `schirm: null`
# markiert genau die Faelle, in denen det None war.
import glob                                                   # noqa: E402
dateien = sorted(glob.glob(os.path.join(BASIS, "daten",
                                        "score_berlin_g0.5_*.json")))
pruefe(bool(dateien), "es liegen Klimatologie-Dateien vor (%d)" % len(dateien))
betroffen = {}
for f in dateien:
    d = json.load(open(f))
    n = sum(1 for e in d.values()
            if isinstance(e, dict) and e.get("schirm") is None)
    if n:
        betroffen[os.path.basename(f)] = n
pruefe(not betroffen,
       "keine einzige traegt eine Phantomnull (%s) - s* ist nicht betroffen"
       % (betroffen or "0 in allen %d" % len(dateien)))

print()
if fehler:
    print("FEHLGESCHLAGEN: %d" % len(fehler))
    raise SystemExit(1)
print("alle Pruefungen bestanden")
