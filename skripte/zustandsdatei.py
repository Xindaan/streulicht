"""Atomar schreiben - damit ein abgebrochener Lauf nicht alles stilllegt.

WARUM (22.08.2026, externer Review Befund 2, T-0051).  Drei Agenten haben
`daten/zustand.json` mit `open(pfad, "w")` + `json.dump` ueberschrieben.
Zwischen dem Truncate durch `"w"` und dem letzten Byte des Dumps liegt ein
Fenster, in dem die Datei unvollstaendig auf der Platte steht.  Stirbt der
Prozess dort - Strom, Ruhezustand, OOM, `kill` -, bleibt sie so liegen.

Der Schaden ist nicht lokal.  SIEBEN Leser laden diese Datei mit blankem
`json.load`: alarm, bewertungen_holen, erinnerung, seite (zweimal), bisher,
faecher, bewertungsseite.  Vier launchd-Agenten haengen daran.  Eine halbe
Datei heisst deshalb nicht "ein Lauf faellt aus", sondern: kein Alarm, keine
Erinnerung, keine Bewertungsabholung, keine Seitenaktualisierung - und jede
Instanz stirbt beim naechsten Start sofort wieder, bis jemand von Hand
repariert.  Genau der stille Gesamtausfall, gegen den das Projekt sonst
ueberall gebaut ist.

`os.replace` ist auf POSIX atomar: der Leser sieht entweder den alten oder
den neuen Inhalt, nie einen halben.  Deshalb bleibt die Leserseite
unveraendert - sie braucht keine Sonderbehandlung, wenn niemand mehr einen
halben Puffer hinterlaesst.

`fsync` auf Datei UND Verzeichnis: ohne das erste kann der Inhalt nach einem
Stromausfall fehlen, obwohl der Name schon da ist; ohne das zweite kann der
Verzeichniseintrag fehlen, obwohl der Inhalt geschrieben ist.
"""
import fcntl
import json
import glob
import os
import time
import uuid
from contextlib import contextmanager


REST_ALTER_S = 3600           # so alt ist kein laufender Schreibvorgang mehr


def _raeume_reste(ordner, name):
    """tmp-Dateien frueherer, hart abgebrochener Schreibvorgaenge loeschen.

    SIGTERM und SIGKILL laufen nicht durch den except-Zweig von _atomar().
    Nur Reste DIESER Zieldatei und nur alte: ein paralleler Lauf schreibt
    vielleicht gerade in seine.
    """
    for rest in glob.glob(os.path.join(glob.escape(ordner),
                                       "." + glob.escape(name) + ".*.tmp")):
        try:
            if time.time() - os.path.getmtime(rest) > REST_ALTER_S:
                os.unlink(rest)
        except OSError:
            pass                  # schon weg: ein anderer Lauf war schneller


def _atomar(pfad, schreiber, **offen):
    """Kern von schreibe() und schreibe_text(): tmp im selben Ordner, dann ersetzen.

    `schreiber(f)` schreibt in die geoeffnete Temporaerdatei; `offen` geht an
    `open` (Modus bleibt "w", z.B. `encoding`).
    """
    os.makedirs(os.path.dirname(pfad) or ".", exist_ok=True)
    ordner = os.path.dirname(os.path.abspath(pfad))
    # Die temporaere Datei MUSS im selben Verzeichnis liegen: os.replace ist
    # nur innerhalb eines Dateisystems atomar, ueber Grenzen hinweg faellt es
    # auf Kopieren zurueck - und dann ist das Fenster wieder da.
    # Der Name ist je Schreibvorgang ein eigener (T-0092): Archiv und
    # Blockcache schreiben ohne Sperre.  Teilten sich zwei Laeufe die
    # tmp-Datei, zoege der erste sie dem zweiten unter den Fuessen weg.
    tmp = os.path.join(ordner, ".%s.%s.tmp" % (os.path.basename(pfad),
                                               uuid.uuid4().hex[:8]))
    _raeume_reste(ordner, os.path.basename(pfad))
    try:
        with open(tmp, "w", **offen) as f:
            schreiber(f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, pfad)
        d = os.open(ordner, os.O_RDONLY)
        try:
            os.fsync(d)
        finally:
            os.close(d)
    except BaseException:
        # Auch bei KeyboardInterrupt und SystemExit: eine liegengebliebene
        # .tmp waere kein Schaden, aber Muell, den niemand mehr zuordnet.
        if os.path.exists(tmp):
            try:
                os.unlink(tmp)
            except OSError:
                pass
        raise


