"""Regressionstest fuer archiv/grib2.py.

Beide geprueften Fehler waren an der Wolkenmaske UNSICHTBAR und fielen erst
am Oberkantenprodukt auf.  Genau deshalb baut der Test beide Produktformen
nach: ein Test, der nur mit der Maske laeuft, haette beide durchgelassen.

Die Nachrichten entstehen hier Byte fuer Byte nach der WMO-Spezifikation
(Edition 2, Gittervorlage 3.90, Packvorlage 5.0).  Liegen echte MSG-Produkte
in daten/satellit, laufen sie zusaetzlich; die Schlusszeile sagt, ob.

Lauf:  python3 archiv/test_grib2.py      (braucht numpy)
"""
import os
import struct
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from grib2 import (NichtUnterstuetzt, felder, pixel, vorzeichen_betrag,  # noqa: E402
                   werte, wert_bei)

BASIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fehler = []


def pruefe(b, text):
    print("   %s  %s" % ("ok  " if b else "FEHL", text))
    if not b:
        fehler.append(text)


# --- Nachrichten bauen -------------------------------------------------------

def sektion(nr, rumpf):
    return struct.pack(">IB", len(rumpf) + 5, nr) + rumpf


def bits(zahlen, breite):
    """Zahlen als fortlaufende Bitfolge, hinten mit Nullen aufgefuellt."""
    kette = "".join(format(z, "0%db" % breite) for z in zahlen)
    kette += "0" * (-len(kette) % 8)
    return bytes(int(kette[i:i + 8], 2) for i in range(0, len(kette), 8))


def gitter90(nx, ny, durchmesser):
    """Sektion 3, Vorlage 3.90: Blick aus 0 Grad Laenge, Bildmitte unten."""
    s = bytearray(80)
    struct.pack_into(">IB", s, 0, 80, 3)
    struct.pack_into(">I", s, 6, nx * ny)
    struct.pack_into(">H", s, 12, 90)
    struct.pack_into(">II", s, 30, nx, ny)
    struct.pack_into(">ii", s, 38, 0, 0)                      # lap, lop
    struct.pack_into(">II", s, 47, durchmesser, durchmesser)
    struct.pack_into(">II", s, 55, nx * 500, ny * 500)        # Mitte in 1/1000
    struct.pack_into(">I", s, 68, 6610700)                    # Erdradien * 1e6
    return bytes(s)


def feld(gepackt, breite, referenz=0.0, e=0, d=0, bitmap=None, indikator=255):
    """Sektionen 4 bis 7.  e und d: die zwei rohen Bytes als Ganzzahl."""
    return (sektion(4, bytes(4))
            + sektion(5, struct.pack(">IHfHHBB", len(gepackt), 0, referenz,
                                     e, d, breite, 0))
            + sektion(6, bytes([indikator])
                      + (bits(bitmap, 1) if indikator == 0 else b""))
            + sektion(7, bits(gepackt, breite)))


def nachricht(gitter, *einzelne):
    rumpf = sektion(1, bytes(16)) + gitter + b"".join(einzelne)
    return (b"GRIB\0\0\0\x02" + struct.pack(">Q", 16 + len(rumpf) + 4)
            + rumpf + b"7777")


def wirft(funktion):
    """True nur bei der EINEN Ausnahme, die der Leser verspricht."""
    try:
        funktion()
    except NichtUnterstuetzt:
        return True
    return False


print("=== 1. Vorzeichen-Betrag, nicht Zweierkomplement")
pruefe(vorzeichen_betrag(b"\x80\x01") == -1,
       "0x8001 -> -1 (Zweierkomplement gaebe -32767)")
pruefe(vorzeichen_betrag(b"\x00\x05") == 5, "0x0005 -> 5")
pruefe(vorzeichen_betrag(b"\x80\x00") == 0, "0x8000 -> 0 (negative Null)")
pruefe(vorzeichen_betrag(b"\xff\xff") == -32767, "0xffff -> -32767")
pruefe(vorzeichen_betrag(b"\x00\x00") == 0,
       "0x0000 -> 0 (der Fall, der den Fehler versteckt hat)")

print("\n=== 2. Oberkante: zwei Felder, geteilte Bitmap, D = -1")
G = gitter90(4, 3, 4)
BELEGT = [0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 0, 1]
HOEHEN = [32, 80, 640, 1100, 1200, 1300]                 # mal 10 = Meter
cth = nachricht(G,
                feld(HOEHEN, 11, d=0x8001, bitmap=BELEGT, indikator=0),
                feld([1, 0, 1, 0, 0, 1], 1, indikator=254))
fs = felder(cth)
pruefe(len(fs) == 2,
       "%d Felder erkannt (wiederholte Sektionen 4-7)" % len(fs))
f0, gp, _ = werte(cth, 0)
pruefe([x for x in f0.tolist() if x == x] == [10.0 * h for h in HOEHEN],
       "Feld 0 in Metern: Y = X / 10^-1")
pruefe([int(x == x) for x in f0.tolist()] == BELEGT,
       "ohne Bitmap-Bit steht NaN, nicht 0")
f1, _, _ = werte(cth, 1)
pruefe([x for x in f1.tolist() if x == x] == [1, 0, 1, 0, 0, 1]
       and [int(x == x) for x in f1.tolist()] == BELEGT,
       "Feld 1 ist das Flag, auf der Bitmap von Feld 0 (Indikator 254)")
