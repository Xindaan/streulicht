"""Erfundene Daten fuer die Tests: kein Test braucht das echte `daten/`.

`daten/` ist gitignoriert.  Alles, was die Tests daraus brauchten, entsteht
hier: eine Klimatologie mit glatten Stuetzwerten, ein Zustand und ein
Tagesarchiv.  Zustand und Archiv schreibt der ECHTE Alarmlauf aus erfundenem
Wetter; ihre Form kann deshalb nicht von der des Betriebs weglaufen.  Kein
Wert stammt aus einer Messung oder einer Bewertung.

Die Tage liegen relativ zu heute, weil die Seitenbauer nur kuenftige Abende
zeigen.  Eine feste Datei waere nach zehn Tagen leer.

Im Betrieb importiert dieses Modul niemand.  Als Programm legt es eine
vollstaendige Basis samt gebauten Seiten an (fuer test_bewertungsseite.js):

    python3 skripte/testdaten.py ZIELORDNER
"""
import atexit
import contextlib
import datetime as dt
import io
import json
import os
import random
import shutil
import sys
import tempfile

BASIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASIS, "skripte"))
sys.path.insert(0, BASIS)

import alarm  # noqa: E402
import stufen  # noqa: E402

MEMBER = [""] + ["%02d" % n for n in range(1, 51)]      # 51 wie ECMWF ENS
MODELLLAUF = "2026-01-01T00:00+00:00"

# (Anteil der Abende darunter, Score).  Ein Viertel Nullen, q80 bei 0,27,
# q95 bei s* = 0,7065: die Form, auf die Stufen und Schwelle ausgelegt sind.
KLIMA_STUETZEN = ((0.0, 0.0), (0.25, 0.0), (0.5, 0.04), (0.75, 0.20),
                  (0.80, 0.27), (0.90, 0.50), (0.95, 0.7065), (0.99, 0.91),
                  (1.0, 1.0))
KLIMA_START = dt.date(2022, 1, 1)
KLIMA_TAGE = 1461                                       # 2022 bis 2025

# Anteil der Member mit gutem Himmel je Abend; wiederholt sich.  Deckt alle
# drei Stufen ab.
GUTE_MEMBER = (0.0, 0.1, 0.65, 0.45, 0.0, 0.9, 0.2, 0.05)


def tempordner(prefix="streulicht_test_"):
    """Temp-Verzeichnis, das mit dem Testprozess verschwindet."""
    d = tempfile.mkdtemp(prefix=prefix)
    atexit.register(shutil.rmtree, d, ignore_errors=True)
    return d


# --- Klimatologie ------------------------------------------------------------

def _score_bei(anteil):
    for (a0, s0), (a1, s1) in zip(KLIMA_STUETZEN, KLIMA_STUETZEN[1:]):
        if anteil <= a1:
            return s0 + (s1 - s0) * (anteil - a0) / (a1 - a0)
    return KLIMA_STUETZEN[-1][1]


def klima():
    """{Datum: {"s", "schirm", "A", "B"}}, bei jedem Aufruf dieselbe."""
    scores = [round(_score_bei(i / (KLIMA_TAGE - 1.0)), 4)
              for i in range(KLIMA_TAGE)]
    random.Random(1).shuffle(scores)
    return {(KLIMA_START + dt.timedelta(days=i)).isoformat():
            {"s": s, "schirm": ("mid", "high")[i % 2], "A": s, "B": 1.0}
            for i, s in enumerate(scores)}


# --- Basisverzeichnis --------------------------------------------------------

def basis(zustand=None, konfig=None):
    """Temp-BASIS mit konfig.json, daten/ (Klimatologie, optional Zustand)
    und leerem web/.  `konfig`: Schluessel, die von der echten abweichen."""
    d = tempordner()
    lege_an(d, zustand, konfig)
    return d


def lege_an(d, zustand=None, konfig=None):
    os.makedirs(os.path.join(d, "daten"), exist_ok=True)
    os.makedirs(os.path.join(d, "web"), exist_ok=True)
    with open(os.path.join(BASIS, "konfig.json")) as f:
        kfg = json.load(f)
    kfg.update(konfig or {})
    with open(os.path.join(d, "konfig.json"), "w") as f:
        json.dump(kfg, f)
    with open(os.path.join(d, "daten", stufen.KLIMA_DATEI), "w") as f:
        json.dump(klima(), f)
    if zustand is not None:
        with open(os.path.join(d, "daten", "zustand.json"), "w") as f:
            json.dump(zustand, f)


def abend(p, lauf, tage_voraus=1, **zusatz):
    """Ein Zustandsabend ohne Segmente und Feld (die Seiten vertragen das)."""
    e = {"p": p, "median": 0.3, "stunde_utc": 16.5, "azimut": 255.0,
         "dt_h": 12.0 + 24 * tage_voraus, "schirm": "mid", "A": 0.5,
         "sicht": 0.5, "weg": 0.5, "n_member": 51, "n_member_gesamt": 51,
         "bewertung": None, "verlauf": [{"lauf": lauf, "p": p}]}
    e.update(zusatz)
    return e


def zustand(abende, geholt):
    """Zustandsdatei fuer Berlin mit dem Abrufzeitpunkt `geholt` (ISO)."""
    return {"berlin": {"abende": abende, "alarme": {}, "laeufe": {},
                       "stand": {"geholt": geholt,
                                 "modelllauf": geholt[:11] + "00:00+00:00",
                                 "fenster": "abend"}}}


