"""T-0072: der zweite Weg in alarm.py (WeatherNext 3 aus einer Uebergabedatei).

WERT-HUERDE.  Geschuetzt wird dreierlei, das kein anderer Test beruehrt:
  1. Riegel: s* ist modellspezifisch.  Wer `modell` umstellt, ohne die
     Schwelle fuer dieses Modell zu setzen, bekommt einen Abbruch VOR jedem
     Abruf - sonst ginge WN3 mit der ECMWF-Schwelle in Betrieb (am 08.09.2026
     haette das aus null Ausloesungen drei in elf Abenden gemacht).
  2. Verdrahtung: gleiche Daten ueber den Uebergabeweg ergeben GENAU dieselben
     Abende wie ueber den Open-Meteo-Weg.  Gemessen am Zustand nach dem
     ganzen Lauf, nicht an der Lesefunktion allein.
  3. Luecke: fehlt in der Uebergabe eine Zelle (Review wn3#F6: Pass-2-Zellen),
     endet der Lauf laut - nichts gebucht, Exitcode != 0 - statt mit einem
     still renormierten Faecher.

Kein Netz: `_hole` wirft, falls doch jemand Open-Meteo fragt.
Lauf:  python3 skripte/test_wn3_weg.py
"""
import json
import os
import shutil
import sys
import tempfile

BASIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASIS, "skripte"))
sys.path.insert(0, BASIS)

import alarm  # noqa: E402
import test_abruf  # noqa: E402  (erfundener, formgleicher Abruf)

fehler = []


def pruefe(bed, text):
    print("   %s  %s" % ("ok  " if bed else "FEHL", text))
    if not bed:
        fehler.append(text)


def kein_netz(*a, **k):
    raise AssertionError("Netzabruf im WN3-Test")


def lauf(modell, schwelle_modell=None, uebergabe=None, abfrage=None):
    """Ein ganzer Alarmlauf im Temp-BASIS.  -> (Zustand, Exitgrund, Abrufe)."""
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, "daten"), exist_ok=True)
    kfg = json.load(open(os.path.join(BASIS, "konfig.json")))
    kfg["modell"] = modell
    if schwelle_modell:
        kfg["schwelle_score_modell"] = schwelle_modell
    for o in kfg["orte"]:
        o["ntfy_alarm"] = "topic-test"
    kp = os.path.join(d, "konfig.json")
    with open(kp, "w") as f:
        json.dump(kfg, f)
    if uebergabe is not None:
        ziel = os.path.join(d, *alarm.WN3_UEBERGABE)
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        with open(ziel, "w") as f:
            json.dump(uebergabe, f)
    abrufe = []

    def zaehle(*a, **k):
        abrufe.append(a[2] if len(a) > 2 else k.get("modell"))
        return (abfrage or alarm_abfrage_echt)(*a, **k)

    alt = (alarm.BASIS, alarm.abfrage, alarm.modelllauf, alarm.sende,
           alarm.warte_auf_netz, alarm._hole)
    alarm.BASIS = d
    alarm.abfrage = zaehle
    if modell != alarm.WN3:
        alarm.modelllauf = lambda m: "2026-01-01T00:00+00:00"
    alarm.sende = lambda *a, **k: 200
    alarm.warte_auf_netz = lambda *a, **k: None
    alarm._hole = kein_netz
    sicher, sys.argv = sys.argv, ["alarm.py", "--konfig", kp]
    ende = None
    try:
        alarm.main()
    except SystemExit as ex:
        ende = ex
    finally:
        sys.argv = sicher
        (alarm.BASIS, alarm.abfrage, alarm.modelllauf, alarm.sende,
         alarm.warte_auf_netz, alarm._hole) = alt
    zp = os.path.join(d, "daten", "zustand.json")
    z = json.load(open(zp)) if os.path.exists(zp) else {}
    shutil.rmtree(d, ignore_errors=True)
    return z, ende, abrufe


alarm_abfrage_echt = alarm.abfrage

print("1. Riegel: Modell umgestellt, Schwelle nicht")
z, ende, abrufe = lauf(alarm.WN3)
pruefe(isinstance(ende, SystemExit) and "schwelle_score gilt fuer"
       in str(ende.code), "Abbruch mit Grund (%s)" % (ende and ende.code))
pruefe(not abrufe and not z, "vor jedem Abruf, nichts geschrieben (%d Abrufe)"
       % len(abrufe))
