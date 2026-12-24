"""T-0060: eine Datenluecke darf nicht als Score 0.0 in die Statistik.

Beide Score-Varianten liefern `(s, detail)`.  `detail is None` heisst "nicht
auswertbar", der Score ist dann 0.0.  Wer nur `[0]` nimmt, verwandelt eine
Luecke still in eine Null - und die geht als besonders unauffaelliger Abend
in den Mittelrang ein.  `ablation.py` vermeidet das ausdruecklich; in
`icond2_test.py` fehlte die Regel.

Der Deckungsfilter `--mindestdeckung` faengt das nur im Standardlauf ab: er
prueft die ROHDATEN, nicht die Auswertbarkeit des Scores.  Wer die Schwelle
senkt, um mehr Bloecke zu bekommen, holte sich die Phantomnullen herein.  Der
Test faehrt deshalb beide Schwellen gegen das echte `icond2_test.main()`.

Die Abende sind erfunden: je Block hat der Zielabend hohe Wolken nur ueber dem
Ort, die Kontrollen sind ringsum bedeckt.  Der richtige Mittelrang ist damit
von Hand bekannt: 1.0.  Die Messung am echten Cache steht in
`docs/befunde-e1.md`.

Lauf:  python3 archiv/test_phantomnullen.py
"""
import contextlib
import io
import json
import os
import re
import sys
import tempfile

BASIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASIS)

import icond2_test as it  # noqa: E402
from sonnen.score import DISTANZEN_KM, FAECHER_AZIMUTE  # noqa: E402

fehler = []


def pruefe(bed, text):
    print("   %s  %s" % ("ok  " if bed else "FEHL", text))
    if not bed:
        fehler.append(text)


def abend(schoen, schichten=True, druck=True):
    """Ein Cache-Eintrag.  Fehlende Gruppen stehen wie im Betrieb als None."""
    zellen = {}
    for d in DISTANZEN_KM:
        for dv in FAECHER_AZIMUTE:
            wolke = 80 if d <= 60 or not schoen else 0
            w = {"cloud_cover_low": 0 if schoen else 90,
                 "cloud_cover_mid": 0, "cloud_cover_high": wolke}
            w = {k: (v if schichten else None) for k, v in w.items()}
            for p in it.HOEHEN:
                hoch = p in it.SCHIRME_HPA and p <= 300
                w["cloud_cover_%dhPa" % p] = (
                    None if not druck else wolke if hoch
                    else 0 if schoen else 90)
            zellen["%.1f_%.1f" % (d, dv)] = {"w": w}
    return {"zellen": zellen}


def lauf(schwelle, bloecke):
    """main() ueber `bloecke` = Liste von [Zielabend, Kontrolle, Kontrolle]."""
    with tempfile.TemporaryDirectory() as d:
        cache = os.path.join(d, "daten", "roh_icond2")
        os.makedirs(cache)
        plan, era5 = {"ziel": [], "paare": {}}, {}
        for i, abende in enumerate(bloecke):
            namen = ["b%02d_%d" % (i, k) for k in range(len(abende))]
            plan["ziel"].append(namen[0])
            plan["paare"][namen[0]] = namen[1:]
            for k, (name, daten) in enumerate(zip(namen, abende)):
                era5[name] = {"s": 0.1 * k}         # Ziel immer am kleinsten
                with open(os.path.join(cache, name + ".json"), "w") as f:
                    json.dump(daten, f)
        for datei, inhalt in (("icond2_plan.json", plan),
                              ("score_berlin_g0.5_2015_2025.json", era5),
                              ("bewertung_maintainer.json", {})):
            with open(os.path.join(d, "daten", datei), "w") as f:
                json.dump(inhalt, f)
        alt = (it.BASIS, it.CACHE, sys.argv)
        it.BASIS, it.CACHE = d, cache
        sys.argv = ["icond2_test.py", "--mindestdeckung", str(schwelle)]
        puffer = io.StringIO()
        try:
            with contextlib.redirect_stdout(puffer):
                it.main()
        finally:
            it.BASIS, it.CACHE, sys.argv = alt
        return puffer.getvalue()


