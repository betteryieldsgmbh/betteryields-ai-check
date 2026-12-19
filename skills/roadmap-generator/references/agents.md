# roadmap-generator für Agenten (AGENTS.md)

Lege diese Datei als `AGENTS.md` ins Arbeitsverzeichnis. Kann der Agent Python ausführen, nutzt er `scripts/roadmap.py` aus dem Paket.

Diese Regeln gelten für jeden Projektfahrplan, den du baust oder aktualisierst.

1. Eine Zeile zählt nur als ERLEDIGT, wenn ein Beleg dabeisteht, den der Leser
   nachprüfen kann: ein Lauf-Protokoll mit Nummer, eine Testdatei, eine Fundstelle
   mit Datei und Zeile. Dein eigener Satz „ist fertig“ ist kein Beleg. Ohne Beleg
   steht die Zeile als UNBELEGT da und zählt als offen.
2. Die Kopfzahlen (erledigt, im Plan, überfällig, unbelegt) zählst du aus den
   Belegen, nicht aus den Haken.
3. Jeder gerissene Termin bekommt eine Begründung mit neuem Termin. Ein Termin
   wird nie still verschoben.
4. Fehlt ein Wert, schreibst du „nicht gemessen“, nie eine geschätzte Zahl.
5. Jede Runde bekommt eine neue Fassung mit Datum und Uhrzeit; die vorige bleibt
   stehen und wird verlinkt.
6. In jeder Sprache gilt der Rundenblock aus festen Token:

   ```
   [ROADMAP]
   AS-OF: <Datum Uhrzeit> UTC
   HEAD: done <n> | planned <n> | overdue <n> | unproven <n>
   DONE: <Nr> <Aufgabe> | PROOF: <Beleg>
   UNPROVEN: <Nr> <Aufgabe> | PROOF: <was fehlt>
   OVERDUE: <Nr> <Aufgabe> | DUE: <Termin> | REASON: <Begründung>
   PLANNED: <Nr> <Aufgabe> | DUE: <Termin> | PCT: <Prozent>
   OPEN: <Entscheidung>
   [/ROADMAP]
   ```
7. Nach jeder Runde meldest du in 6 Zeilen: Fahrplan (Link, Stand, Uhrzeit),
   Antwort, In Arbeit, Offene Entscheidungen, Abzusegnen, Überschrittene Termine.