def baue(modul, d):
    """main() eines Seitenbauers gegen die Basis `d`.  -> seine Ausgabe."""
    alt = (modul.BASIS, sys.argv)
    modul.BASIS = d
    sys.argv = [modul.__name__ + ".py", "--konfig",
                os.path.join(d, "konfig.json")]
    puffer = io.StringIO()
    try:
        with contextlib.redirect_stdout(puffer):
            modul.main()
    finally:
        modul.BASIS, sys.argv = alt
    return puffer.getvalue()


def lies(d, name):
    with open(os.path.join(d, "web", name), encoding="utf-8") as f:
        return f.read()


# --- Erfundenes Wetter -------------------------------------------------------

ABRUFE = []                     # Protokoll der Aufrufe von falscher_abruf
# Beginn der erfundenen Zeitachse (UTC-Mitternacht).  None = heutiger Tag nach
# der Wanduhr; test_ortsfilter.py setzt einen festen Tag, damit seine
# Zeitachse zu seinem festen "jetzt" passt (T-0079).
ZEITACHSE_START = None


def _zeiten(tage):
    start = ZEITACHSE_START or dt.datetime.now(dt.timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0)
    return [(start + dt.timedelta(hours=3 * k)).strftime("%Y-%m-%dT%H:%M")
            for k in range(8 * tage)]


def falscher_abruf(zellen, variablen, modell, tage, block=25):
    """Ueberall halbe Bedeckung, kraeftiger Westwind.  Ersatz fuer
    alarm.abfrage: formgleiche Antwort und ein Protokolleintrag."""
    ABRUFE.append({"zellen": set(zellen), "variablen": list(variablen)})
    zeiten = _zeiten(tage)
    aus = {}
    for z in zellen:
        h = {"time": zeiten}
        for v in variablen:
            wert = (40.0 if v.startswith("wind_speed")
                    else 270.0 if v.startswith("wind_direction") else 50.0)
            for m in MEMBER:
                h[alarm.feldname(v, m)] = [wert] * len(zeiten)
        aus[z] = h
    return aus


def wechselwetter(heim):
    """Abruf mit unterschiedlichen Abenden.  Ein guter Member hat hohe Wolken
    ueber der Heimatzelle und freien Himmel dahinter, ein schlechter eine
    geschlossene tiefe Decke."""
    def abruf(zellen, variablen, modell, tage, block=25):
        zeiten = _zeiten(tage)
        aus = {}
        for z in zellen:
            nah = abs(z[0] - heim[0]) <= 3 and abs(z[1] - heim[1]) <= 4
            h = {"time": zeiten}
            for v in variablen:
                for i, m in enumerate(MEMBER):
                    reihe = []
                    for k in range(len(zeiten)):
                        gut = i < GUTE_MEMBER[k // 8 % len(GUTE_MEMBER)] * 51
                        if v.startswith("wind_speed"):
                            w = 15.0
                        elif v.startswith("wind_direction"):
                            w = 270.0
                        elif v == "cloud_cover_low":
                            w = 0.0 if gut else 95.0
                        else:
                            w = 60.0 + i % 5 * 8 if gut and nah else 0.0
                        reihe.append(w)
                    h[alarm.feldname(v, m)] = reihe
            aus[z] = h
        return aus
    return abruf


def vorgeschichte():
    """Vergangene Abende: bewertet, gemeldet, nur erinnert."""
    heute = dt.date.today()
    abende, alarme, erinnerungen = {}, {}, {}
    for k, (p, note) in enumerate(((0.1, 2), (0.7, 5), (0.6, None), (0.0, 1),
                                   (0.3, 3)), start=2):
        t = (heute - dt.timedelta(days=k)).isoformat()
        abende[t] = abend(p, t, 0, anteil_auffaellig=p, bewertung=note)
        if p >= 0.5:
            alarme[t] = {"p": p}
        erinnerungen[t] = t + "T15:00:00+00:00"
    return {"berlin": {"abende": abende, "alarme": alarme, "laeufe": {},
                       "erinnerungen": erinnerungen}}


def volle_basis(d=None):
    """Basis, deren Zustand und Archiv ein Alarmlauf geschrieben hat."""
    d = d or tempordner()
    lege_an(d, vorgeschichte())
    with open(os.path.join(d, "konfig.json")) as f:
        ort = json.load(f)["orte"][0]
    alt = (alarm.BASIS, alarm.abfrage, alarm.modelllauf, alarm.sende,
           alarm.warte_auf_netz, sys.argv)
    alarm.BASIS = d
    alarm.abfrage = wechselwetter(alarm.zelle(ort["breite"], ort["laenge"]))
    alarm.modelllauf = lambda m: MODELLLAUF
    alarm.sende = lambda *a, **k: 200            # nie ein echtes Topic
    alarm.warte_auf_netz = lambda *a, **k: None
    sys.argv = ["alarm.py", "--konfig", os.path.join(d, "konfig.json")]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            alarm.main()
    finally:
        (alarm.BASIS, alarm.abfrage, alarm.modelllauf, alarm.sende,
         alarm.warte_auf_netz, sys.argv) = alt
    return d


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    import bewertungsseite
    import bisher
    import seite
    d = volle_basis(os.path.abspath(sys.argv[1]))
    for modul in (seite, bewertungsseite, bisher):
        baue(modul, d)
    print(d)


if __name__ == "__main__":
    main()