z, ende, _a = lauf("ecmwf_ifs025", abfrage=test_abruf.falscher_abruf)
pruefe(ende is None and bool(z.get("berlin", {}).get("abende")),
       "Gegenprobe: ECMWF ohne Eintrag laeuft wie bisher")

print("\n2. Gleiche Daten, beide Wege: gleiche Abende")
gesammelt = {}


def sammle(zellen, variablen, modell, tage, block=25):
    aus = test_abruf.falscher_abruf(zellen, variablen, modell, tage, block)
    # Je Zelle andere Bedeckung: sonst waere eine vertauschte Zuordnung
    # Zelle -> Reihe unsichtbar (alle Reihen gleich).
    for zz, h in aus.items():
        for k in h:
            if k.startswith("cloud_cover"):
                h[k] = [float((zz[0] * 7 + zz[1] * 13 + i) % 101)
                        for i in range(len(h[k]))]
    for zz, h in aus.items():
        gesammelt.setdefault(zz, {}).update(h)
    return aus


z_ecmwf, ende, _a = lauf("ecmwf_ifs025", abfrage=sammle)
import datetime as _dt                                       # noqa: E402
LAUF = _dt.datetime.now(_dt.timezone.utc).replace(
    minute=0, second=0, microsecond=0).isoformat(timespec="minutes")
uebergabe = {"modell": alarm.WN3, "lauf": LAUF,
             "gitter": alarm.GITTER,
             "zellen": {"%d,%d" % zz: h for zz, h in gesammelt.items()}}
z_wn3, ende, abrufe = lauf(alarm.WN3, schwelle_modell=alarm.WN3,
                           uebergabe=uebergabe)
pruefe(ende is None, "WN3-Lauf endet ohne Fehler (%s)" % (ende and ende.code))
pruefe(bool(abrufe) and set(abrufe) == {alarm.WN3},
       "abgefragt wurde mit modell=%s (%d Abfragen)" % (alarm.WN3, len(abrufe)))


def kern(z):
    return {t: (round(e["p"], 9), round(e["median"], 9))
            for t, e in z.get("berlin", {}).get("abende", {}).items()}


pruefe(len(set(kern(z_ecmwf).values())) > 1,
       "die Daten unterscheiden die Abende (sonst bewiese 'gleich' nichts)")
pruefe(kern(z_wn3) and kern(z_wn3) == kern(z_ecmwf),
       "p und Median je Abend identisch (%d Abende)" % len(kern(z_wn3)))
pruefe(z_wn3.get("berlin", {}).get("stand", {}).get("modelllauf") == LAUF,
       "der Modelllauf kommt aus der Uebergabe")

print("\n3. Luecke in der Uebergabe: laut scheitern, nichts buchen")
weg = sorted(uebergabe["zellen"])[0]
loch = dict(uebergabe, zellen={k: v for k, v in uebergabe["zellen"].items()
                               if k != weg})
z, ende, _a = lauf(alarm.WN3, schwelle_modell=alarm.WN3, uebergabe=loch)
pruefe(isinstance(ende, SystemExit) and ende.code not in (None, 0),
       "Exitcode != 0 (%s)" % (ende and str(ende.code)[:60]))
pruefe(not z.get("berlin", {}).get("laeufe")
       and not z.get("berlin", {}).get("abende"),
       "kein Lauf und kein Abend gebucht - das Fenster bleibt offen")
z, ende, _a = lauf(alarm.WN3, schwelle_modell=alarm.WN3, uebergabe=None)
pruefe(isinstance(ende, SystemExit) and ende.code not in (None, 0)
       and not z.get("berlin", {}).get("laeufe"),
       "ohne Uebergabedatei: ebenso (%s)" % (ende and str(ende.code)[:60]))
falsch = dict(uebergabe, gitter=0.5)
z, ende, _a = lauf(alarm.WN3, schwelle_modell=alarm.WN3, uebergabe=falsch)
pruefe(isinstance(ende, SystemExit) and not z.get("berlin", {}).get("laeufe"),
       "Uebergabe auf anderem Gitter: ebenso")

alt_ = dict(uebergabe, lauf="2026-01-01T00:00+00:00")
z, ende, _a = lauf(alarm.WN3, schwelle_modell=alarm.WN3, uebergabe=alt_)
pruefe(isinstance(ende, SystemExit) and not z.get("berlin", {}).get("laeufe"),
       "veraltete Uebergabe (Lauf > 24 h): ebenso")

print()
if fehler:
    print("FEHLGESCHLAGEN: %d" % len(fehler))
    raise SystemExit(1)
print("alle Pruefungen bestanden")
