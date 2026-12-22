"""Die Kennzahlen der Bilanzseite: aus Noten, Alarmen und Tagesarchiv (T-0102).

Nur Rechnung, kein HTML und kein Schreiben - die Seite baut `bisher.py`.

FESTLEGUNGEN (Maintainer, 14.12.2026):
  * Treffer = Note >= 4.  "nicht gesehen" (Note 0) zaehlt nirgends mit.
  * Die Alarmrate steht gegen die Monatsklimatologie, mit Unsicherheit.

WAS ALS PROGNOSE EINES ABENDS GILT.  Der letzte archivierte Lauf vor seinem
Sonnenuntergang, gerechnet nach der Advektionskorrektur (T-0063); aeltere
Zahlen beschreiben einen verschobenen Faecher.  Quelle ist das Tagesarchiv
und nicht der Zustand: dort fehlen unbewertete Abende nach 30 Tagen
(`alarm.raeume`), hier stehen alle, samt den Scores der einzelnen Modelllaeufe.
Die Stufe rechnet deshalb fuer alle Abende nach der heutigen Regel (T-0084).

UNSICHERHEIT.
  Trefferquote       Wilson-Intervall.
  erwartete Alarme   Summe der Monatsanteile >= s*, dazu das mittlere
                     95-%-Band der Summe unabhaengiger Ja/Nein-Abende.
                     Aufeinanderfolgende Abende haengen zusammen, das echte
                     Band ist also eher breiter.
  Rangkorrelation    Spearman mit mittleren Raengen bei Gleichstand, Band
                     ueber Fishers z mit dem Standardfehler nach Bonett und
                     Wright (2000): sqrt((1 + rho^2 / 2) / (n - 3)).

Nur Standardbibliothek: der Seitenbau laeuft alle zehn Minuten.
"""
import glob
import json
import math
import os
from datetime import datetime, timedelta, timezone

import stufen

TREFFER_AB = 4
Z95 = 1.959964
STUFEN = ("selten", "auffaellig", "unauffaellig")


def gueltige_note(n):
    """Die Note 1-5 als Zahl, sonst None ("nicht gesehen", kaputt, fehlt)."""
    if isinstance(n, bool) or not isinstance(n, int) or not 1 <= n <= 5:
        return None
    return n


def letzte_prognosen(ordner, ab, melde=print):
    """{Abend: {geholt, p, median, scores, schwelle}} aus dem Tagesarchiv.

    Je Abend der juengste Lauf, der ab `ab` und vor dem Sonnenuntergang
    geholt wurde.  Eine unlesbare Archivdatei wird gemeldet und uebergangen:
    sie darf den Seitenbau nicht anhalten.
    """
    aus = {}
    for pfad in sorted(glob.glob(os.path.join(ordner, "*.json"))):
        try:
            with open(pfad) as f:
                d = json.load(f)
            geholt = datetime.fromisoformat(d["geholt"])
            if geholt.tzinfo is None:
                geholt = geholt.replace(tzinfo=timezone.utc)
            if geholt < ab:
                continue
            for tag, e in d["abende"].items():
                unter = (datetime.fromisoformat(tag).replace(tzinfo=timezone.utc)
                         + timedelta(hours=e["stunde_utc"]))
                if geholt >= unter:
                    continue
                if tag in aus and aus[tag]["geholt"] >= geholt:
                    continue
                aus[tag] = {"geholt": geholt, "p": e["p"], "median": e["median"],
                            "scores": [m["s"] for m in e["member"]
                                       if m and m.get("s") is not None],
                            "schwelle": d["schwelle_score"]}
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as ex:
            melde("   WARNUNG Archiv %s uebergangen (%s: %s)"
                  % (os.path.basename(pfad), type(ex).__name__, ex))
    return aus


def monatsanteil(klima, monat, schwelle):
    """Anteil der Klimatologie-Abende dieses Monats (1-12) mit Score >= Schwelle."""
    werte = [v["s"] for t, v in klima.items() if int(t[5:7]) == monat]
    if not werte:
        return None
    return sum(1 for s in werte if s >= schwelle) / len(werte)


def wilson(k, n):
    """95-%-Intervall des Anteils k/n, oder None ohne Faelle."""
    if n < 1:
        return None
    p, z2 = k / n, Z95 ** 2
    mitte = (p + z2 / (2 * n)) / (1 + z2 / n)
    halb = Z95 / (1 + z2 / n) * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n))
    return max(0.0, mitte - halb), min(1.0, mitte + halb)


def band_summe(anteile):
    """Mittleres 95-%-Band der Trefferzahl unabhaengiger Abende (exakt gefaltet)."""
    vert = [1.0]
    for q in anteile:
        neu = [0.0] * (len(vert) + 1)
        for k, w in enumerate(vert):
            neu[k] += w * (1 - q)
            neu[k + 1] += w * q
        vert = neu
    unten = oben = None
    summe = 0.0
    for k, w in enumerate(vert):
        summe += w
        if unten is None and summe >= 0.025:
            unten = k
        if oben is None and summe >= 0.975:
            oben = k
            break
    return unten, len(vert) - 1 if oben is None else oben


