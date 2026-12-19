"""Tests for skills/roadmap-generator/scripts/roadmap.py (python3 -m unittest tools/test_roadmap_generator.py)."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "roadmap-generator"
SCRIPT = SKILL / "scripts" / "roadmap.py"
BEISPIEL = SKILL / "references" / "beispiel"
NOW = "2026-12-19T14:06"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=False)


class RoadmapTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.folder = self.tmp / "beispiel"
        shutil.copytree(BEISPIEL, self.folder)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def edit(self, change) -> None:
        p = self.folder / "roadmap.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        change(data)
        p.write_text(json.dumps(data), encoding="utf-8")

    def test_example_counts_from_proofs(self) -> None:
        r = run("check", str(self.folder), "--now", NOW)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("HEAD: done 2 | planned 2 | overdue 1 | unproven 1", r.stdout)
        self.assertIn("DONE: R1 Export als PDF | PROOF: runs/8812.log:3 [OK]", r.stdout)
        self.assertIn("UNPROVEN: R3 Datenimport aus CSV", r.stdout)

    def test_skill_md_shows_the_real_block(self) -> None:
        out = self.tmp / "out"
        r = run("build", str(self.folder), "--out", str(out), "--now", NOW)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("[/ROADMAP]", r.stdout)
        block = r.stdout[: r.stdout.index("[/ROADMAP]") + len("[/ROADMAP]")]
        self.assertIn(block, (SKILL / "SKILL.md").read_text(encoding="utf-8"))

    def test_missed_deadline_without_reason_is_red(self) -> None:
        self.edit(lambda d: d["rows"][3].pop("reason"))
        r = run("check", str(self.folder), "--now", NOW)
        self.assertEqual(r.returncode, 1)
        self.assertIn("[FAIL] R4", r.stdout)

    def test_log_line_without_ok_is_no_proof(self) -> None:
        self.edit(lambda d: d["rows"][0].update(proof="runs/8812.log:1", due="2026-12-30 12:00"))
        r = run("check", str(self.folder), "--now", NOW)
        self.assertIn("UNPROVEN: R1 Export als PDF | PROOF: runs/8812.log:1: kein [OK]", r.stdout)

    def test_proof_outside_the_folder_does_not_count(self) -> None:
        (self.tmp / "draussen.py").write_text("x = 1\n", encoding="utf-8")
        self.edit(lambda d: d["rows"][1].update(proof="../draussen.py", due="2026-12-30 12:00"))
        r = run("check", str(self.folder), "--now", NOW)
        self.assertIn("UNPROVEN: R2", r.stdout)

    def test_absolute_path_and_symlink_out_of_the_folder_do_not_count(self) -> None:
        outside = self.tmp / "draussen.py"
        outside.write_text("x = 1\n", encoding="utf-8")
        (self.folder / "tests" / "link.py").symlink_to(outside)
        self.edit(lambda d: (d["rows"][1].update(proof=str(outside), due="2026-12-30 12:00"),
                             d["rows"][0].update(proof="tests/link.py", due="2026-12-30 12:00")))
        r = run("check", str(self.folder), "--now", NOW)
        self.assertIn("UNPROVEN: R1", r.stdout)
        self.assertIn("UNPROVEN: R2", r.stdout)

    def test_unusable_input_exits_2(self) -> None:
        self.assertEqual(run("check", str(self.folder), "--now", "gestern").returncode, 2)
        self.assertEqual(run("build", str(self.folder), "--now", NOW).returncode, 2)
        self.edit(lambda d: d["rows"].append("kein Objekt"))
        self.assertEqual(run("check", str(self.folder), "--now", NOW).returncode, 2)
        (self.folder / "roadmap.json").write_text('{"rows": [{"id": "X", "due": "morgen"}]}', encoding="utf-8")
        self.assertEqual(run("check", str(self.folder), "--now", NOW).returncode, 2)
        (self.folder / "roadmap.json").write_text("{kaputt", encoding="utf-8")
        self.assertEqual(run("check", str(self.folder), "--now", NOW).returncode, 2)
        (self.folder / "roadmap.json").write_text("{}", encoding="utf-8")
        self.assertEqual(run("check", str(self.folder), "--now", NOW).returncode, 2)

    def test_english_labels_and_missing_values(self) -> None:
        self.edit(lambda d: d.update(lang="en"))
        out = self.tmp / "out"
        r = run("build", str(self.folder), "--out", str(out), "--now", "2026-12-19T14:06Z")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("PLANNED: R6 Hilfe-Seite | DUE: 2026-12-23 12:00 UTC | PCT: not measured", r.stdout)
        self.assertIn("PREVIOUS: none", r.stdout)
        meldung = (out / "meldung-20261219-1406.txt").read_text(encoding="utf-8")
        self.assertTrue(meldung.startswith("Roadmap: roadmap-20261219-1406.html | As of 2026-12-19 14:06 UTC"))
        self.assertIn("Missed deadlines: R4 Anmeldung per SSO", meldung)

    def test_german_missing_value(self) -> None:
        r = run("check", str(self.folder), "--now", NOW)
        self.assertIn("PCT: nicht gemessen", r.stdout)

    def test_build_new_address_and_never_overwrites(self) -> None:
        out = self.tmp / "out"
        self.assertEqual(run("build", str(self.folder), "--out", str(out), "--now", "2026-12-19T13:06").returncode, 0)
        r = run("build", str(self.folder), "--out", str(out), "--now", NOW)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("ADDRESS: roadmap-20261219-1406.html | PREVIOUS: roadmap-20261219-1306.html", r.stdout)
        meldung = (out / "meldung-20261219-1406.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(meldung), 6)
        self.assertTrue(meldung[0].startswith("Fahrplan: roadmap-20261219-1406.html"))
        again = run("build", str(self.folder), "--out", str(out), "--now", NOW)
        self.assertEqual(again.returncode, 1)

    def test_page_escapes_text(self) -> None:
        self.edit(lambda d: d["rows"][4].update(task="<script>x</script>"))
        out = self.tmp / "out"
        run("build", str(self.folder), "--out", str(out), "--now", NOW)
        page = (out / "roadmap-20261219-1406.html").read_text(encoding="utf-8")
        self.assertNotIn("<script>x", page)
        self.assertIn("&lt;script&gt;", page)


if __name__ == "__main__":
    unittest.main()
