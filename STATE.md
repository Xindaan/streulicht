# STATE

Stand 24.12.2026. Langtext bis 13.10.: `docs/state_archiv_2026-10-21.md` (wortgleich).

## Ziel

Bis zu zehn Abende voraus eine Wahrscheinlichkeit fuer einen
aussergewoehnlichen Sonnenuntergang in Berlin melden (belastbar ab etwa ein
bis drei Tagen, weiter voraus nur Tendenz; T-0085) — und den Abend danach
zeigen.

Erfolgskriterium (Maintainer 14.12.2026, Zahl vom 24.12.2026): Bis
30.06.2027 liegen mindestens 70 gesehene, bewertete Abende vor, darunter alle
Alarmabende; die Bilanzseite zeigt Trefferquote (Treffer = Note >= 4) und
Alarmrate gegen die Monatsklimatologie mit Unsicherheit.

## Status

- Betrieb: vier launchd-Agenten (alarm, bewertung, erinnerung, seite;
  `betrieb/*.plist`, Interpreter `.venv/bin/python3`) plus GitHub-Action
  `.github/workflows/waechter.yml` (alle 6 h). Modell `ecmwf_ifs025`.
- Pruefung: `.claude/skills/verify` (ein Befehl, ~30 s, ohne Netz, ohne Push).
  Teststand 24.12.: 988 Python-Pruefungen in 32 Dateien + 65 JS gruen; ohne
  Betriebsdaten (`--ohne-daten`) 933 + 65.
- Grundreview 14.12. umgesetzt (T-0100, T-0102 bis T-0107): Bilanzseite rechnet,
  Alarm hoerbar erst am Tag selbst (davor leise Tendenz), Noten an auffaelligen
  Abenden immer erfragt, Nachtlauf weg, Vormittagslauf ruht November bis Januar.
- Bilanz (22.12.): 29 gueltige Noten; 3 Alarme an 108 Abenden gegen 6,3
  erwartete (95 %: 2 bis 11), keiner davon benotet; Rangkorrelation +0,22
  (-0,26 bis +0,62, n = 19).
- Analyse-Skripte liegen in `archiv/`, WeatherNext 3 auf dem lokalen Branch
  `park/wn3-2026-12`.
- Der Code vom 22.12. ist in main und ausgeliefert; Abendlauf 23.12. sauber
  (75 s, 11 Abende, kein Push), Vormittagslauf blieb wie gewollt aus.
- Nicht gemergt: Branch `claude/grundreview-t0102-t0107-e38941` mit T-0093,
  T-0095 und den Entscheidungen vom 24.12.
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
- Freigabe zum Merge und Push des Branches vom 24.12.
- `gardena-wetter` in Historie/TASK/Review-Doku (T-0089);
  Repo-Secret `NTFY_WAECHTER` (T-0075); Topic `ntfy_erinnerung` (T-0077,
  Erinnerung laeuft ueber das oeffentliche Topic); `sicherung_ordner` (T-0081).

## Next actions

1. Branch vom 24.12. mergen und ausliefern, sobald freigegeben.
2. T-0096: Widersprueche der README bereinigen.
3. T-0094: Befunde zu `klimatologie.py` pruefen (Rest liegt im Archiv).

## Termine

- Fruehjahr 2027: Q fuer "auffaellig" (T-0101), s*/p* aus dem Livearchiv (T-0020).
- 30.06.2027: Erfolgskriterium (70 gesehene, bewertete Abende).
- Winter/Fruehjahr 2026/27: Vorlauf-Aussage (T-0085) neu messen.

## Letzte Done

- 24.12.2026 T-0093: Prognose- und Bewertungsseite sagen dasselbe.
- 24.12.2026 T-0095: alle Tests laufen ohne Betriebsdaten.
- 24.12.2026 T-0105/T-0106: Kriterium 70 Noten, Winterpause bestaetigt.
- 22.12.2026 T-0091/T-0092: Lauftag in Ortszeit, eigene tmp-Datei je Schreiber.
- 22.12.2026 T-0100/T-0106: Nachtlauf weg, Winterpause, WN3 geparkt, `archiv/`.
<!-- snapshot-ende -->
