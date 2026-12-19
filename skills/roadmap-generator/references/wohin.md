# Welche Datei wohin -- roadmap-generator für jeden Assistenten

Dieses Paket trägt denselben Skill in mehreren Fassungen. Die Regeln sind
überall dieselben; nur der Weg der Installation unterscheidet sich. Das
Prüfskript `scripts/roadmap.py` läuft überall, wo der Assistent Python 3.9 oder
neuer ausführen kann; sonst gilt die Anweisung, und der Rundenblock macht den
Fahrplan von Hand prüfbar.

| Assistent | Datei | Weg |
|---|---|---|
| Claude (claude.ai, Cowork, Claude Code) | das ganze Zip | im Skill-Dialog hochladen; Seite und Meldung baut `scripts/roadmap.py` |
| ChatGPT | `references/chatgpt.md` | Inhalt in die Anweisungen eines Projekts oder eigenen GPTs einfügen |
| GitHub Copilot | `references/copilot-instructions.md` | als `.github/copilot-instructions.md` ins Repository legen |
| Gemini | `references/gemini.md` | Inhalt als Anweisungstext eines Gems einfügen |
| Andere Agenten | `references/agents.md` | als `AGENTS.md` ins Arbeitsverzeichnis legen |

Ein vollständiger Beispielordner liegt unter `references/beispiel/`:
`python3 scripts/roadmap.py build references/beispiel --out /tmp/fahrplan`.

## Absender

Dieser Skill stammt von betteryields GmbH. Seite und Download: https://www.myaisen.com. Quelltext und Fassungen: https://github.com/betteryieldsgmbh/betteryields-ai-check.
