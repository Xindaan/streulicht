"""T-0055: ein gescheiterter Push darf nicht den ganzen Lauf verwerfen.

`sende()` laesst urllib-Fehler durch, und in der Ortsschleife stand kein
try/except.  Persistiert wird erst ganz am Ende von `main()`.  Ein
ntfy-Timeout NACH vollstaendiger Rechnung riss deshalb alles mit:

  * die Push-Buchung (`alarme`) - der naechste Tick pusht denselben Abend
    erneut, Idempotenz futsch,
  * den `laeufe`-Eintrag - und weil der fehlt, haelt `im_laufenster()` das
    Fenster fuer offen und der naechste stuendliche Tick rechnet ALLES neu:
    rund 3.500 Kontingenteinheiten fuer Zahlen, die schon dastanden,
  * `stand` und das Tagesarchiv des Laufs.

Der Kommentar an der Buchungsstelle ("Erst NACH erfolgreichem Durchlauf
eintragen") ist gegen den Kontingenttod gedacht - und arbeitete hier gegen
sich selbst: ein toter Push ist kein toter Lauf.

Lauf:  python3 skripte/test_alarm_versand.py
"""
import datetime as _dt
import json
import os
import shutil
import sys
import tempfile
import urllib.error

BASIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASIS, "skripte"))
sys.path.insert(0, BASIS)

import alarm  # noqa: E402
import test_abruf  # noqa: E402  (nur der erfundene Abruf, kein Netz)

fehler = []


def pruefe(bed, text):
    print("   %s  %s" % ("ok  " if bed else "FEHL", text))
    if not bed:
        fehler.append(text)


DETAILS = []     # (Text, Klickziel, Titel, Prioritaet) jedes Sendeversuchs

# Der Lauf steht fest auf 10:00 UTC des heutigen Tages: in Berlin ist das zu
# jeder Jahreszeit Tag und vor Sonnenuntergang.  Mit der echten Uhr fehlte
# abends der heutige Abend, und damit der Alarm (T-0104, G3).
HEUTE_TAG = _dt.datetime.now(_dt.timezone.utc).date()
MITTAGS = "%sT10:00" % HEUTE_TAG


def gebucht(eintrag):
    """Alle Meldungen eines Orts: Alarme und Tendenzen."""
    return sorted(list(eintrag.get("alarme") or {})
                  + list(eintrag.get("tendenzen") or {}))


