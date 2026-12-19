#!/usr/bin/env python3
"""roadmap-generator: build a project roadmap whose ticks are backed by proof.

A project folder carries ``roadmap.json``. This script reads it, checks every row
against the folder and prints the round block. ``build`` also writes the page under a
new address and the six-line message.

    python3 roadmap.py check <folder> [--now 2026-12-19T14:06]
    python3 roadmap.py build <folder> --out <dir> [--now ...]

Rules (see SKILL.md):

- A row with ``done: true`` counts as done only when its ``proof`` holds in the folder:
  a run log with a line ``[OK]`` (``runs/8812.log`` or ``runs/8812.log:40``, then that
  very line), an existing test file (``tests/...``), or ``<file>:<line>`` whose line
  exists. Otherwise the row is UNPROVEN and counts as open.
- A row whose ``due`` lies in the past and that is not proven done is OVERDUE and needs
  ``reason``: a file in the folder with the explanation. An OVERDUE row without one
  makes the round red (exit 1) and ``build`` writes nothing.
- A missing value is written as "nicht gemessen" / "not measured", never guessed.
- Every round gets a new page ``roadmap-<YYYYMMDD-HHMM>.html``; an existing page is never
  overwritten, and the newest earlier page is linked as PREVIOUS.

Exit 0: round is fine. Exit 1: findings (each printed with [FAIL]). Exit 2: unusable
input. Python 3.9+ standard library only; nothing leaves the machine.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

LABELS = {
    "de": {
        "missing": "nicht gemessen",
        "roadmap": "Fahrplan",
        "answer": "Antwort",
        "working": "In Arbeit",
        "open": "Offene Entscheidungen",
        "approve": "Abzusegnen",
        "late": "Überschrittene Termine",
        "none": "keine",
        "as_of": "Stand",
        "previous": "Vorige Fassung",
        "sections": ("Überfällig", "Unbelegt", "Im Plan", "Erledigt"),
        "cols": ("Nr.", "Aufgabe", "Termin", "% fertig", "Beleg oder Grund"),
        "head": ("erledigt", "im Plan", "überfällig", "unbelegt"),
    },
    "en": {
        "missing": "not measured",
        "roadmap": "Roadmap",
        "answer": "Answer",
        "working": "In progress",
        "open": "Open decisions",
        "approve": "To approve",
        "late": "Missed deadlines",
        "none": "none",
        "as_of": "As of",
        "previous": "Previous version",
        "sections": ("Overdue", "Unproven", "Planned", "Done"),
        "cols": ("No.", "Task", "Due", "% done", "Proof or reason"),
        "head": ("done", "planned", "overdue", "unproven"),
    },
}
_LOC = re.compile(r"^(?P<path>[^:]+?)(?::(?P<line>\d+))?$")
_DUE = "%Y-%m-%d %H:%M"


def _now(text: str | None) -> datetime:
    if not text:
        return datetime.now(timezone.utc).replace(second=0, microsecond=0)
    value = datetime.fromisoformat(text.replace(" ", "T").replace("Z", "+00:00"))
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def _inside(folder: Path, rel: str) -> Path | None:
    """The file rel inside folder, or None when it leaves the folder or is missing."""
    target = (folder / rel).resolve()
    if folder.resolve() not in target.parents or not target.is_file():
        return None
    return target


def check_proof(folder: Path, proof: str | None) -> tuple[bool, str]:
    """Whether proof holds in folder, and the text the block shows for it."""
    if not proof:
        return False, "kein Beleg / no proof"
    m = _LOC.match(proof.strip())
    if not m:
        return False, f"{proof} unlesbar / unreadable"
    path, line = m.group("path"), m.group("line")
    target = _inside(folder, path)
    if target is None:
        return False, f"{path} fehlt / missing"
    lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
    is_log = path.startswith("runs/") or path.endswith(".log")
    if line is not None:
        n = int(line)
        if not 1 <= n <= len(lines):
            return False, f"{proof}: Zeile fehlt / line missing"
        if is_log and "[OK]" not in lines[n - 1]:
            return False, f"{proof}: kein [OK] / no [OK]"
        return True, f"{proof} [OK]" if is_log else proof
    if is_log:
        return (True, f"{path} [OK]") if any("[OK]" in x for x in lines) else (False, f"{path}: kein [OK] / no [OK]")
    return True, path


def classify(folder: Path, data: dict, now: datetime) -> tuple[list[dict], list[str]]:
    """Every row with its state (done, unproven, overdue, planned) and the findings."""
    rows, findings = [], []
    for raw in data.get("rows", []):
        if not isinstance(raw, dict):
            raise ValueError(f"row is not an object: {raw!r}")
        for key in ("due", "proof", "reason"):
            if raw.get(key) is not None and not isinstance(raw[key], str):
                raise ValueError(f"{raw.get('id')}: {key} is not text")
        row = dict(raw)
        due = row.get("due")
        due_dt = datetime.strptime(due, _DUE).replace(tzinfo=timezone.utc) if due else None
        ok, shown = check_proof(folder, row.get("proof")) if row.get("done") else (False, "")
        row["shown"] = shown
        if ok:
            row["state"] = "done"
        elif due_dt is not None and due_dt < now:
            row["state"] = "overdue"
            reason = row.get("reason")
            if not reason or _inside(folder, reason) is None:
                findings.append(f"{row.get('id')}: Termin {due} UTC gerissen, kein Grund im Ordner / deadline missed, no reason file")
                row["shown"] = "Grund fehlt / reason missing"
            else:
                row["shown"] = reason
        elif row.get("done"):
            row["state"] = "unproven"
        else:
            row["state"] = "planned"
        rows.append(row)
    return rows, findings


def counts(rows: list[dict]) -> tuple[int, int, int, int]:
    n = {s: sum(r["state"] == s for r in rows) for s in ("done", "planned", "overdue", "unproven")}
    return n["done"], n["planned"], n["overdue"], n["unproven"]


def block(rows: list[dict], data: dict, now: datetime, address: str | None, previous: str | None, lab: dict) -> str:
    missing = lab["missing"]
    done, planned, overdue, unproven = counts(rows)
    out = ["[ROADMAP]", f"AS-OF: {now.strftime(_DUE)} UTC",
           f"HEAD: done {done} | planned {planned} | overdue {overdue} | unproven {unproven}"]
    for state, token in (("done", "DONE"), ("unproven", "UNPROVEN"), ("overdue", "OVERDUE"), ("planned", "PLANNED")):
        for r in (x for x in rows if x["state"] == state):
            head = f"{token}: {r.get('id')} {r.get('task')}"
            if state in ("done", "unproven"):
                out.append(f"{head} | PROOF: {r['shown']}")
            elif state == "overdue":
                out.append(f"{head} | DUE: {r.get('due')} UTC | REASON: {r['shown']}")
            else:
                pct = r.get("pct")
                due = f"{r['due']} UTC" if r.get("due") else missing
                out.append(f"{head} | DUE: {due} | PCT: {missing if pct is None else pct}")
    for item in data.get("open", []):
        out.append(f"OPEN: {item}")
    if address:
        out.append(f"ADDRESS: {address} | PREVIOUS: {previous or lab['none']}")
    out.append("[/ROADMAP]")
    return "\n".join(out)


def message(rows: list[dict], data: dict, now: datetime, address: str, lab: dict) -> str:
    done, planned, overdue, unproven = counts(rows)
    h = lab["head"]
    def join(items: list[str]) -> str:
        return "; ".join(items) if items else lab["none"]
    late = [f"{r.get('id')} {r.get('task')} ({r.get('due')} UTC, {r['shown']})" for r in rows if r["state"] == "overdue"]
    return "\n".join([
        f"{lab['roadmap']}: {address} | {lab['as_of']} {now.strftime(_DUE)} UTC | "
        f"{h[0]} {done}, {h[1]} {planned}, {h[2]} {overdue}, {h[3]} {unproven}",
        f"{lab['answer']}: {data.get('answer') or lab['none']}",
        f"{lab['working']}: {join(data.get('in_progress', []))}",
        f"{lab['open']}: {join(data.get('open', []))}",
        f"{lab['approve']}: {join(data.get('approve', []))}",
        f"{lab['late']}: {join(late)}",
    ]) + "\n"


def page(rows: list[dict], data: dict, now: datetime, previous: str | None, lab: dict) -> str:
    e = html.escape
    done, planned, overdue, unproven = counts(rows)
    h = lab["head"]
    parts = [
        "<!DOCTYPE html>", f'<html lang="{e(data.get("lang", "de"))}"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width">',
        f"<title>{e(lab['roadmap'])}: {e(str(data.get('project', '')))}</title>",
        "<style>body{font:15px/1.5 system-ui,sans-serif;margin:24px;color:#222}table{border-collapse:collapse;width:100%}"
        "td,th{border-top:1px solid #ddd;padding:6px;text-align:left}.k{display:flex;gap:24px;font-size:20px}</style>",
        "</head><body>",
        f"<h1>{e(lab['roadmap'])}: {e(str(data.get('project', '')))}</h1>",
        f"<p>{e(lab['as_of'])} {now.strftime(_DUE)} UTC</p>",
        f'<p class="k"><b>{h[0]} {done}</b><b>{h[1]} {planned}</b><b>{h[2]} {overdue}</b><b>{h[3]} {unproven}</b></p>',
    ]
    if previous:
        parts.append(f'<p><a href="{e(previous)}">{e(lab["previous"])}: {e(previous)}</a></p>')
    for title, state in zip(lab["sections"], ("overdue", "unproven", "planned", "done")):
        part = [r for r in rows if r["state"] == state]
        parts.append(f"<h2>{e(title)} ({len(part)})</h2>")
        if not part:
            continue
        parts.append("<table><tr>" + "".join(f"<th>{e(c)}</th>" for c in lab["cols"]) + "</tr>")
        for r in part:
            pct = r.get("pct")
            cells = [r.get("id"), r.get("task"), f"{r['due']} UTC" if r.get("due") else lab["missing"],
                     lab["missing"] if pct is None else pct, r["shown"] or lab["missing"]]
            parts.append("<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in cells) + "</tr>")
        parts.append("</table>")
    parts.append("</body></html>\n")
    return "\n".join(parts)


def load(folder: Path) -> dict:
    src = folder / "roadmap.json"
    try:
        data = json.loads(src.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"[FAIL] {src}: {exc}")
        raise SystemExit(2) from exc
    if not isinstance(data, dict) or not isinstance(data.get("rows"), list):
        print(f"[FAIL] {src}: no list 'rows'")
        raise SystemExit(2)
    return data


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("check", "build"))
    ap.add_argument("folder", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--now")
    args = ap.parse_args(argv)
    data = load(args.folder)
    lab = LABELS.get(data.get("lang", "de"), LABELS["de"])
    try:
        now = _now(args.now)
    except ValueError as exc:
        print(f"[FAIL] --now: {exc}")
        return 2
    try:
        rows, findings = classify(args.folder, data, now)
    except ValueError as exc:
        print(f"[FAIL] roadmap.json: {exc}")
        return 2
    address = previous = None
    if args.command == "build":
        if args.out is None:
            print("[FAIL] build needs --out")
            return 2
        args.out.mkdir(parents=True, exist_ok=True)
        address = f"roadmap-{now.strftime('%Y%m%d-%H%M')}.html"
        earlier = sorted(p.name for p in args.out.glob("roadmap-*.html") if p.name < address)
        previous = earlier[-1] if earlier else None
        if (args.out / address).exists():
            findings.append(f"{address} gibt es schon; eine Runde überschreibt nie / exists, never overwritten")
    print(block(rows, data, now, address, previous, lab))
    for f in findings:
        print(f"[FAIL] {f}")
    if findings:
        return 1
    if args.command == "build":
        (args.out / address).write_text(page(rows, data, now, previous, lab), encoding="utf-8")
        (args.out / f"meldung-{now.strftime('%Y%m%d-%H%M')}.txt").write_text(message(rows, data, now, address, lab), encoding="utf-8")
        print(f"[OK] {args.out / address}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