def mittelrang(ausgabe, abschnitt, verfahren):
    """Zahl aus dem genannten Abschnitt; None, wenn er nicht gerechnet ist."""
    for teil in ausgabe.split("\n=== ")[1:]:
        if teil.startswith(abschnitt) and "nicht gerechnet" not in teil:
            m = re.search(r"^\s+%s\s+([\d.]+)" % verfahren, teil, re.M)
            return float(m.group(1)) if m else None
    return None


GUT = [abend(True), abend(False), abend(False)]
OHNE_DRUCK = [abend(True), abend(False), abend(False, druck=False)]
LEER = [abend(True), abend(False), abend(False, schichten=False)]

print("T-0060  Datenluecken werden nicht zu Nullen\n")

print("1. Die erfundenen Abende sind, was sie sein sollen")
s_schoen, d_schoen = it.icon_3schicht(GUT[0])
s_grau, d_grau = it.icon_3schicht(GUT[1])
pruefe(d_schoen is not None and d_grau is not None and s_schoen > s_grau,
       "Zielabend %.3f ueber Kontrolle %.3f, beide mit Detail"
       % (s_schoen, s_grau))
pruefe(it.icon_niveaus(GUT[0])[1] is not None
       and it.icon_niveaus(GUT[0])[0] > it.icon_niveaus(GUT[1])[0],
       "auch im Niveaus-Verfahren")
pruefe(it.icon_niveaus(OHNE_DRUCK[2]) == (0.0, None)
       and it.icon_3schicht(LEER[2]) == (0.0, None),
       "die Luecken liefern (0.0, None) - genau die Phantomnull")

print("\n2. Ohne Luecken wird alles gerechnet (Gegenprobe)")
a = lauf(0.9, [GUT] * 12)
pruefe("Bloecke auswertbar: 12 von 12   (davon mit Druckflaechen: 12)" in a,
       "12 von 12 Bloecken, alle mit Druckflaechen")
pruefe(mittelrang(a, "AUFLOESUNG", "icon_3s") == 1.0
       and mittelrang(a, "AUFLOESUNG", "era5_3s") == 0.0
       and mittelrang(a, "NIVEAUS", "icon_niv") == 1.0,
       "Mittelraenge wie von Hand: icon_3s 1.0, era5_3s 0.0, icon_niv 1.0")

print("\n3. Drei Bloecke ohne Druckflaechen: Niveaus-Verfahren ohne sie")
BLOECKE = [GUT] * 11 + [OHNE_DRUCK] * 3
for schwelle in (0.9, 0.0):
    a = lauf(schwelle, BLOECKE)
    pruefe("auswertbar: 14 von 14   (davon mit Druckflaechen: 11)" in a,
           "Schwelle %.1f: alle 14 Bloecke bleiben, 11 mit Druckflaechen"
           % schwelle)
    pruefe(mittelrang(a, "NIVEAUS", "icon_niv") is None
           and mittelrang(a, "AUFLOESUNG", "icon_3s") == 1.0,
           "Schwelle %.1f: Niveaus nicht aus Phantomnullen gerechnet, "
           "3 Schichten unveraendert 1.0" % schwelle)
pruefe("0 Bloecke ganz verworfen, 3 nur ohne Niveaus-Verfahren" in a
       and "0 mit Datenluecken" in a,
       "der Bericht nennt die drei, obwohl der Rohdatenfilter 0 meldet")

print("\n4. Ein Block ohne die drei Schichten faellt ganz weg")
a = lauf(0.9, [GUT] * 12 + [LEER])
pruefe("12 von 13" in a and "1 mit Datenluecken" in a,
       "Schwelle 0.9: der Rohdatenfilter verwirft ihn")
a = lauf(0.0, [GUT] * 12 + [LEER])
pruefe("12 von 13" in a and "1 Bloecke ganz verworfen" in a,
       "Schwelle 0.0: der Score selbst verwirft ihn")

print()
if fehler:
    print("FEHLGESCHLAGEN: %d" % len(fehler))
    raise SystemExit(1)
print("alle Pruefungen bestanden")