def lauf(sende_wirft, zweitort=False, geheim=None, topic_in_konfig=True,
         vorher=None, nach_rechnung=None, jetzt=MITTAGS, log=None):
    """Einen vollstaendigen Alarmlauf fahren.

    zweitort:       zweiter Ort "zweitort"; sein Abruf wirft `Kontingent`.
    geheim:         Inhalt (str) fuer konfig_geheim.json; None = keine Datei.
    topic_in_konfig: ntfy_alarm direkt in der Konfiguration setzen.
    vorher:         Zustand (dict), der vor dem Lauf auf der Platte liegt.
    nach_rechnung:  f(zpfad, ergebnis) - laeuft nach der Rechnung eines Orts,
                    also zwischen Laufbeginn und Versand (paralleler Lauf).
    log:            Liste, in die die Logzeilen gehen.
    Rueckgabe: (Zustand, gesendete Topics, Archivdateien, Exitgrund).
    """
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, "daten"), exist_ok=True)
    zp = os.path.join(d, "daten", "zustand.json")
    kfg = json.load(open(os.path.join(BASIS, "konfig.json")))
    # Schwelle auf 0, damit der Push-Zweig sicher erreicht wird - sonst
    # haengt der Test an der Wetterlage und prueft an den meisten Tagen
    # nichts (genau der Fehler aus T-0053).
    kfg["schwelle_wahrscheinlichkeit"] = 0.0
    kfg["seiten_basis"] = "https://example.invalid"
    if zweitort:
        z2 = dict(kfg["orte"][0], name="zweitort", anzeige="Zweitort")
        kfg["orte"].append(z2)
    for o in kfg["orte"]:
        if topic_in_konfig:
            o["ntfy_alarm"] = "topic-test"
        else:
            o.pop("ntfy_alarm", None)
    kp = os.path.join(d, "konfig.json")
    with open(kp, "w") as f:
        json.dump(kfg, f)
    if geheim is not None:
        with open(os.path.join(d, "konfig_geheim.json"), "w") as f:
            f.write(geheim)
    if vorher is not None:
        with open(zp, "w") as f:
            json.dump(vorher, f)

    gesendet = []

    def sende(topic, titel, text, prio="default", klick=None):
        gesendet.append(topic)
        DETAILS.append((text, klick, titel, prio))
        if sende_wirft:
            raise urllib.error.URLError("ntfy nicht erreichbar (Test)")
        return 200

    echter_lauf_ort = alarm.lauf_ort

    def lauf_ort(ort, kfg_, jetzt_):
        if ort["name"] == "zweitort":
            raise alarm.Kontingent("Tageslimit (Test)")
        erg = echter_lauf_ort(ort, kfg_, jetzt_)
        if nach_rechnung:
            nach_rechnung(zp, erg)
        return erg

    alt = (alarm.BASIS, alarm.abfrage, alarm.modelllauf, alarm.sende,
           alarm.warte_auf_netz, alarm.lauf_ort, alarm.melde)
    alarm.BASIS = d
    alarm.abfrage = test_abruf.falscher_abruf
    alarm.modelllauf = lambda m: "2026-01-01T00:00+00:00"
    alarm.sende = sende
    alarm.warte_auf_netz = lambda *a, **k: None
    alarm.lauf_ort = lauf_ort
    if log is not None:
        alarm.melde = log.append
    argv = ["alarm.py", "--konfig", kp, "--jetzt", jetzt]
    sicher, sys.argv = sys.argv, argv
    ende = None
    try:
        alarm.main()
    except SystemExit as ex:
        ende = ex
    finally:
        sys.argv = sicher
        (alarm.BASIS, alarm.abfrage, alarm.modelllauf, alarm.sende,
         alarm.warte_auf_netz, alarm.lauf_ort, alarm.melde) = alt
    z = json.load(open(zp)) if os.path.exists(zp) else {}
    archiv = os.path.join(d, "daten", "archiv")
    dateien = []
    for w, _, fs in os.walk(archiv):
        dateien += [os.path.join(w, f) for f in fs]
    shutil.rmtree(d, ignore_errors=True)
    return z, gesendet, dateien, ende


print("T-0055  Ein toter Push ist kein toter Lauf\n")

print("1. Der gute Fall - damit der Rest ueberhaupt etwas beweist")
z, ges, dat, ende0 = lauf(sende_wirft=False)
e = z.get("berlin", {})
pruefe(bool(ges), "es wurde gesendet (%d mal)" % len(ges))
pruefe(bool(e.get("alarme")), "Push ist gebucht (%d Abende)"
       % len(e.get("alarme", {})))
pruefe(bool(e.get("laeufe")), "Lauf ist gebucht")
pruefe(bool(e.get("stand")), "Stand ist geschrieben")
pruefe(len(dat) == 1, "Tagesarchiv ist entstanden (%d Datei(en))" % len(dat))
pruefe(ende0 is None, "der gute Lauf endet ohne Exitgrund (%s)" % ende0)

print("\n1b. Text und Klickziel des Push (T-0080, Review uiux#9, #10)")
# Durch den ECHTEN Alarmlauf, nicht durch die Hilfsfunktionen allein: dass
# push_ziel() richtig rechnet, hilft nichts, wenn main() es nicht aufruft.
# Der Zustand des Laufs nennt die Abende, die gebucht wurden; jeder davon
# muss im Klickziel stehen.
pruefe(bool(DETAILS), "der Lauf hat Texte und Ziele aufgezeichnet")
abende_gebucht = gebucht(e)
ziele = [d[1] for d in DETAILS]
pruefe(bool(ziele) and all(k and "/index.html#" in k for k in ziele),
       "jedes Klickziel nennt einen Abend (#JJJJ-MM-TT): %s" % ziele[:1])
