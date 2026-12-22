"""Behavior checks for project terminology, inclusion, extraction and transfer."""
from pathlib import Path
import csv
import json
import re
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


class LayoutTests(unittest.TestCase):
    def test_links(self):
        for file in [ROOT / "SKILL.md", ROOT / "README.md", *ROOT.glob("references/*.md")]:
            text = file.read_text(encoding="utf-8")
            for link in re.findall(r"\[[^\]\n]*\]\(([^)\s]+)\)", text):
                if re.fullmatch(r"[\w./-]+(?:\.md|LICENSE)", link):
                    self.assertTrue((file.parent / link).is_file(), (file, link))
            for path in re.findall(r"(?:scripts|assets|references)/[\w.-]+\.(?:py|sh|html|tex|md|tsv)\b", text):
                self.assertTrue((ROOT / path).is_file(), (file, path))


class TranslationTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.job = Path(folder.name)
        self.write("terms.tsv", "# policy: technical\nsource\toutput\nAPI\tAPI\n")
        self.write("manifest.txt", "")

    def write(self, name, data):
        (self.job / name).write_text(data, encoding="utf-8")

    def invoke(self, script, *args, status=0):
        proc = subprocess.run([sys.executable, SCRIPTS / script, *args], cwd=self.job,
                              text=True, capture_output=True)
        self.assertEqual(proc.returncode, status, proc.stdout + proc.stderr)
        return proc.stdout + proc.stderr

    def lint(self, text, status=0):
        self.write("doc.tex", "\\begin{document}\n" + text + "\n\\end{document}")
        return self.invoke("check-fa.py", "doc.tex", "--strict", status=status)

    def test_context(self):
        self.lint("طناب را با یک گره محکم ببندید. خوشهٔ \\en{Kubernetes} را تنظیم کنید.")
        self.write("terms.tsv", "source\toutput\tforbidden_fa\nnode\tnode\tگره")
        self.assertIn("forbidden-fa", self.lint("هر گره فعال است.", 1))

    def test_explicit_pairs(self):
        self.write("pairs.tsv", "process\tفرایند\tproject\tall\n")
        self.write("doc.tex", "فرایند آغاز شد.")
        self.assertIn("forbidden-fa", self.invoke("check-fa.py", "doc.tex", "--pairs", "pairs.tsv", status=1))

    def test_nested_inputs(self):
        (self.job / "parts").mkdir()
        self.write("parts/a.tex", "\\include{parts/b}\n")
        self.write("parts/b.tex", "میشود.\n")
        text = "% \\input{missing}\n\\input{parts/a}\n"
        self.assertIn("parts/b.tex:1", self.lint(text, 1))
        self.write("parts/b.tex", "\\input{doc}")
        self.assertIn("recursive", self.lint(text, 2))
        self.write("parts/b.tex", "\\input{missing}")
        self.assertIn("missing", self.lint(text, 2))
        self.write("parts/b.tex", "\\input{../outside}")
        self.assertIn("expected a TeX source", self.lint(text, 2))

    def test_legacy_exact_forms(self):
        self.write("terms.tsv", "# english_forms: preserve-source\nsource\toutput\nAPI\tAPI\n")
        self.compare("API", "api", 1)
        self.compare("API", "API")

    def test_global_manifest_and_consistency(self):
        self.write("manifest.txt", "a.png\nb.png")
        for stem in ("a", "b"):
            (self.job / (stem + ".png")).touch()
            self.write(stem + ".tex", r"\begin{LTR}\includegraphics{" + stem + r".png}\end{LTR}" + "\n")
        self.lint(r"\input{a}\input{b}")
        self.write("manifest.txt", "")
        self.write("a.tex", "\\en{API} فعال است.\n")
        self.write("b.tex", "\\en{Api} فعال است.\n")
        self.assertIn("terminology-drift", self.lint(r"\input{a}\input{b}", 1))

    def test_scientific_text(self):
        extract = runpy.run_path(str(SCRIPTS / "write-copy-txt.py"))["extract"]
        science = "x² H₂O 10⁻³ m² ½ µ ±"
        with patch("subprocess.run") as run:
            run.return_value.returncode = 0
            run.return_value.stdout = "ﺳﻼﻡ\u200e " + science
            self.assertEqual(extract("sample.pdf"), "سلام " + science)

    def compare(self, source, target, status=0):
        self.write("en.txt", source)
        self.write("fa.txt", target)
        return self.invoke("check-fidelity.py", "en.txt", "fa.txt", "--terms", "terms.tsv", status=status)

    def test_claim_pairs(self):
        with (ROOT / "tests/fixtures/claims.tsv").open(encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
            self.assertGreaterEqual(len(rows), 100)
            self.assertEqual(len({r["source"] for r in rows}), len(rows))
            for row in rows:
                self.assertNotEqual(row["accepted"], row["rejected"])
                with self.subTest(source=row["source"]):
                    self.compare(row["source"], row["accepted"])
                    if row["risk"] == "group":
                        report = self.compare(row["source"], row["rejected"], 1)
                        self.assertIn("group ", report)

    def test_text_semantics(self):
        for source, target, reason in [
            ("No significant difference was found.", "تفاوت معناداری مشاهده شد.", "significance"),
            ("It may fail.", "قطعاً شکست می‌خورد.", "certainty"),
            ("Costs were higher.", "هزینه‌ها کمتر بود.", "comparison"),
            ("Temperature increased.", "دما کاهش یافت.", "change"),
            ("Noise was associated with loss.", "نویز باعث افت شد.", "causality"),
            ("We did not detect a change.", "تغییری شناسایی کردیم.", "detection"),
            ("12% (two-hour) and 8% (six-hour)", "دوساعته ۸٪ و شش‌ساعته ۱۲٪", "ساعت"),
            ("18% of the intervention group compared with 9% of the control group (p = 0.1)", "شاهد ۱۸٪ و مداخله ۹٪ (p = 0.1)", "group"),
        ]:
            with self.subTest(reason=reason):
                self.assertIn(reason, self.compare(source, target, 1))
        self.compare("Costs were higher and risks lower.", "خطرها کمتر بود.")
        self.compare("No significant difference.", "تفاوت معناداری وجود نداشت.")
        self.compare("12% (two-hour) and 8% (six-hour)", "شش‌ساعته ۸٪ و دوساعته ۱۲٪")
        self.compare("It was not OK.", "ناپسند بود.")
        self.compare("It may fail.", "ممکن است شکست بخورد.")
        self.compare("It may fail. `قطعاً`", "شاید شکست بخورد. `قطعاً`")

    def test_persian_evidence(self):
        self.write("fa.txt", "این روش مورد بررسی قرار گرفت. ممکن است مؤثر باشد.")
        report = self.invoke("review-persian.py", "fa.txt")
        self.assertIn("possible", report)
        self.assertIn("direct verb", report)
        self.write("review.json", report)
        self.write("en.txt", "This may be reviewed.")
        args = ("check-fidelity.py", "en.txt", "fa.txt", "--persian-review", "review.json")
        self.invoke(*args)
        self.write("fa.txt", "روش دیگر مورد بررسی قرار گرفت. ممکن است مؤثر باشد.")
        self.assertIn("regenerate", self.invoke(*args, status=2))

    def test_coverage_and_assignments(self):
        for en, fa in [("Immediately after sampling", "پس از نمونه‌گیری"),
                       ("Only if active", "اگر فعال باشد"),
                       ("The rate may fall", "نرخ کاهش می‌یابد")]:
            self.assertIn("possible omission", self.compare(en, fa, 1))
        self.compare("AUX: 2 ms and XYZ: 5 ms", "XYZ: ۵ ms و AUX: ۲ ms")
        self.assertIn("AUX", self.compare("AUX: 2 ms and XYZ: 5 ms",
                                          "XYZ: ۲ ms و AUX: ۵ ms", 1))
        self.compare("x=3 and y=7", "y=۷ و x=۳")
        self.assertIn("group x", self.compare("x=3 and y=7", "y=۳ و x=۷", 1))
        self.write("terms.tsv", "source\toutput\tstatus\tadmitted\n"
                   "width\tعرض\tlocked\tپهنا\nheight\tارتفاع\tlocked\tبلندی\n")
        self.compare("width 4 m and height 6 m", "بلندی ۶ m و عرض ۴ m")
        self.assertIn("group width", self.compare("width 4 m and height 6 m",
                                                  "پهنا ۶ m و ارتفاع ۴ m", 1))
        self.assertIn("locked term", self.compare("width", "اندازه", 1))

    def test_model_adapter(self):
        self.write("en", "@@ a\nOne\n@@ b\nTwo")
        self.write("fa", "@@ a\nیک\n@@ b\nدو")
        self.write("stub.py", "import json,sys\nr=json.load(sys.stdin)\n"
                   "assert set(r)=={'id','task','english','persian'}\n"
                   "print(json.dumps(dict(id=r['id'], issues=[])))")
        args = ("judge-review.py", "en", "fa", "out", "--adapter", sys.executable, "stub.py")
        self.invoke(*args)
        self.invoke("check-fidelity.py", "en", "fa", "--hybrid-report", "live.json",
                    "--judge-adapter", sys.executable, "stub.py")
        self.assertEqual(json.loads((self.job / "live.json").read_text())["counts"]["clear"], 2)
        self.invoke("check-fidelity.py", "en", "fa", "--verdicts", "out")
        self.invoke(*args, status=2)
        self.write("stub.py", "print('{}')")
        self.invoke("judge-review.py", "en", "fa", "bad", "--adapter", sys.executable,
                    "stub.py", status=2)
        self.assertFalse((self.job / "bad").exists())

    def test_hybrid_report(self):
        self.write("en", "@@ a\n10\n@@ b\nStable\n@@ c\n20\n@@ d\nFine")
        self.write("fa", "@@ a\n11\n@@ b\nناپایدار\n@@ c\n30\n@@ d\nخوب")
        base = ("check-fidelity.py", "en", "fa")
        self.invoke(*base, "--export-review", "requests", status=1)
        requests = [json.loads(s) for s in (self.job / "requests").read_text().splitlines()]
        answers = []
        for row in requests:
            quote = row["english"].strip()
            issues = [dict(quote=quote, reason="changed")] if quote in {"Stable", "20"} else []
            answers.append(json.dumps(dict(id=row["id"], issues=issues)))
        args = (*base, "--hybrid-report", "report")
        self.invoke(*args, status=2)
        self.write("answers", "\n".join(answers[:-1]))
        self.invoke(*args, "--verdicts", "answers", status=2)
        self.assertFalse((self.job / "report").exists())
        self.write("answers", "\n".join(answers))
        self.invoke(*args, "--verdicts", "answers", status=1)
        report = json.loads((self.job / "report").read_text())
        self.assertEqual(report["counts"], dict(checks_only=1, judge_only=1, both=1, clear=1))
        self.assertEqual(report["sections"]["b"]["judge"][0]["quote"], "Stable")
        self.assertEqual(report["sections"]["a"]["status"], "checks_only")
        self.invoke(*args, "--verdicts", "answers", status=2)

    def test_independent_review(self):
        self.write("en", "@@ a\nAlpha\n@@ b\nBeta")
        self.write("fa", "@@ a\nآلفا\n@@ b\nبتا")
        args = ("check-fidelity.py", "en", "fa")
        self.invoke(*args, "--export-review", "requests")
        rows = [json.loads(s) for s in (self.job / "requests").read_text().splitlines()]
        self.assertEqual(len(rows), 2)
        replies = [dict(id=r["id"], issues=[]) for r in reversed(rows)]
        def check(data, code):
            self.write("answers", "\n".join(map(json.dumps, data)))
            return self.invoke(*args, "--verdicts", "answers", status=code)
        check(replies, 0)
        check(replies[:1], 2)
        check(replies * 2, 2)
        replies[0]["issues"] = [dict(quote="absent", reason="wrong sense")]
        check(replies, 2)
        replies[0]["issues"][0]["quote"] = rows[-1]["english"].strip()
        self.assertIn("wrong sense", check(replies, 1))
        self.write("fa", "@@ a\nتغییر\n@@ b\nبتا")
        check(replies, 2)

    def test_claim_examples(self):
        folder = ROOT / "examples/claims"
        for name, status in [("fa", 0), ("changed", 1)]:
            report = self.invoke("check-fidelity.py", folder / "source.txt",
                                 folder / f"{name}.txt", "--claims", folder / "source.jsonl",
                                 folder / f"{name}.jsonl", status=status)
            if status:
                self.assertIn("claim R1 certainty", report)

    def test_claim_alignment(self):
        self.write("text", "Signal detected.")
        first = dict(id="a", section="(body)", quote="Signal detected.",
                     subject="sensor", metric="signal", polarity="positive")
        second = dict(first, id="b", metric="detection")
        def compare(records, status):
            for name, data in [("src", [first, second]), ("dst", records)]:
                self.write(name, "\n".join(map(json.dumps, data)))
            return self.invoke("check-fidelity.py", "text", "text", "--claims",
                               "src", "dst", status=status)
        compare([second, first], 0)
        report = compare([dict(first, polarity="negative"), dict(second, id="c")], 1)
        for issue in ["claim a polarity", "missing claim b", "extra claim c"]:
            self.assertIn(issue, report)
        for invalid in [[], [first, first], [dict(first, quote="absent")],
                        [dict(first, value=2)], [{}], [dict(first, typo="x")]]:
            compare(invalid, 2)

    def test_group_context(self):
        self.compare("Control and treatment: 10% and 20%, respectively.",
                     "گروه شاهد ۱۰٪ و گروه درمان ۲۰٪.")
        self.compare("Control 10%, treatment 20%. `control 5%`",
                     "`control 5%` گروه درمان ۲۰٪، گروه شاهد ۱۰٪.")
        report = self.compare("@@ trial\nControl 10%, treatment 20%.",
                              "@@ trial\nشاهد ۲۰٪، درمان ۱۰٪.", 1)
        self.assertIn("trial: group control: source 10%, translation 20%", report)

    def test_quantities(self):
        self.compare("Figure 2: −3.1 ms, 9%, 4.2.1 [12]", "شکل ۲، −۳٫۱ ms، ۹٪، 4.2.1 [12]")
        for old, new in [("−3", "3"), ("2 ms", "2 s"), ("4.2.1", "4.2.2"),
                         ("[12]", "[13]"), ("10%", "10"), ("Figure 1", "جدول 1"),
                         ("$x^2$", "$x^3$"), ("H₂O", "H2O"), ("example_id", "example_Id"),
                         ("https://a.org", "https://b.org"), ("\x60a()\x60", "\x60b()\x60")]:
            with self.subTest(old=old):
                self.compare(old, new, 1)

    def test_bounds_and_order(self):
        self.compare("From 3 to 5 ms", "از 3 تا 5 ms")
        self.compare("From 3 to 5 ms", "از 5 تا 3 ms", 1)
        self.compare("@@ a\nOne\n@@ b\nTwo", "@@ b\nدو\n@@ a\nیک", 1)

    def test_policies(self):
        self.write("terms.tsv", "# policy: balanced")
        self.assertNotIn("term-review", self.lint("هر گره فعال است."))
        self.invoke("check-fa.py", "doc.tex", "--policy", "technical", status=2)
        self.write("terms.tsv", "# policy: source-exact")
        self.lint(r"\en{APIs} فعال هستند.")
        self.write("terms.tsv", "# policy: technical")
        self.assertIn("en-plural", self.lint(r"\en{APIs} فعال هستند.", 1))

    def test_locked_forms(self):
        self.write("terms.tsv", "# policy: source-exact\nsource\toutput\nCache\tCache\n")
        self.compare("The Cache accepts APIs.", "Cache از APIs پشتیبانی می‌کند.")
        for word in ("cache", "Caches", "Cacheها", "حافظه"):
            self.compare("The Cache accepts APIs.", word + " از APIs پشتیبانی می‌کند.", 1)

    def test_sections(self):
        self.compare("@@ a\nOne\n@@ b\nTwo", "@@ a\nیک", 1)
        self.compare("@@ a\nOne", "@@ a\nیک\n@@ a\nیک", 2)
        self.compare("@@ a\n1\n@@ b\n2", "@@ a\n2\n@@ b\n1", 1)


if __name__ == "__main__":
    unittest.main()
