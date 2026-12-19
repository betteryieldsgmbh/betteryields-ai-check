---
name: roadmap-generator
description: Use when asked to build, refresh or publish a project roadmap (Fahrplan, status page, progress report) from a project folder, on request or every hour. A row counts as done only with a proof that exists in the folder (a run log with [OK], a test file, a file:line reference); a missed deadline needs a written reason; every round gets a new address and the previous one stays readable. Prevents the failure where a plan says "done" because someone typed it.
license: MIT
metadata:
  author: betteryields GmbH
  version: "1.0.0"
  homepage: https://www.myaisen.com
  source: https://github.com/betteryieldsgmbh/betteryields-ai-check
---

# roadmap-generator: der Fahrplan, der sich selbst belegt

## Warum es diesen Skill gibt

Ein Projektplan sagt „fertig“, weil es jemand eingetragen hat. Ein KI-Assistent
trägt „fertig“ mit derselben Sicherheit ein, ob ein Test lief oder nicht. Und ein
Termin, der gerissen ist, verschwindet still aus der Liste oder bekommt einfach
ein neues Datum. Sie sehen dem Plan nicht an, was davon belegt ist.

**Die Lücke ist im Aufbau:** ein Haken ohne Beleg ist eine Behauptung. Dieser Skill
lässt den Haken nur zu, wenn der Beleg im Projektordner liegt, und rechnet die
Kopfzahlen aus den Belegen, nicht aus den Haken.

## Die Regel

1. **Erledigt nur mit Beleg.** Eine Zeile mit `done: true` braucht einen `proof`,
   der im Projektordner nachprüfbar ist:
   - ein Lauf-Protokoll (`runs/8812.log`), in dem eine Zeile `[OK]` steht,
     optional mit Zeile (`runs/8812.log:40`, dann muss genau dort `[OK]` stehen);
   - eine Testdatei, die existiert (`tests/test_export.py`);
   - eine Fundstelle `<datei>:<zeile>`, deren Zeile existiert.
   Fehlt der Beleg, zählt die Zeile als `UNPROVEN` und nicht als erledigt.
2. **Jeder gerissene Termin hat einen Grund.** Ist `due` vorbei und die Zeile
   nicht belegt erledigt, braucht sie `reason`: eine Datei im Ordner mit der
   Begründung. Ohne sie ist die Runde rot.
3. **Nichts geschätzt.** Fehlt ein Wert, steht „nicht gemessen“, nie eine Zahl.
4. **Jede Runde eine neue Adresse.** Die Seite heißt `roadmap-<JJJJMMTT-HHMM>.html`;
   die vorige bleibt liegen und wird verlinkt. Ältere Stände werden nie überschrieben.
5. **Die Meldung nach jeder Runde** hat immer dieselben 6 Zeilen, in dieser
   Reihenfolge: Fahrplan (Link, Stand, Uhrzeit), Antwort, In Arbeit, Offene
   Entscheidungen, Abzusegnen, Überschrittene Termine.

## So läuft eine Runde

```
python3 scripts/roadmap.py check <projektordner>              # nur prüfen
python3 scripts/roadmap.py build <projektordner> --out <ordner> # prüfen, Seite und Meldung schreiben
```

Der Projektordner trägt eine Datei `roadmap.json`. Ihr Aufbau steht in
`references/kern.md`; ein vollständiges Beispiel liegt in `references/beispiel/`.
Der Assistent ändert für eine Runde nur `roadmap.json` (Stand, Prozent, Belege),
ruft `build` auf und gibt die Meldung weiter. Endet `check` oder `build` mit Exit 1,
wird nichts veröffentlicht: ein gerissener Termin ohne Grund-Datei oder eine
unlesbare `roadmap.json`. Eine unbelegte Zeile hält die Runde nicht an; sie steht
als `UNPROVEN` auf der Seite und zählt nicht als erledigt.

## Der Rundenblock: dieselbe Regel in jeder Sprache

Wie der Lieferblock von `show-your-work` steht der Rundenblock aus festen Token,
die ein Programm in jeder Sprache lesen kann; der Inhalt bleibt in Ihrer Sprache.
So sieht der Block für den Beispielordner aus (`build references/beispiel --now 2026-12-19T14:06`):

```
[ROADMAP]
AS-OF: 2026-12-19 14:06 UTC
HEAD: done 2 | planned 2 | overdue 1 | unproven 1
DONE: R1 Export als PDF | PROOF: runs/8812.log:3 [OK]
DONE: R2 Suche nach Bestellnummer | PROOF: tests/test_suche.py
UNPROVEN: R3 Datenimport aus CSV | PROOF: tests/test_import.py fehlt / missing
OVERDUE: R4 Anmeldung per SSO | DUE: 2026-12-18 12:00 UTC | REASON: verzug/sso.md
PLANNED: R5 Druckansicht | DUE: 2026-12-22 18:00 UTC | PCT: 40
PLANNED: R6 Hilfe-Seite | DUE: 2026-12-23 12:00 UTC | PCT: nicht gemessen
OPEN: Farbe der Kopfzeile
ADDRESS: roadmap-20261219-1406.html | PREVIOUS: keine
[/ROADMAP]
```

## Was dieser Skill nicht kann

Er prüft, dass ein Beleg da ist, nicht, dass der Test das Richtige testet. Aber
ein hingeschriebener Beleg ist nachprüfbar, ein Haken ohne Beleg nicht. Fehlt ein
Beleg, sagt die Seite es selbst.