pruefe(sorted((k or "").partition("#")[2] for k in ziele) == abende_gebucht,
       "die Abende in den Zielen sind genau die gebuchten")
pruefe(all("Sonnenuntergang" in t and "der Modelll\u00e4ufe" in t
           and t.rstrip().endswith(".") for t, _k, _ti, _p in DETAILS),
       "Text nennt Sonnenuntergang und Modelll\u00e4ufe, endet mit Punkt")

print("\n2. Der Versand scheitert - der Rest des Laufs muss stehen bleiben")
z, ges, dat, ende1 = lauf(sende_wirft=True)
e = z.get("berlin", {})
pruefe(bool(ges), "der Versand wurde versucht (%d mal)" % len(ges))
pruefe(bool(z), "die Zustandsdatei wurde ueberhaupt geschrieben")
pruefe(bool(e.get("laeufe")),
       "der Lauf ist gebucht - der naechste Tick rechnet NICHT alles neu")
pruefe(bool(e.get("stand")), "Stand ist geschrieben (die Seite bleibt aktuell)")
pruefe(len(dat) == 1, "das Tagesarchiv ist trotzdem entstanden (%d)" % len(dat))
pruefe(bool(e.get("abende")),
       "die gerechneten Abende sind da (%d)" % len(e.get("abende", {})))

print("\n3. Aber der gescheiterte Push wird NICHT als gesendet gebucht")
# Sonst waere der Fix schlimmer als der Fehler: ein Abend gaelte als
# gemeldet, ohne dass je eine Meldung ankam - und die Idempotenzsperre
# verhindert dauerhaft, dass er nachgeholt wird.
pruefe(not gebucht(e),
       "keine Buchung fuer einen Push, der nie ankam (%s)"
       % (gebucht(e) or "-"))
pruefe(isinstance(ende1, SystemExit) and ende1.code not in (None, 0)
       and "Push nicht gesendet" in str(ende1.code),
       "T-0090: der Lauf endet mit Exitcode != 0 und nennt den Grund")

print("\n4. Dieselbe Klasse in erinnerung.py (Isomorphie-Check)")
# Bei EINEM Ort ist der alte Code folgenlos: nichts gesendet, nichts gebucht,
# der naechste Tick versucht es erneut.  Ab dem ZWEITEN Ort geht die Buchung
# des ersten verloren, weil main() abbricht, bevor geschrieben wird - und der
# erste Ort bekommt seine Aufforderung ein zweites Mal.
import erinnerung                                            # noqa: E402
from sonnen.geometrie import sonnenuntergang as _su          # noqa: E402


