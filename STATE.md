# STATE

Stand 14.12.2026. Langtext bis 13.10.: `docs/state_archiv_2026-10-21.md` (wortgleich).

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
  09.10.-13.12.: 64 von 66 Tagen mit Lauf, seit ~02.12. keine Kontingentabbrueche.
- Pruefung: `.claude/skills/verify` (ein Befehl, ~30 s, ohne Netz, ohne Push).
  Teststand 14.12.: 983 Python-Pruefungen in 33 Dateien + 64 JS gruen.
- Grundreview 14.12. (`docs/grundreview_2026-12-14.md`): Betrieb stabil, aber
  die Bilanz misst nichts, Noten versiegt (Nov 1, Dez 0), beide Alarmabende
  unbewertet; zwei Fehler (G4 Bilanz, G5 Push am Abend) -> T-0102 bis T-0107.
- Branch `claude/gifted-noether-02b2b0` (nicht gemergt): T-0088, Grundreview,
  Entscheidungen, T-0103 (Alarmabende bleiben), T-0104 G5 (Nachsenden), T-0099.
- Repo ist PUBLIC, pre-push-Guard aktiv (`tools/install_push_guard.sh`).

## Live-Risiken / Stolpersteine

- Kontingent: zwei volle Laeufe liegen knapp unter dem Tageslimit 10.000;
  Gardena teilt die IP. Jeder Zusatzabruf muss in diese Bilanz.
- Bis zum Merge laeuft der Betrieb auf `main`: kein Nachsenden (G5), und
  `raeume()` loescht die am 14.12. nachgetragenen Alarmabende 26.09./30.09.
  beim naechsten Lauf wieder (nach dem Merge erneut nachtragen, T-0103).
- Noten versiegt (Nov 1, Dez 0), obwohl die Erinnerung ankommt: ohne Noten
  ist das Erfolgskriterium nicht erreichbar (T-0105).
- WN3 wird geparkt (T-0106); bis dahin bleibt der Riegel in `alarm.py`
  (`schwelle_score_modell`) die Sperre gegen ein versehentliches Umschalten.

## Bei Dir

- Noten abgeben, vor allem an Abenden mit "auffaellig"/"selten" (Erfolgskriterium).
- Offen wie bisher: `gardena-wetter` in Historie/TASK/Review-Doku (T-0089);
  Repo-Secret `NTFY_WAECHTER` (T-0075); Topic `ntfy_erinnerung` (T-0077,
  Erinnerung laeuft ueber das oeffentliche Topic); `sicherung_ordner` (T-0081).

## Next actions

1. Nach dem Merge: T-0103 Nachtrag 26.09./30.09. erneut laufen lassen.
2. T-0102: Bilanz rechnen (Treffer = Note >= 4, Kriterium steht oben).
3. T-0105: Noten an auffaelligen/seltenen Abenden mit normaler Prioritaet erfragen.

## Termine

- Fruehjahr 2027: Q fuer "auffaellig" (T-0101), s*/p* aus dem Livearchiv (T-0020).
- 30.06.2027: Erfolgskriterium (100 gesehene, bewertete Abende).
- Winter/Fruehjahr 2026/27: Vorlauf-Aussage (T-0085) neu messen.

## Letzte Done

- 14.12.2026 T-0104 G5: Leerlauf-Tick sendet gescheiterten Push fuer heute nach.
- 14.12.2026 T-0103: `raeume()` behaelt Alarmabende; 26.09./30.09. nachgetragen.
- 14.12.2026 T-0099: Ausnahme Tippziele (>= 24 px) mit Breitentest.
- 14.12.2026 Grundreview + Entscheidungen: T-0102 bis T-0107, Erfolgskriterium neu.
- 14.12.2026 T-0088: Note 18.08. -> 17.08. umgebucht; Vorlagen T-0099, T-0100.
<!-- snapshot-ende -->
