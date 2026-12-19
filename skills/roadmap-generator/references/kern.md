# roadmap-generator: der Kern in einer Seite

## roadmap.json

Die Kommentare nach `//` dienen nur der Erklärung; in der echten Datei stehen sie nicht.

```
{
  "project": "Name des Projekts",
  "lang": "de",                      // "de" oder "en": Sprache von Seite und Meldung
  "rows": [
    {"id": "R1", "task": "Export als PDF", "due": "2026-12-18 18:00", "pct": 100,
     "done": true, "proof": "runs/8812.log:3"},
    {"id": "R4", "task": "Anmeldung per SSO", "due": "2026-12-18 12:00", "pct": 70,
     "reason": "verzug/sso.md"}
  ],
  "open": ["was auf eine Entscheidung wartet"],
  "in_progress": ["was gerade gebaut wird"],
  "approve": ["was auf eine Absegnung wartet"],
  "answer": "Antwort auf die letzte Frage"
}
```

- `due` in UTC, Form `JJJJ-MM-TT HH:MM`. Fehlt `due` oder `pct`, steht „nicht gemessen“.
- `proof`: Lauf-Protokoll mit `[OK]` (`runs/<nr>.log` oder `runs/<nr>.log:<zeile>`),
  Testdatei (`tests/...`) oder Fundstelle `<datei>:<zeile>`. Pfade relativ zum
  Projektordner; ein Pfad, der den Ordner verlässt, zählt nicht.
- `reason`: Datei mit der Begründung eines gerissenen Termins.

## Zustände

| Zustand | Wann |
|---|---|
| DONE | `done: true` und der Beleg hält |
| UNPROVEN | `done: true`, aber der Beleg fehlt oder hält nicht; zählt als offen |
| OVERDUE | Termin vorbei, nicht belegt erledigt; braucht `reason`, sonst Exit 1 |
| PLANNED | alles andere |

## Die Meldung (6 Zeilen, feste Reihenfolge)

1. Fahrplan: Adresse, Stand, Kopfzahlen
2. Antwort
3. In Arbeit
4. Offene Entscheidungen
5. Abzusegnen
6. Überschrittene Termine mit Grund

## Die Runde

1. `roadmap.json` auf den Stand bringen (nur Daten, nie die Regeln).
2. `python3 scripts/roadmap.py build <ordner> --out <ausgabe>`.
3. Exit 1: Grund-Datei schreiben, neu bauen. Exit 0: Seite unter der neuen Adresse
   weitergeben, Meldung aus `meldung-<zeit>.txt` senden.