def lauf_erinnerung(wirft_bei, vor_versand=None):
    """Zwei Orte; `sende` wirft beim Ort mit diesem Namen."""
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, "daten"), exist_ok=True)
    orte = [{"name": "berlin", "anzeige": "Berlin", "breite": 52.52,
             "laenge": 13.405, "zeitzone": "Europe/Berlin",
             "ntfy_bewertung": "t-a"},
            {"name": "zweitort", "anzeige": "Zweitort", "breite": 52.52,
             "laenge": 13.405, "zeitzone": "Europe/Berlin",
             "ntfy_bewertung": "t-b"}]
    kp = os.path.join(d, "konfig.json")
    with open(kp, "w") as f:
        json.dump({"orte": orte, "seiten_basis": "",
                   "bewertung_tage_pro_woche": 7}, f)
    zpfad = os.path.join(d, "daten", "zustand.json")
    with open(zpfad, "w") as f:
        json.dump({o["name"]: {"abende": {}, "alarme": {}} for o in orte}, f)

    reihe = []

    def sende(topic, titel, text, klick=None, prio="low"):
        reihe.append(topic)
        if topic == wirft_bei:
            raise urllib.error.URLError("ntfy weg (Test)")
        return 200

    heute = _dt.date.today()
    std, _ = _su(heute, 52.52, 13.405)
    jetzt = (_dt.datetime.combine(heute, _dt.time(0), _dt.timezone.utc)
             + _dt.timedelta(hours=std + 0.75))
    alt_b, alt_s = erinnerung.BASIS, erinnerung.sende
    alt_n = erinnerung.warte_auf_netz
    erinnerung.BASIS, erinnerung.sende = d, sende
    # Der Netzwarter laeuft direkt vor dem ersten Versand - die Stelle fuer
    # einen "parallelen Lauf", der inzwischen gebucht hat (T-0097).
    erinnerung.warte_auf_netz = (
        (lambda *a, **k: vor_versand(zpfad) or True) if vor_versand
        else (lambda *a, **k: True))                       # kein DNS im Test
    ende = [None]
    sicher, sys.argv = sys.argv, ["erinnerung.py", "--konfig", kp,
                                  "--jetzt", jetzt.isoformat()]
    try:
        erinnerung.main()
    except SystemExit as ex:
        ende[0] = ex                  # seit T-0081: Versandfehler -> Exitcode
    except Exception as ex:
        print("      (main() ist gestorben: %s)" % type(ex).__name__)
    finally:
        sys.argv = sicher
        erinnerung.BASIS, erinnerung.sende = alt_b, alt_s
        erinnerung.warte_auf_netz = alt_n
    z = json.load(open(zpfad))
    shutil.rmtree(d, ignore_errors=True)
    return z, reihe, ende[0]


z2, reihe, ende = lauf_erinnerung(wirft_bei="t-b")
pruefe(isinstance(ende, SystemExit) and ende.code not in (None, 0),
       "der Lauf endet mit Exitcode != 0, weil ein Ort nicht rausging")
pruefe(len(reihe) == 2, "beide Orte wurden versucht (%d)" % len(reihe))
pruefe(bool(z2.get("berlin", {}).get("erinnerungen")),
       "der ERSTE Ort bleibt gebucht, obwohl der zweite scheiterte")
pruefe(not z2.get("zweitort", {}).get("erinnerungen"),
       "der gescheiterte Ort wird nicht gebucht")

print("\n5. T-0090: Ort 1 sendet, Ort 2 stirbt am Kontingent")
# Vorher stand der Alarm bis zum Laufende nur im Speicher; der Abbruch an
# Ort 2 verwarf ihn, und der naechste Lauf sendete Ort 1 noch einmal.
z, ges, _d, ende = lauf(sende_wirft=False, zweitort=True)
b = z.get("berlin", {})
pruefe(isinstance(ende, alarm.Kontingent), "der Lauf bricht am Kontingent ab")
pruefe(bool(ges) and bool(b.get("alarme"))
       and len(gebucht(b)) == len(ges),
       "jede gesendete Meldung von Ort 1 steht im Zustand (%d gesendet, %d "
       "gebucht)" % (len(ges), len(gebucht(b))))
pruefe(not b.get("laeufe"),
       "der Lauf selbst ist NICHT gebucht - das Fenster bleibt offen")
z2, ges2, _d, _e = lauf(sende_wirft=False, vorher=z)
pruefe(not ges2, "der naechste Lauf sendet Ort 1 nicht noch einmal (%d)"
       % len(ges2))

print("\n6. T-0090: ein paralleler Lauf hat inzwischen gesendet")
# Gebucht wird zwischen Laufbeginn und Versand - so wie ein Handlauf neben
# dem Agentenlauf.  Die Sperre muss gegen den FRISCHEN Stand pruefen.


def parallel_gebucht(zpfad, erg):
    zz = json.load(open(zpfad)) if os.path.exists(zpfad) else {}
    e = zz.setdefault("berlin", {})
    for feld in ("alarme", "tendenzen"):
        e.setdefault(feld, {}).update(
            {t: {"gesendet": "parallel", "p": 1.0} for t in erg})
    with open(zpfad, "w") as f:
        json.dump(zz, f)


