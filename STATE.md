# STATE

Stand 01.01.2027. Langtext bis 13.10.: `docs/state_archiv_2026-10-21.md` (wortgleich).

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

- T-0108: Pro Abend teilen sich Bewertung und Schnitt die Zellzuordnung.

- Betrieb: vier launchd-Agenten (alarm, bewertung, erinnerung, seite;
  `betrieb/*.plist`, Interpreter `.venv/bin/python3`) plus GitHub-Action
  `.github/workflows/waechter.yml` (alle 6 h). Modell `ecmwf_ifs025`.
- Pruefung: `.claude/skills/verify` (ein Befehl, ~30 s, ohne Netz, ohne Push).
  Voller Lauf am 01.01.2027 mit drei Seiten, 996 Python- und 65 JS-Pruefungen bestanden.
- Grundreview 14.12. umgesetzt (T-0100, T-0102 bis T-0107): Bilanzseite rechnet,
  Alarm hoerbar erst am Tag selbst (davor leise Tendenz), Noten an auffaelligen
  Abenden immer erfragt, Nachtlauf weg, Vormittagslauf ruht November bis Januar.
- Bilanz (22.12.): 29 gueltige Noten; 3 Alarme an 108 Abenden gegen 6,3
  erwartete (95 %: 2 bis 11), keiner davon benotet; Rangkorrelation +0,22
  (-0,26 bis +0,62, n = 19).
- Analyse-Skripte liegen in `archiv/`, WeatherNext 3 auf dem lokalen Branch
  `park/wn3-2026-12`.
- Der Code vom 24.12. (T-0093, T-0095, Entscheidungen) ist in main, gepusht
  und ausgeliefert (`gh-pages` 25.12. 01:00); Verify 25.12. gruen.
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
- `gardena-wetter` in Historie/TASK/Review-Doku (T-0089);
  Repo-Secret `NTFY_WAECHTER` (T-0075); Topic `ntfy_erinnerung` (T-0077,
  Erinnerung laeuft ueber das oeffentliche Topic); `sicherung_ordner` (T-0081).

## Next actions

1. T-0096: Widersprueche der README bereinigen.
2. T-0094: Befunde zu `klimatologie.py` pruefen (Rest liegt im Archiv).

## Termine

- Fruehjahr 2027: Q fuer "auffaellig" (T-0101), s*/p* aus dem Livearchiv (T-0020).
- 30.06.2027: Erfolgskriterium (70 gesehene, bewertete Abende).
- Winter/Fruehjahr 2026/27: Vorlauf-Aussage (T-0085) neu messen.

## Letzte Done

- 01.01.2027 T-0108: Weniger wiederholte Arbeit im Vorhersagelauf.

- 25.12.2026 Branch vom 24.12. in main, ausgeliefert, Verify gruen.
- 24.12.2026 T-0093: Prognose- und Bewertungsseite sagen dasselbe.
- 24.12.2026 T-0095: alle Tests laufen ohne Betriebsdaten.
- 24.12.2026 T-0105/T-0106: Kriterium 70 Noten, Winterpause bestaetigt.
<!-- snapshot-ende -->
