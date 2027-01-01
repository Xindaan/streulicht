"""Abgleich von Advektion, Kontrolllauf, oberem Median und echten Nullen."""
from unittest.mock import patch

import alarm

punkt = (10, 0)
info = {"schritt": 1, "punkte": {punkt: (50.0, 10.0)}}
basis = alarm.zelle(50.0, 10.0)
karte = {(0, s, punkt): s for s in alarm.SCHICHTEN}
feld = {basis: {}}
for n, s in enumerate(alarm.SCHICHTEN):
    name = "cloud_cover_" + s
    feld[s] = {name: [1, 0], name + "_member01": [1, 70 + n],
               name + "_member02": [1], name + "_member03": [1, None]}
    feld[basis][name] = [1, 100]


def probe(wind, abruf=feld):
    def stichprobe(hole):
        return [hole(*punkt, s) for s in alarm.SCHICHTEN]

    with patch.object(alarm, "score", stichprobe):
        return alarm.werte_abend(0, info, {"advektion": wind},
                                 ["", "01", "02", "03", "04"], karte, abruf)


werte, seite = probe(True)
oben = {s: 70 + n for n, s in enumerate(alarm.SCHICHTEN)}
if not (seite == {"100/20": oben}):
    raise AssertionError("oberer Median pro Schicht")
print("ok  oberer Median pro Schicht")
if not (werte[0] == [0.0] * len(oben)):
    raise AssertionError("Kontrolllauf enthaelt echte Nullen")
print("ok  Kontrolllauf enthaelt echte Nullen")
if not (werte[1] == [v / 100 for v in oben.values()]):
    raise AssertionError("versetzte Zellen")
print("ok  versetzte Zellen")
leer = [None] * len(oben)
if not (werte[2:] == [leer] * 3):
    raise AssertionError("kurze, leere und fehlende Zeitreihen")
print("ok  kurze, leere und fehlende Zeitreihen")
werte, seite = probe(False)
if not (seite == {"100/20": dict.fromkeys(oben, 100)}):
    raise AssertionError("Median ohne Advektion")
print("ok  Median ohne Advektion")
if not (werte == [[1.0] * len(oben)] + [leer] * 4):
    raise AssertionError("Kontrolle ohne Advektion")
print("ok  Kontrolle ohne Advektion")
if not (probe(True, {}) == ([leer] * 5, {"100/20": {}})):
    raise AssertionError("keine Messdaten")
print("ok  keine Messdaten")
