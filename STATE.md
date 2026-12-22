# STATE

Stand 22.12.2026. Langtext bis 13.10.: `docs/state_archiv_2026-10-21.md` (wortgleich).

## Ziel

Bis zu zehn Abende voraus eine Wahrscheinlichkeit fuer einen
aussergewoehnlichen Sonnenuntergang in Berlin melden (belastbar ab etwa ein
bis drei Tagen, weiter voraus nur Tendenz; T-0085) — und den Abend danach
zeigen.

Erfolgskriterium (Maintainer 14.12.2026, nach Vorschlag im Grundreview): Bis
30.06.2027 liegen mindestens 100 gesehene, bewertete Abende vor, darunter alle
Alarmabende; die Bilanzseite zeigt Trefferquote (Treffer = Note >= 4) und
Alarmrate gegen die Monatsklimatologie mit Unsicherheit.

## Status

- Betrieb: vier launchd-Agenten (alarm, bewertung, erinnerung, seite;
  `betrieb/*.plist`, Interpreter `.venv/bin/python3`) plus GitHub-Action
  `.github/workflows/waechter.yml` (alle 6 h). Modell `ecmwf_ifs025`.
- Pruefung: `.claude/skills/verify` (ein Befehl, ~40 s, ohne Netz, ohne Push).
  Teststand 22.12.: 873 Python-Pruefungen in 28 Dateien + 64 JS gruen.
- Grundreview 14.12. umgesetzt (T-0100, T-0102 bis T-0107): Bilanzseite rechnet,
  Alarm hoerbar erst am Tag selbst (davor leise Tendenz), Noten an auffaelligen
  Abenden immer erfragt, Nachtlauf weg, Vormittagslauf ruht November bis Januar.
- Bilanz (22.12.): 29 gueltige Noten; 3 Alarme an 108 Abenden gegen 6,3
  erwartete (95 %: 2 bis 11), keiner davon benotet; Rangkorrelation +0,22
  (-0,26 bis +0,62, n = 19).
- Analyse-Skripte liegen in `archiv/`, WeatherNext 3 auf dem lokalen Branch
  `park/wn3-2026-12`.
- Repo ist PUBLIC, pre-push-Guard aktiv (`tools/install_push_guard.sh`).

## Live-Risiken / Stolpersteine

- Kontingent: zwei volle Laeufe liegen knapp unter dem Tageslimit 10.000;
  Gardena teilt die IP. Jeder Zusatzabruf muss in diese Bilanz.
- Ohne Noten an Alarmabenden bleibt die Trefferquote leer.
- November bis Januar laeuft nur der Abendlauf: ein Alarm kommt dann erst rund
  2,5 h vor Sonnenuntergang.
- Modellwechsel nur zusammen mit `schwelle_score_modell`, sonst bricht der Lauf ab.

## Bei Dir

- Noten abgeben, vor allem an Abenden mit "auffaellig"/"selten".
- Zwei Vorlagen in `docs/entscheidungen-2026-12-22.md`: Erfolgskriterium
  gegen Fragelast (T-0105), Pausenmonate des Vormittagslaufs (T-0106).
- `gardena-wetter` in Historie/TASK/Review-Doku (T-0089);
  Repo-Secret `NTFY_WAECHTER` (T-0075); Topic `ntfy_erinnerung` (T-0077,
  Erinnerung laeuft ueber das oeffentliche Topic); `sicherung_ordner` (T-0081).

## Next actions

0. Merge von `claude/grundreview-t0102-t0107-e38941` (Gate 22.12.: frei).
   Unmittelbar davor, nicht ueber einen :20-Tick hinweg, im Hauptcheckout:
   `.venv/bin/python3 -c "import json; z=json.load(open('daten/zustand.json')); print([(o,t,e) for o,d in z.items() if isinstance(d,dict) for t,e in (d.get('alarme') or {}).items() if str((e or {}).get('gesendet',''))[:10] < t])"`
   Soll: `[]`. Sonst hielte der neue Code den Abend fuer schon gemeldet.
1. T-0105: Antwort zu Vorlage 1 eintragen, Kriterium oben anpassen.
2. T-0093: Widersprueche der Seiten als Vorlage aufbereiten.
3. T-0095: getrackter Testdatensatz, damit die Tests ohne Betriebsdaten laufen.

## Termine

- Fruehjahr 2027: Q fuer "auffaellig" (T-0101), s*/p* aus dem Livearchiv (T-0020).
- 30.06.2027: Erfolgskriterium (100 gesehene, bewertete Abende).
- Winter/Fruehjahr 2026/27: Vorlauf-Aussage (T-0085) neu messen.

## Letzte Done

- 22.12.2026 T-0091/T-0092: Lauftag in Ortszeit, eigene tmp-Datei je Schreiber.
- 22.12.2026 T-0100/T-0106: Nachtlauf weg, Winterpause, WN3 geparkt, `archiv/`.
- 22.12.2026 T-0107: Netzfehler im Notenabruf leise, p vor Rang.
- 22.12.2026 T-0105: auffaellige Abende immer und hoerbar erfragen.
- 22.12.2026 T-0102/T-0104: Bilanz rechnet; Tendenz leise, Alarm am Tag.
<!-- snapshot-ende -->