def raenge(werte):
    """Raenge ab 1, Gleichstand bekommt den mittleren Rang."""
    folge = sorted(range(len(werte)), key=lambda i: werte[i])
    aus = [0.0] * len(werte)
    i = 0
    while i < len(folge):
        j = i
        while j + 1 < len(folge) and werte[folge[j + 1]] == werte[folge[i]]:
            j += 1
        for k in range(i, j + 1):
            aus[folge[k]] = (i + j) / 2 + 1
        i = j + 1
    return aus


def spearman(x, y):
    """(rho, unten, oben) oder None (unter 5 Paaren oder eine Seite konstant)."""
    n = len(x)
    if n < 5:
        return None
    rx, ry = raenge(x), raenge(y)
    m = (n + 1) / 2
    sxx = sum((a - m) ** 2 for a in rx)
    syy = sum((b - m) ** 2 for b in ry)
    if sxx == 0 or syy == 0:
        return None
    rho = sum((a - m) * (b - m) for a, b in zip(rx, ry)) / math.sqrt(sxx * syy)
    rho = max(-1.0, min(1.0, rho))
    if abs(rho) > 1 - 1e-9:
        return rho, rho, rho
    z = math.atanh(rho)
    halb = Z95 * math.sqrt((1 + rho * rho / 2) / (n - 3))
    return rho, math.tanh(z - halb), math.tanh(z + halb)


def rechne(ort_zustand, prognosen, klima, schwelle_p, heute):
    """Alle Kennzahlen als dict.  `heute` (Ortsdatum) und spaeter zaehlen nicht.

    noten          gesehene, bewertete Abende insgesamt
    nicht_gesehen  Antworten mit Note 0
    alarme         vergangene Alarmabende
    alarm_noten    davon mit gueltiger Note
    treffer        davon mit Note >= 4;  trefferband: Wilson oder None
    verpasst       Note >= 4 ohne Alarm, unter den Abenden mit Prognose
    abende         vergangene Abende mit Prognose (Nenner der Alarmrate)
    alarme_dabei   Alarme an diesen Abenden
    erwartet       erwartete Zahl nach Monatsklimatologie;  erwartet_band
    je_stufe       {stufe: [Zahl der Noten 1..5]}, Abende mit Prognose und Note
    paare          Zahl dieser Abende;  rang: (rho, unten, oben) oder None
    """
    z = ort_zustand or {}
    grenze = str(heute)
    antworten = {t: e.get("bewertung") for t, e in (z.get("abende") or {}).items()
                 if t < grenze or e.get("bewertung") is not None}
    noten = {t: gueltige_note(n) for t, n in antworten.items()
             if gueltige_note(n) is not None}
    alarme = {t for t in (z.get("alarme") or {}) if t < grenze or t in noten}
    vorbei = {t: e for t, e in prognosen.items() if t < grenze}

    alarm_noten = [noten[t] for t in alarme if t in noten]
    treffer = sum(1 for n in alarm_noten if n >= TREFFER_AB)

    sortiert = sorted(v["s"] for v in klima.values())
    anteile, je_monat = [], {}
    for t, e in vorbei.items():
        schluessel = (int(t[5:7]), e["schwelle"])
        if schluessel not in je_monat:
            je_monat[schluessel] = monatsanteil(klima, *schluessel)
        anteile.append(je_monat[schluessel])
    vollstaendig = bool(anteile) and None not in anteile

    je_stufe = {s: [0] * 5 for s in STUFEN}
    x, y = [], []
    for t in sorted(set(noten) & set(prognosen)):
        e = prognosen[t]
        anteil = stufen.anteil_auffaellig(e["scores"], sortiert)
        if anteil is None:
            continue
        je_stufe[stufen.stufe(e["p"], anteil, schwelle_p)[1]][noten[t] - 1] += 1
        x.append(e["median"])
        y.append(noten[t])

    return {
        "noten": len(noten),
        "nicht_gesehen": sum(1 for n in antworten.values()
                             if n == 0 and not isinstance(n, bool)),
        "alarme": len(alarme), "alarm_noten": len(alarm_noten),
        "treffer": treffer, "trefferband": wilson(treffer, len(alarm_noten)),
        "verpasst": sum(1 for t, n in noten.items() if n >= TREFFER_AB
                        and t in prognosen and t not in alarme),
        "abende": len(vorbei), "alarme_dabei": len(alarme & set(vorbei)),
        "erwartet": sum(anteile) if vollstaendig else None,
        "erwartet_band": band_summe(anteile) if vollstaendig else None,
        "je_stufe": je_stufe, "paare": len(x), "rang": spearman(x, y)}
