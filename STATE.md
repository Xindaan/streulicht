# STATE

Stand 14.12.2026. Langtext bis 13.10.: `docs/state_archiv_2026-10-21.md` (wortgleich).

## Ziel

Bis zu zehn Abende voraus eine Wahrscheinlichkeit fuer einen
aussergewoehnlichen Sonnenuntergang in Berlin melden (belastbar ab etwa ein
bis drei Tagen, weiter voraus nur Tendenz; T-0085) — und den Abend danach
zeigen.

Erfolgskriterium (Vorschlag, vom Maintainer unbestaetigt): Nach 6-8 Wochen
Livebetrieb zeigt die Bilanzseite Trefferquote und Alarmrate gegen die Noten
des Maintainers; die Alarmrate liegt in der Naehe der geeichten 18,5
Ausloesungen/Jahr (T-0020, T-0035), und kein Tag bleibt ohne Lauf, ohne dass
der Waechter es meldet.

## Status

- Betrieb: vier launchd-Agenten (alarm, bewertung, erinnerung, seite;
  `betrieb/*.plist`, Interpreter `.venv/bin/python3`) plus GitHub-Action
  `.github/workflows/waechter.yml` (alle 6 h). Modell `ecmwf_ifs025`.
  09.10.-13.12.: 64 von 66 Tagen mit Lauf, seit ~02.12. keine Kontingentabbrueche.
- Pruefung: `.claude/skills/verify` (ein Befehl, ~30 s, ohne Netz, ohne Push).
  Teststand 14.12.: 971 Python-Pruefungen in 33 Dateien + 64 JS gruen.
- Grundreview 14.12. (`docs/grundreview_2026-12-14.md`): Betrieb stabil, aber
  die Bilanz misst nichts, Noten versiegt (Nov 1, Dez 0), beide Alarmabende
  unbewertet; zwei Fehler (G4 Bilanz, G5 Push am Abend) -> T-0102 bis T-0107.
- Branch `claude/gifted-noether-02b2b0`: T-0088 und Grundreview, nicht gemergt.
- Repo ist PUBLIC, pre-push-Guard aktiv (`tools/install_push_guard.sh`).

## Live-Risiken / Stolpersteine

- Kontingent: zwei volle Laeufe liegen knapp unter dem Tageslimit 10.000;
  Gardena teilt die IP. Jeder Zusatzabruf muss in diese Bilanz.
- Scheitert der Push im Abendlauf, holt ihn kein Lauf am selben Abend nach (G5, T-0104).
- Das Erfolgskriterium ist mit heutiger Datenlage nicht pruefbar (keine
  Treffer-Definition, ~3 Alarme in 8 Wochen, Winter fast ohne Ereignisse).
- s* ist modellspezifisch: Umschalten auf WN3 nur mit `schwelle_score` 0,7144
  UND `schwelle_score_modell` "weathernext3" (Riegel in `alarm.py`).

## Bei Dir

- T-0102: Was ist ein Treffer (Vorschlag Note >= 4) - und Erfolgskriterium
  neu fassen (Vorschlag im Grundreview Abschnitt 5).
- T-0105: Kommt die Abenderinnerung am Telefon noch an? Noten an
  auffaelligen Abenden mit normaler Prioritaet erfragen?
- T-0106: WN3 parken (dann entfaellt die Cloud-/Geldfrage aus T-0072)?
- T-0104 (G3), T-0099, T-0100: je Vorlage in `docs/entscheidungen-2026-12-14.md` bzw. im Task.
- Offen wie bisher: `gardena-wetter` in Historie/TASK/Review-Doku (T-0089);
  Repo-Secret `NTFY_WAECHTER` (T-0075); Topic `ntfy_erinnerung` (T-0077,
  Erinnerung laeuft ueber das oeffentliche Topic); `sicherung_ordner` (T-0081).

## Next actions

1. T-0103: `raeume()` behaelt Alarmabende, 26.09./30.09. aus dem Archiv nachtragen.
2. T-0104 Teil G5: Push am Abend wiederholen, Abendfenster bei Fehlschlag nicht buchen.
3. T-0102: Bilanz rechnen (nach Treffer-Definition).

## Termine

- Fruehjahr 2027: Q fuer "auffaellig" (T-0101), s*/p* aus dem Livearchiv
  (T-0020), s*_WN3 (T-0072) mit laengerer Referenz.
- Winter/Fruehjahr 2026/27: Vorlauf-Aussage (T-0085) neu messen.

## Letzte Done

- 14.12.2026 Grundreview: `docs/grundreview_2026-12-14.md`, Tasks T-0102 bis T-0107.
- 14.12.2026 T-0088: Note 18.08. -> 17.08. umgebucht; Vorlagen T-0099, T-0100; T-0101.
- 08.12.2026 T-0072 (Teil): s*_WN3 vorlaeufig, WN3-Weg in `alarm.py` mit Riegel.
- 08.12.2026 T-0091 (Auslieferung): kein Push ohne Pflichtseite, Fingerabdruck mit Namen.
- 08.12.2026 T-0090: Alarm sofort unter Sperre gebucht, `versand.py`.
<!-- snapshot-ende -->
