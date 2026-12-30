"""Small offline detector and registry regression tests."""

import re
import unittest
from collections import Counter
from xml.etree import ElementTree as ET

from audit_ctgov import classify, is_null
from detectors import PVAL, compare, count, detect, flip
from harvest_and_scan import BAN, doi, make_queries, ncts


def screen(body):
    return list(detect(ET.fromstring("<article><body>" + body + "</body></article>"), Counter()))


class AuditTests(unittest.TestCase):
    def test_fisher(self):
        s = compare(1, 10, 11, 14)
        self.assertAlmostEqual(s["fisher"], 0.00275945618522008)
        self.assertAlmostEqual(s["pearson_chi2"], 10.971428571428572)
        self.assertAlmostEqual(s["yates_chi2"], 8.4)
        self.assertEqual(compare(0, 20, 1, 20)["fisher"], 1)

    def test_flip_boundaries(self):
        for p, counts, expected in [
            ("<0.05", (10, 25, 11, 25), True),
            ("=0.05", (10, 25, 11, 25), False),
            (">0.12", (3, 100, 44, 100), True),
            ("=0.12", (3, 100, 44, 100), False),
            (">0.04", (10, 25, 11, 25), False),
        ]:
            self.assertEqual(bool(flip(counts, re.fullmatch(PVAL, p))), expected)

    def test_decimal_separator(self):
        self.assertFalse(screen("<p>Response 28/39 versus 32/38, p = 0·272.</p>"))

    def test_cells(self):
        self.assertEqual(count("4 (21.5%)", 20), 4)
        self.assertEqual(count("4/20", 20), 4)
        self.assertIsNone(count("4/21", 20))
        self.assertIsNone(count("4 (21.6%)", 20))
        self.assertIsNone(count("4", 20))

    def test_arm_count(self):
        template = "<table-wrap><table><thead><tr><th>Outcome</th><th>A (n=20)</th><th>B (n=20)</th>{}<th>p</th></tr></thead><tbody><tr><td>Cure</td><td>12/20</td><td>13 (65%)</td>{}<td>0.01</td></tr></tbody></table></table-wrap>"
        self.assertEqual(screen(template.format("", ""))[0]["detector"], "TABLE_2X2_FLIP")
        self.assertFalse(screen(template.format("<th>C (n=20)</th>", "<td>0/20</td>")))

    def test_intervals_and_prose(self):
        self.assertFalse(screen("<p>RR 0.985, 95% CI 1.00–1.20</p>"))
        self.assertTrue(screen("<p>aHR 0.98, 95% CI 1.01–1.20</p>")[0]["opposite_side"])
        self.assertEqual(
            screen("<p>Response was 3/100 vs 44/100, p = 0.70.</p>")[0]["detector"], "INLINE_2X2_FLIP"
        )

    def test_registry(self):
        for p in ("0.10", "1", ">0.1", "≥ 0.2"):
            self.assertTrue(is_null(p))
        for p in ("0.099", "<0.2", "N/A", None):
            self.assertFalse(is_null(p))
        outcomes = [
            dict(type="PRIMARY", analyses=[dict(pValue=".2")]),
            dict(type="PRIMARY", analyses=[dict(pValue="0.10")]),
        ]
        s = dict(resultsSection=dict(outcomeMeasuresModule=dict(outcomeMeasures=outcomes)))
        self.assertEqual(classify(s)[0], "all_ge_0.10")
        outcomes[0]["analyses"].append(dict(pValue=".049"))
        self.assertNotEqual(classify(s)[0], "all_ge_0.10")
        outcomes[0]["analyses"] = []
        self.assertEqual(classify(s)[0], "missing_primary_analyses")

    def test_exclusions(self):
        for s in [
            "COVID-19",
            "SARS‐CoV‐2",
            "long COVID",
            "corona virus",
            "vaccination",
            "immunization",
            "immunisations",
            "vaccine",
        ]:
            self.assertRegex(s, BAN)
        for q in make_queries():
            for term in [
                "OPEN_ACCESS:Y",
                "HAS_FT:Y",
                "PUB_YEAR:[2018 TO 2026]",
                "NOT",
                "COVID*",
                "vaccin*",
                "immuniz*",
                "immunis*",
                "coronavirus*",
                "SARS-CoV-2",
            ]:
                self.assertIn(term, q)
        self.assertEqual(doi("https://doi.org/10.1234/A.B"), "10.1234/a.b")
        self.assertEqual(
            ncts(ET.fromstring('<article href="NCT12344321">NCT01234567 NCT01234567</article>')),
            ["NCT01234567", "NCT12344321"],
        )


if __name__ == "__main__":
    unittest.main()