zwei = felder(cth + nachricht(G, feld([1] * 12, 2)))
pruefe(len(zwei) == 3, "zweite Nachricht in derselben Datei: %d Felder"
       % len(zwei))

print("\n=== 3. Maske: ein Feld, 2 Bit, keine Bitmap")
KLASSEN = [0, 1, 2, 3, 3, 2, 1, 0, 0, 2, 1, 3]
clm = nachricht(G, feld(KLASSEN, 2))
f, gp, maske = werte(clm)
pruefe(len(felder(clm)) == 1 and maske is None, "genau ein Feld, keine Bitmap")
pruefe(f.tolist() == KLASSEN, "die Klassen 0-3 kommen in Reihenfolge an")
pruefe((gp["nx"], gp["ny"], gp["xp"], gp["yp"]) == (4, 3, 2.0, 1.5),
       "Gitter 4 x 3, Subsatellitenpunkt in der Mitte")
f, _, _ = werte(nachricht(G, feld([0, 1] * 6, 1, referenz=2.5, e=2, d=1)))
pruefe([round(x, 6) for x in f.tolist()] == [0.25, 0.65] * 6,
       "Y = (R + X * 2^E) / 10^D mit R = 2.5, E = 2, D = 1")

print("\n=== 4. Projektion auf dem MSG-Gitter")
g_msg = {"nx": 3712, "ny": 3712, "lop": 0.0, "dx": 3622, "xp": 1856.0,
         "yp": 1856.0, "nr": 6.6107}
pruefe(pixel(0.0, 0.0, g_msg) == (1856.0, 1856.0),
       "0 Grad / 0 Grad liegt in der Bildmitte")
nord, sued = pixel(50.0, 0.0, g_msg), pixel(-50.0, 0.0, g_msg)
ost, west = pixel(0.0, 40.0, g_msg), pixel(0.0, -40.0, g_msg)
pruefe(abs(nord[1] + sued[1] - 3712) < 1e-6 and nord[1] != sued[1]
       and abs(ost[0] + west[0] - 3712) < 1e-6 and ost[0] != west[0],
       "Nord/Sued und Ost/West liegen spiegelbildlich")
pruefe(pixel(0.0, 100.0, g_msg) is None,
       "hinter dem Erdrand: None statt eines falschen Pixels")
pruefe(wert_bei(werte(clm)[0], werte(clm)[1], 0.0, 100.0) is None,
       "und kein Wert von dort")

print("\n=== 5. Was der Leser nicht kann, wirft")
pruefe(wirft(lambda: felder(b"PK\x03\x04" + bytes(30))), "keine GRIB-Marke")
pruefe(wirft(lambda: felder(b"GRIB\0\0\0\x01" + bytes(20))), "Edition 1")
anderes = bytearray(G)
struct.pack_into(">H", anderes, 12, 0)
pruefe(wirft(lambda: werte(nachricht(bytes(anderes), feld(KLASSEN, 2)))),
       "Gittervorlage 3.0")
pruefe(wirft(lambda: werte(nachricht(G, feld([1] * 12, 1, indikator=254)))),
       "Bitmap 254 ohne eine vorherige")
pruefe(wirft(lambda: werte(nachricht(
    G, feld([1] * 5, 1, bitmap=BELEGT, indikator=0)))),
       "Bitmap zaehlt 6 Punkte, die Daten haben 5")

# --- echte Produkte ----------------------------------------------------------
c = os.path.join(BASIS, "daten", "satellit")
namen = sorted(os.listdir(c)) if os.path.isdir(c) else []


def erstes(kennung):
    for n in namen:
        if kennung in n and n.endswith(".zip"):
            with zipfile.ZipFile(os.path.join(c, n)) as z:
                return z.read([x for x in z.namelist()
                               if x.endswith(".grb")][0])
    return None


echt = []
d = erstes("MSGCLTH")
if d:
    echt.append("Oberkante")
    print("\n=== 6a. Echtes Oberkantenprodukt")
    f0, f1 = werte(d, 0)[0], werte(d, 1)[0]
    gut = f0[f0 == f0]
    pruefe(len(felder(d)) == 2 and 0 < gut.size < f0.size
           and 300 < gut.min() and gut.max() < 20000,
           "zwei Felder, Bitmap greift, %.0f .. %.0f m"
           % (gut.min(), gut.max()))
    pruefe(f1[f1 == f1].max() <= 1, "Feld 1 ist ein Flag")
d = erstes("MSGCLMK")
if d:
    echt.append("Maske")
    print("\n=== 6b. Echte Wolkenmaske")
    f, gp, _ = werte(d, 0)
    pruefe(len(felder(d)) == 1 and set(f.tolist()) <= {0, 1, 2, 3},
           "ein Feld, nur die Klassen 0-3")
    pruefe(gp["nx"] == 3712 and abs(gp["xp"] - 1856.0) < 1e-9,
           "Gitter 3712, Subsatellitenpunkt in der Mitte")

print()
if fehler:
    print("FEHLGESCHLAGEN: %d" % len(fehler))
    sys.exit(1)
print("alle Pruefungen bestanden; echte MSG-Produkte: %s"
      % (", ".join(echt) or "keine vorhanden, nur nachgebaute geprueft"))