z, ges, _d, ende = lauf(sende_wirft=False, nach_rechnung=parallel_gebucht)
pruefe(not ges, "kein zweiter Versand fuer schon gemeldete Abende (%d)"
       % len(ges))
al = z.get("berlin", {}).get("alarme", {})
pruefe(bool(al) and all(v["gesendet"] == "parallel" for v in al.values()),
       "die Buchung des anderen Laufs bleibt stehen")

print("\n7. T-0090: ntfy_alarm fehlt / konfig_geheim.json kaputt")
log = []
z, ges, _d, ende = lauf(sende_wirft=False, topic_in_konfig=False,
                        geheim="{kaputt", log=log)
pruefe(bool(z.get("berlin", {}).get("laeufe")),
       "kaputte konfig_geheim.json: der Lauf rechnet und bucht trotzdem")
pruefe(any("konfig_geheim.json unlesbar" in str(x) for x in log),
       "... mit Warnzeile zur kaputten Datei")
bew = json.load(open(os.path.join(BASIS, "konfig.json")))["orte"][0][
    "ntfy_bewertung"]
pruefe(bool(ges) and set(ges) == {bew},
       "fehlendes ntfy_alarm: Rueckfall auf das oeffentliche Topic")
pruefe(any("kein geheimes Alarm-Topic" in str(x) for x in log),
       "... mit Warnzeile, damit es nicht still so bleibt")
pruefe(ende is None, "Rueckfall ist kein Fehler: kein Exitgrund (%s)" % ende)
log = []
z, ges, _d, ende = lauf(sende_wirft=False, topic_in_konfig=False,
                        geheim=json.dumps({"ntfy_alarm": {"berlin": "geh"}}),
                        log=log)
pruefe(set(ges) == {"geh"}, "mit Eintrag geht der Alarm aufs geheime Topic")
pruefe(not any("WARNUNG" in str(x) for x in log), "... ohne Warnzeile")

print("\n8. T-0090: Ortseintrag ohne `alarme` (aelterer Stand)")
z, ges, _d, ende = lauf(sende_wirft=False, vorher={"berlin": {"abende": {}}})
pruefe(ende is None and bool(z.get("berlin", {}).get("alarme")),
       "kein KeyError, Alarme werden gebucht (%s)" % ende)

print("\n9. T-0090: --jetzt mit Zeitzone wird umgerechnet, nicht ersetzt")
import versand                                               # noqa: E402
t = versand.jetzt_aus("2026-07-01T20:00+02:00")
pruefe(t.isoformat() == "2026-07-01T18:00:00+00:00",
       "20:00+02:00 -> 18:00 UTC (%s)" % t.isoformat())
t = versand.jetzt_aus("2026-07-01T20:00")
pruefe(t.isoformat() == "2026-07-01T20:00:00+00:00",
       "ohne Zone gilt UTC (%s)" % t.isoformat())


print("\n4b. T-0097: Erinnerung - ein paralleler Lauf hat inzwischen gebucht")


def schon_gebucht(zpfad):
    zz = json.load(open(zpfad))
    heute_ = str(_dt.date.today())
    for o in ("berlin", "zweitort"):
        zz[o].setdefault("erinnerungen", {})[heute_] = "parallel"
    with open(zpfad, "w") as f:
        json.dump(zz, f)


z3, reihe3, ende3 = lauf_erinnerung(wirft_bei=None, vor_versand=schon_gebucht)
pruefe(not reihe3, "kein zweiter Versand (%d)" % len(reihe3))
pruefe(all(set(z3[o].get("erinnerungen", {}).values()) == {"parallel"}
           for o in ("berlin", "zweitort")),
       "die fremde Buchung bleibt stehen")

print("\n4c. T-0097: Erinnerung - zweiter Ort stirbt ausserhalb des Versands")
# Sofortbuchung: auch ein Absturz NACH dem ersten Versand verliert sie nicht.
echt_gezogen = erinnerung.gezogen


def gezogen_stirbt(name, tag, pro):
    if name == "zweitort":
        raise RuntimeError("Absturz (Test)")
    return echt_gezogen(name, tag, pro)


