"""Gemeinsame Teile der beiden Versandskripte (alarm.py, erinnerung.py).

T-0090 (21.11.2026).  Bis dahin hatten beide Skripte je eine eigene
Sendefunktion, ein eigenes Einlesen von `konfig_geheim.json` und ein eigenes
Einlesen von `--jetzt`.  Die Kopien waren auseinandergelaufen:

  * `--jetzt` mit Zeitzonenangabe wurde in BEIDEN ueberschrieben statt
    umgerechnet: `2026-07-01T20:00+02:00` wurde zu 20:00 UTC.
  * alarm.py brach bei einer kaputten `konfig_geheim.json` den ganzen Lauf
    ab, erinnerung.py fing denselben Fall mit Warnung ab.
  * Der Titel-Header war verschieden kodiert (str aus latin-1-Ersatz gegen
    Bytes).  Gemessen am 08.12.2026 gegen einen lokalen Server: auf der
    Leitung kommen in beiden Faellen dieselben UTF-8-Bytes an.  Das war also
    kein Fehler, nur eine Dopplung - und genau so laufen Kopien auseinander.
"""
import json
import os
import urllib.request
from datetime import datetime, timezone

from zustandsdatei import aktualisiere

NTFY = "https://ntfy.sh"


def sende(topic, titel, text, prio="default", tags="sunrise", klick=None):
    """Eine ntfy-Nachricht senden.  Fehler gehen an den Aufrufer.

    Der Titel geht als UTF-8-Bytes in den Header: http.client schickt Bytes
    unveraendert, ein str wuerde latin-1-kodiert und an Umlauten jenseits
    von latin-1 (Gedankenstrich) scheitern.
    """
    if not topic:
        raise ValueError("kein ntfy-Topic")
    kopf = {"Title": titel.encode("utf-8"), "Priority": prio, "Tags": tags}
    # Ein Alarm ohne Ziel ist eine Sackgasse: er sagt "heute abend lohnt es
    # sich" und laesst den Leser dann selbst die Seite suchen.
    if klick:
        kopf["Click"] = klick
    req = urllib.request.Request(
        "%s/%s" % (NTFY, topic), data=text.encode("utf-8"), headers=kopf)
    with urllib.request.urlopen(req, timeout=30) as f:
        f.read()
        return f.status


def lade_geheim(basis, melde=print):
    """Liest konfig_geheim.json (gitignoriert); fehlt sie oder ist sie kaputt: {}.

    Ein Fehler hier darf keinen Versand stillegen: beide Skripte fallen dann
    auf das oeffentliche Topic zurueck (mit Warnzeile), siehe `topic_fuer`.
    """
    pfad = os.path.join(basis, "konfig_geheim.json")
    try:
        with open(pfad) as f:
            g = json.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as ex:
        melde("   WARNUNG konfig_geheim.json unlesbar (%s: %s)"
              % (type(ex).__name__, ex))
        return {}
    return g if isinstance(g, dict) else {}


def topic_fuer(ort, geheim, schluessel):
    """(Topic, geheim?) fuer diesen Ort.

    `schluessel` ist `ntfy_alarm` oder `ntfy_erinnerung`: je Ortsname ein
    geheimes Topic in konfig_geheim.json.  Fehlt es, geht die Nachricht ueber
    das oeffentliche Bewertungs-Topic - der Aufrufer schreibt dann eine
    Warnzeile, damit es nicht still so bleibt.  Fehlt auch das: (None, False).
    """
    je_ort = geheim.get(schluessel)
    t = je_ort.get(ort["name"]) if isinstance(je_ort, dict) else None
    if isinstance(t, str) and t.strip():
        return t.strip(), True
    return ort.get("ntfy_bewertung"), False


def jetzt_aus(text):
    """`--jetzt` lesen.  Ohne Zeitzone gilt UTC, mit Zeitzone wird umgerechnet.

    Vorher: `fromisoformat(text).replace(tzinfo=utc)` - das ERSETZT eine
    angegebene Zone, statt umzurechnen (20:00+02:00 wurde 20:00 UTC).
    """
    if not text:
        return datetime.now(timezone.utc)
    t = datetime.fromisoformat(text)
    if t.tzinfo is None:
        return t.replace(tzinfo=timezone.utc)
    return t.astimezone(timezone.utc)


def sende_einmal(zpfad, name, feld, tag, senden, buchung):
    """Hoechstens einmal senden und SOFORT buchen - unter der Zustandssperre.

    T-0090 (alarm.py) und T-0097 (erinnerung.py).  Vorher stand die Buchung
    bis zum Laufende nur im Speicher und wurde gegen den Stand vom
    Laufbeginn geprueft: ein Abbruch an einem spaeteren Ort verwarf sie, und
    ein paralleler Lauf sendete denselben Abend ein zweites Mal.

    Unter der Sperre: frisch pruefen, ob `zustand[name][feld][tag]` schon
    steht; wenn nicht, `senden()` und `buchung` eintragen.  Wirft `senden`,
    wird nichts geschrieben.  Die Sperre haelt so lange wie der Versand; der
    Timeout von 30 s gilt je Socket-Operation, ein tropfender Server haelt
    sie laenger (Gate 08.12.2026: 40 s).  Andere Schreiber warten ohne Frist.

    Rueckgabe: "gesendet" oder "schon" (ein anderer Lauf war schneller).
    """
    ergebnis = []

    def schritt(z):
        e = z.setdefault(name, {})
        f = e.setdefault(feld, {})
        if tag in f:
            ergebnis.append("schon")
            return
        senden()
        f[tag] = buchung
        ergebnis.append("gesendet")

    aktualisiere(zpfad, schritt)
    return ergebnis[0]