def schreibe(pfad, daten, indent=1, separators=None):
    """`daten` als JSON nach `pfad` - ganz oder gar nicht.

    `indent`/`separators` werden an `json.dump` durchgereicht: die
    Zustandsdatei will `indent=1` (lesbar im Diff), Archiv und Klimatologie
    wollen es kompakt.  Ohne das Durchreichen waere das Tagesarchiv rund
    15 % groesser geworden - eine stille Regression durch einen Fix.
    """
    _atomar(pfad, lambda f: json.dump(daten, f, indent=indent,
                                      separators=separators))


def schreibe_text(pfad, text):
    """Text (UTF-8) nach `pfad` - ganz oder gar nicht.

    Fuer die erzeugten HTML-Seiten (09.10.2026): `ausliefern.py` veroeffentlicht
    seit T-0081 auch dann, wenn ein Seitenbauer scheitert.  Schrieb der Bauer
    mit `open(..., "w")` und starb mitten im Text, ging die halbe Seite live.
    So bleibt die alte Seite stehen, bis die neue vollstaendig da ist.
    """
    _atomar(pfad, lambda f: f.write(text), encoding="utf-8")


@contextmanager
def gesperrt(pfad):
    """Exklusive Sperre auf `pfad` - fuer Lesen UND Schreiben zusammen.

    WARUM (23.08.2026, T-0058).  Drei Agenten machen dasselbe: Datei lesen,
    den eigenen Ausschnitt aendern, alles zurueckschreiben.  Ueberlappen zwei,
    gewinnt der langsamere - und die Aenderung des anderen ist weg, lautlos.
    Nachgestellt: der Bewertungsabruf traegt eine Note ein, waehrend der
    Alarmlauf rechnet; der Alarmlauf schreibt danach seinen (aelteren) Stand
    und die Note ist verschwunden.

    `os.replace` (siehe schreibe()) schuetzt davor NICHT.  Es garantiert, dass
    kein Leser eine halbe Datei sieht - nicht, dass zwischen Lesen und
    Schreiben niemand dazwischenkommt.  Das sind zwei verschiedene Probleme,
    und sie brauchen zwei verschiedene Mittel.

    Die Sperre sitzt auf einer eigenen `.lock`-Datei, nicht auf der
    Zustandsdatei selbst: `os.replace` ersetzt die Datei durch eine ANDERE,
    ein Lock auf ihrem alten Inode wuerde damit ins Leere zeigen.  Die
    Lockdatei bleibt liegen und ist leer - sie traegt keinen Inhalt, nur den
    Namen.

    `flock` ist beratend, kein Zwang: es wirkt nur zwischen Prozessen, die es
    auch benutzen.  Wer die Datei ohne Sperre schreibt, kommt weiterhin durch.
    Deshalb gehoert `aktualisiere()` in JEDEN Schreiber, nicht in manche.
    """
    ordner = os.path.dirname(os.path.abspath(pfad))
    os.makedirs(ordner or ".", exist_ok=True)
    sperre = os.path.join(ordner, ".%s.lock" % os.path.basename(pfad))
    fd = os.open(sperre, os.O_CREAT | os.O_RDWR, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)


def lade(pfad, vorgabe=None):
    """Zustandsdatei lesen; fehlt sie, die Vorgabe (Standard: leeres dict)."""
    if not os.path.exists(pfad):
        return {} if vorgabe is None else vorgabe
    with open(pfad) as f:
        return json.load(f)


def aktualisiere(pfad, aendern, indent=1, separators=None):
    """Unter Sperre: frisch laden, `aendern(zustand)` anwenden, atomar schreiben.

    Der Punkt ist das FRISCH: `aendern` bekommt den Stand von JETZT, nicht den,
    den der Aufrufer vor seiner Rechnung gelesen hat.  Wer minutenlang rechnet
    (der Alarmlauf), muss seine Ergebnisse deshalb im Callback einmergen und
    darf sie nicht vorher in den alten Zustand geschrieben haben.

    Rueckgabe: der geschriebene Zustand - fuer Aufrufer, die danach noch
    daraus berichten wollen.
    """
    with gesperrt(pfad):
        zustand = lade(pfad)
        aendern(zustand)
        schreibe(pfad, zustand, indent, separators)
    return zustand