erinnerung.gezogen = gezogen_stirbt
try:
    z4, reihe4, _e = lauf_erinnerung(wirft_bei=None)
finally:
    erinnerung.gezogen = echt_gezogen
pruefe(len(reihe4) == 1 and bool(z4["berlin"].get("erinnerungen")),
       "Ort 1 gesendet UND gebucht, obwohl der Lauf danach starb")


print("\n10. T-0104 (G5): Leerlauf-Tick holt den gescheiterten Push fuer HEUTE nach")
# Der Fall: Abendlauf rechnet p ueber der Schwelle, ntfy scheitert, das
# Fenster ist gebucht (T-0055) - bisher kam an diesem Abend nichts mehr.
# Durch main() mit --geplant, damit belegt ist, dass der Tick den Schritt
# wirklich ruft (nicht nur, dass nachsenden() rechnet).

HEUTE10 = "2026-06-20"                  # Sonnenuntergang Berlin ~19:33 UTC


def tick(uhr_utc, sende_wirft=False, alarme=None, p=0.6, gerechnet=HEUTE10,
         tendenzen=None):
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, "daten"))
    zp = os.path.join(d, "daten", "zustand.json")
    kfg = json.load(open(os.path.join(BASIS, "konfig.json")))
    kfg["orte"] = kfg["orte"][:1]
    kfg["orte"][0]["ntfy_alarm"] = "topic-test"
    kfg["seiten_basis"] = "https://example.invalid"
    kp = os.path.join(d, "konfig.json")
    json.dump(kfg, open(kp, "w"))
    abend = {"p": p, "median": 0.8, "stunde_utc": 19.55, "azimut": 305.0,
             "dt_h": 0.5, "schirm": "mid", "A": 0.9, "sicht": 0.9,
             "weg": 0.5, "n_member": 51, "n_member_gesamt": 51,
             "verlauf": [{"lauf": "2026-06-18"}, {"lauf": gerechnet}]}
    json.dump({"berlin": {"abende": {HEUTE10: abend},
                          "alarme": dict(alarme or {}),
                          "tendenzen": dict(tendenzen or {}),
                          "laeufe": {HEUTE10: {"abends": "x"}}}},
              open(zp, "w"))
    gesendet = []

    def sende(topic, titel, text, prio="default", klick=None):
        gesendet.append((topic, prio, klick))
        if sende_wirft:
            raise urllib.error.URLError("ntfy nicht erreichbar (Test)")
        return 200
    alt = (alarm.BASIS, alarm.sende, alarm.warte_auf_netz, alarm.im_laufenster,
           alarm.modelllauf, alarm.melde)
    alarm.BASIS = d
    alarm.sende = sende
    alarm.warte_auf_netz = lambda *a, **k: None
    alarm.im_laufenster = lambda *a, **k: (None, "ausserhalb (Test)")
    alarm.modelllauf = lambda m: "2026-06-20T00:00+00:00"
    alarm.melde = lambda *a: None
    sicher, sys.argv = sys.argv, ["alarm.py", "--konfig", kp, "--geplant",
                                  "--jetzt", "%sT%s" % (HEUTE10, uhr_utc)]
    ende = None
    try:
        alarm.main()
    except SystemExit as ex:
        ende = ex
    finally:
        sys.argv = sicher
        (alarm.BASIS, alarm.sende, alarm.warte_auf_netz, alarm.im_laufenster,
         alarm.modelllauf, alarm.melde) = alt
    z = json.load(open(zp))
    shutil.rmtree(d, ignore_errors=True)
    return z["berlin"].get("alarme", {}), gesendet, ende


al, ges, ende = tick("10:20")
pruefe(len(ges) == 1 and HEUTE10 in al,
       "12:20 Ortszeit, unbedient, p ueber der Schwelle: nachgesendet und "
       "gebucht (%d gesendet)" % len(ges))
pruefe(bool(ges) and ges[0][1] == "high" and (ges[0][2] or "").endswith(
       "#" + HEUTE10), "... als Alarm (high) mit Klickziel auf den Abend")
