"""Offline checks. Ledger rows below are deliberately synthetic."""
import csv
import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

import lab


class ShotLabTests(unittest.TestCase):
    def test_checked_in_cards(self):
        with redirect_stdout(io.StringIO()):
            lab.verify(False)

    def test_setup_links_roundtrip_the_actual_prompt(self):
        for card in lab.CARDS.values():
            for v in ("A", "B"):
                url = urlsplit(lab.generator_url(card, v))
                self.assertEqual(url.hostname, "callirra.com")
                query = dict(parse_qsl(url.query))
                self.assertEqual(query.pop("prompt"), lab.prompt(card, v))
                self.assertEqual(query, {k: str(n) for k,n in card["settings"].items()})

    def test_budget(self):
        totals = [lab.single_quote(c) for c in lab.CARDS.values()]
        self.assertEqual(totals, [60, 72, 96, 120])
        price = lab.unit_prices()["yearly"]
        self.assertEqual(f"{360*price:.4f}", "2.3840")

    def test_settled_ledger_and_export(self):
        with tempfile.TemporaryDirectory(dir=lab.ROOT) as temp:
            db = Path(temp) / "sample.sqlite3"
            def run(*args, ok=True):
                r = subprocess.run([sys.executable, "-B", str(lab.ROOT / "lab.py"), *args, "--db", str(db)],
                                   capture_output=True, encoding="utf-8", errors="replace")
                self.assertEqual(r.returncode == 0, ok, r.stderr)
                return r.stdout if ok else r.stderr
            self.assertIn("No settled", run("summary"))
            self.assertFalse(db.exists())
            def take(variant, id_, *options, ok=True):
                return run("record", "prism-turntable", variant, "--take", id_, "--debited", "60", *options, ok=ok)
            take("A", "a1", "--scores", "1,1,1")
            take("A", "a2", "--scores", "2,2,1")
            take("B", "b1", "--no-output", "--refunded", "60")
            self.assertIn("n/a | n/a", run("summary"))
            take("B", "b2", "--scores", "2,2,2", "--note", 'file, "cut"')
            self.assertIn("4 | 2 | 2 | 50.0% | 180 | 90.00 | 0.5960", run("summary", "--plan", "yearly"))
            self.assertIn("already exists", take("A", "a1", "--scores", "1,1,1", ok=False))
            take("A", "bad-refund", "--no-output", "--refunded", "61", ok=False)
            take("A", "bad-score", "--scores", "2,1,3", ok=False)
            take("B", "b3", "--scores", "2,2,2", "--veto")
            rows = list(csv.DictReader(io.StringIO(run("export"))))
            self.assertEqual(len(rows), 5)
            self.assertEqual(rows[3]["note"], 'file, "cut"')
            self.assertEqual(rows[4]["usable"], "0")
            self.assertEqual(rows[2]["score_1"], "")


if __name__ == "__main__":
    unittest.main()
