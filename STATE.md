# STATE

Stand 08.12.2026. Langtext bis 13.10.: `docs/state_archiv_2026-10-21.md` (wortgleich).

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
  `.github/workflows/waechter.yml` (alle 6 h). Pass-2-Deckel 200, ein Lauf
  ca. 4.160 Kontingent-Einheiten. Modell `ecmwf_ifs025`.
- Pruefung: `.claude/skills/verify` baut die Seiten im Sandkasten und faehrt
  alle Tests (ein Befehl, rund 30 s, ohne Netz, ohne Push). Teststand
  08.12.: 967 Python-Pruefungen in 33 Dateien + 64 JS gruen.
- Branch `versand-2026-12` (Worktree `~/src/.worktrees/wetter-versand`),
  nicht gemergt, nicht gepusht: T-0090 Versand, T-0091 Auslieferung,
  T-0072 WN3-Weg in `alarm.py` (abgeschaltet hinter Schwellenriegel).
- WN3 (T-0072): s*_WN3 = 0,7144 vorlaeufig entschieden (08.12.); es fehlen
  Uebergabe-Erzeuger in `wn3.py`, Abholschritt, Vehikel und Bucket.
- Repo ist PUBLIC, pre-push-Guard aktiv (`tools/install_push_guard.sh`).

## Live-Risiken / Stolpersteine

- Kontingent: zwei volle Laeufe (8.320) liegen knapp unter dem Tageslimit
  10.000; Gardena teilt die IP. Jeder Zusatzabruf muss in diese Bilanz.
- Bis zum Merge des Branches: Alarm kann bei zwei Orten doppelt gehen,
  ohne `web/index.html` verschwindet die Prognoseseite beim Force-Push.
- Agenten scheitern still (T-0040, offen; T-0075 deckt nur das Seitenalter ab).
- s* ist modellspezifisch: Umschalten auf WN3 nur mit `schwelle_score` 0,7144
  UND `schwelle_score_modell` "weathernext3" (Riegel in `alarm.py`).
- Die Quantilbruecke Analyse -> ENS-Member ist nie gemessen (T-0020); fuer
  WN3 gilt dieselbe offene Bruecke p50-Feld -> Member.

## Bei Dir

- Branch `versand-2026-12` in main mergen (oder mich beauftragen), danach
  `bash tools/install_push_guard.sh` im Haupt-Checkout und Push.
- T-0072: Ja oder Nein zu Vehikel (e2-micro / Cloud Run) und Bucket in der
  Cloud - beides kostet ggf. Geld.
- `gardena-wetter` steht in der veroeffentlichten Historie (e5a2480), in
  TASK.md und `docs/review-2026-10-09.md`: so lassen oder auch dort tilgen?
- Optional Repo-Secret `NTFY_WAECHTER` (T-0075); neues Topic `ntfy_erinnerung`
  (T-0077); `sicherung_ordner` und Time-Machine-Ziel (T-0081).
- Erfolgskriterium oben bestaetigen oder korrigieren.

## Next actions

1. T-0072: `wn3.py` voller Lauf schreibt Uebergabeformat inkl. Pass-2-Zellen,
   dann Abholschritt (nach Ja zu Vehikel/Bucket).
2. T-0097: Gate-Befunde, zuerst `erinnerung.py` sofort buchen (wie T-0090);
   WN3-Zeitabdeckung vor jedem Umschalten.
3. T-0008 Dispersion und Skill ueber Vorlauf (nach Winter/Fruehjahr).

## Termine

- 16.10. bis 30.10.2026 verstrichen: s*/p* aus dem Livearchiv nachziehen (T-0020) offen.
- Fruehjahr 2027: s*_WN3 mit laengerer Referenz nachmessen (T-0072).
- Winter/Fruehjahr 2026/27, undatiert: Q fuer "auffaellig" (T-0084) und
  Vorlauf-Aussage (T-0085) neu messen.

## Letzte Done

- 08.12.2026 T-0072 (Teil): s*_WN3 vorlaeufig, WN3-Weg in `alarm.py` mit Riegel.
- 08.12.2026 T-0091 (Auslieferung): kein Push ohne Pflichtseite, Fingerabdruck mit Namen.
- 08.12.2026 T-0090: Alarm sofort unter Sperre gebucht, `versand.py`.
- 21.11.2026 T-0091/T-0092/T-0094 (Teile): Guard fail-closed, Deckel 200, `wn3.py` ohne Vorgabe.
- 21.11.2026 Aufraeumlauf: verify-Skill, 4 Fehler, Tests, toter Code, Dopplungen.
<!-- snapshot-ende -->