pruefe(ende is None, "... ohne Exitgrund (%s)" % ende)
al, ges, _e = tick("11:20", alarme={HEUTE10: {"p": 0.6}})
pruefe(not ges, "schon gebucht: kein zweiter Push (Idempotenz)")
al, ges, _e = tick("03:20")
pruefe(not ges, "05:20 Ortszeit: nachts wird nicht nachgesendet")
al, ges, _e = tick("19:40")
pruefe(not ges, "nach Sonnenuntergang: nichts mehr")
al, ges, _e = tick("10:20", p=0.1)
pruefe(not ges, "unter der Schwelle: nichts")
al, ges, ende = tick("10:20", sende_wirft=True)
pruefe(len(ges) == 1 and not al,
       "Nachsenden scheitert: versucht, NICHT gebucht")
pruefe(isinstance(ende, SystemExit) and "Push nicht gesendet" in str(ende.code),
       "... und der Tick endet mit Exitgrund (%s)" % ende)
al, ges, _e = tick("07:20", gerechnet="2026-06-19")
pruefe(not ges, "Zahl von gestern: kein Alarm, bevor ein Lauf von heute rechnet")
al, ges, _e = tick("10:20", tendenzen={HEUTE10: {"p": 0.6}})
pruefe(len(ges) == 1 and HEUTE10 in al,
       "eine Tendenz vom Vortag sperrt das Nachsenden nicht")

print("\n11. T-0104 (G3): vorab leise Tendenz, am Tag selbst eigener Alarm")
# Zwei Laeufe an zwei Tagen gegen denselben Zustand.  Gemessen wird, was
# gesendet wird: Titel, Prioritaet und Ziel, nicht die Buchung allein.
MORGEN = str(HEUTE_TAG + _dt.timedelta(days=1))


def meldungen(vorher, jetzt):
    del DETAILS[:]
    z_, _g, _d, _ende = lauf(sende_wirft=False, vorher=vorher, jetzt=jetzt)
    return z_, {k.partition("#")[2]: (ti, pr) for _t, k, ti, pr in DETAILS}


z, m = meldungen(None, MITTAGS)
pruefe(m.get(str(HEUTE_TAG)) == ("Streulicht Berlin", "high"),
       "heute: Alarm mit Prioritaet high (%s)" % (m.get(str(HEUTE_TAG)),))
pruefe(m.get(MORGEN) == ("Tendenz Berlin", "low"),
       "morgen: Tendenz mit Prioritaet low (%s)" % (m.get(MORGEN),))
pruefe(sorted(z["berlin"]["alarme"]) == [str(HEUTE_TAG)]
       and MORGEN in z["berlin"]["tendenzen"],
       "als Alarm gebucht ist nur der heutige Abend")
z, m = meldungen(z, "%sT12:00" % HEUTE_TAG)
pruefe(not m, "zweiter Lauf am selben Tag: keine Wiederholung (%d)" % len(m))
z, m = meldungen(z, "%sT10:00" % MORGEN)
pruefe(m.get(MORGEN) == ("Streulicht Berlin", "high"),
       "am Tag selbst kommt der Alarm trotz frueherer Tendenz (%s)"
       % (m.get(MORGEN),))
pruefe(sorted(z["berlin"]["alarme"]) == [str(HEUTE_TAG), MORGEN]
       and [v for v in m.values() if v[1] == "high"] == [m.get(MORGEN)],
       "und nur dieser eine")
# Ortsdatum, nicht UTC: 22:30 UTC ist in Berlin schon der naechste Tag.
pruefe(alarm.push_art("2026-06-21", _dt.date(2026, 6, 20))[0] == "tendenzen"
       and alarm.push_art("2026-06-20", _dt.date(2026, 6, 20))[0] == "alarme",
       "push_art: Vorlauf 1 ist Tendenz, Vorlauf 0 Alarm")

print()
if fehler:
    print("FEHLGESCHLAGEN: %d" % len(fehler))
    raise SystemExit(1)
print("alle Pruefungen bestanden")
