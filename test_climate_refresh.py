"""Regression checks for source, coverage and conclusion comparisons."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from climate_refresh import ROOT, compare, main


def table(folder, name, text):
    path = folder / name
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(text, encoding="utf-8")


class ClimateRefreshTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.old = self.root / "previous/climate"
        self.new = self.root / "current/climate"
        for folder in (self.old, self.new):
            table(folder, "sources.csv", "id,upstream_sha256\na,first\nb,second\n")

    def test_current_release_compares_cleanly(self):
        result = compare(ROOT, ROOT / "climate")
        self.assertFalse(result["review_required"])
        self.assertGreater(result["tables_checked"], 1)

    def test_reordering_is_harmless_but_register_revision_is_not(self):
        table(self.new, "sources.csv", "upstream_sha256,id\nsecond,b\nfirst,a\n")
        self.assertFalse(compare(self.old, self.new)["review_required"])
        table(self.new, "sources.csv", "upstream_sha256,id\nthird,b\nfirst,a\n")
        result = compare(self.old, self.new)
        self.assertTrue(result["review_required"])
        change = result["tables"]["sources.csv"]["changes"][0]
        self.assertEqual(
            (change["field"], change["before"], change["after"]),
            ("upstream_sha256", "second", "third"),
        )

    def test_blank_zero_added_removed_and_schema_changes(self):
        table(self.old, "grid/annual.csv", "year,region,precip_mm\n2001,North,\n2001,South,10\n")
        table(
            self.new,
            "grid/annual.csv",
            "year,region,precip_mm,flag\n2001,North,0,\n2002,North,5,T\n",
        )
        result = compare(self.old, self.new)["tables"]["grid/annual.csv"]
        self.assertEqual(result["columns_added"], ["flag"])
        self.assertEqual(result["rows"], dict(added=1, removed=1, revised=1))
        changed = {
            c["field"]: (c["before"], c["after"])
            for c in result["changes"]
            if c["kind"] == "revised"
        }
        self.assertEqual(changed, {"flag": (None, ""), "precip_mm": ("", "0")})

    def test_direction_interval_scope_and_lag(self):
        header = "metric,start,end,per_decade,low,high,decision\n"
        table(self.old, "results/primary.csv", header + "rain_mm,1949,2022,1,0.1,2,rising\n")
        table(
            self.new, "results/primary.csv", header + "rain_mm,1949,2023,-1,-2,0.5,inconclusive\n"
        )
        table(self.old, "results/models.csv", "term,lag,estimate,low,high\nx,1,1,-1,3\nx,4,2,1,3\n")
        result = compare(self.old, self.new)
        a, b, rain = result["conclusions"]
        self.assertEqual([r["key"]["lag"] for r in (a, b)], ["1", "4"])
        self.assertEqual(a["flags"], ["removed"])
        self.assertEqual(
            set(rain["flags"]), {"direction", "interval_support", "changed:decision", "changed:end"}
        )

    def test_reject_invalid_inputs(self):
        for text in ["id,value\na,1\na,2\n", "id,value\na\n", "value,value\n1,2\n"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                table(self.new, "sources.csv", text)
                compare(self.old, self.new)
        with self.assertRaises(ValueError):
            compare(self.root / "missing", self.new)
        table(self.new, "new.csv", "id,value\na,1\n")
        with self.assertRaisesRegex(ValueError, "comparison keys"):
            compare(self.old, self.new)

    def test_stdout_matches_json_file(self):
        args = [str(self.old.parent), "--current", str(self.new.parent)]
        stdout = StringIO()
        with redirect_stdout(stdout):
            main(args)
        output = self.root / "changes.json"
        main(args + ["--out", str(output)])
        self.assertEqual(json.loads(stdout.getvalue()), json.loads(output.read_text()))
