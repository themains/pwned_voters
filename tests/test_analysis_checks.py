"""All example keys and counts are synthetic."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

import analysis_checks as checks

SAVED = "time - INFO - Saved Alpha"
ABSENT = "time - ERROR - Error processing Beta: 404 Not Found"


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.eligible = pd.DataFrame({"email": ["ALPHA", "Beta"]})
        values = [["alpha", 2, 1, 2, 2]]
        self.counts = pd.DataFrame(values, columns=["email", *checks.COUNTS])

    def test_invalid_results_do_not_count_as_no_match(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "A.us.json"
            for text in ("", "[]", "broken"):
                path.write_text(text)
                with self.assertRaises(ValueError):
                    checks.saved_results(path)
            path.write_text('[{"Name":"a"}]')
            self.assertEqual(checks.saved_results(path).email.item(), "a.us")

    def test_keys_keep_the_whole_suffix(self):
        for key in ("a.us", "a.in", "a.json", "a.com"):
            self.assertEqual(checks.address_key(f"folder/{key}.json"), key)

    def test_only_an_explicit_negative_is_zero(self):
        data = checks.reconcile(self.eligible, self.counts, [SAVED, ABSENT])
        self.assertEqual(len(data), 2)
        self.assertEqual(data["total_breaches"].tolist(), [2, 0])
        self.assertEqual(data["serious_breaches"].tolist(), [1, 0])
        self.assertEqual((data["total_breaches"] > 0).mean(), 0.5)

    def test_missing_failed_conflicting_or_lost_result_blocks_reporting(self):
        for lines in (
            [SAVED],
            [SAVED, ABSENT.replace("404", "500")],
            [SAVED, ABSENT, SAVED.replace("Alpha", "beta")],
            [ABSENT],
            [ABSENT, SAVED.replace("Alpha", "Beta")],
        ):
            with self.subTest(lines=lines):
                with self.assertRaisesRegex(ValueError, "outcomes"):
                    checks.reconcile(self.eligible, self.counts, lines)

    def test_case_collisions_cannot_multiply_rows(self):
        duplicate = pd.concat([self.counts, self.counts.assign(email="Alpha")])
        with self.assertRaises(pd.errors.MergeError):
            checks.reconcile(self.eligible, duplicate, [SAVED, ABSENT])
        with self.assertRaises(pd.errors.MergeError):
            checks.reconcile(
                self.eligible.assign(email=["Alpha", "alpha"]),
                self.counts,
                [SAVED],
            )

    def test_metadata_cannot_drop_or_inflate_breaches(self):
        records = pd.DataFrame({"email": ["alpha"], "Name": ["event"]})
        meta = records[["Name"]].assign(IsFabricated=False, DataClasses=[[]])
        self.assertEqual(len(checks.attach_metadata(records, meta)), 1)
        with self.assertRaisesRegex(ValueError, "metadata"):
            checks.attach_metadata(records, meta.iloc[:0])
        with self.assertRaises(pd.errors.MergeError):
            checks.attach_metadata(records, pd.concat([meta, meta]))
        with self.assertRaisesRegex(ValueError, "Repeated"):
            checks.attach_metadata(pd.concat([records, records]), meta)

    def test_endpoints_match_the_published_grouping(self):
        self.assertEqual(
            list(checks.age_groups([25, 26, 50, 51, 65, 66])),
            ["1–25", "26–50", "26–50", "51–65", "51–65", "66–120"],
        )

    def test_all_confirmed_negatives_are_valid_without_positive_files(self):
        lines = [ABSENT, ABSENT.replace("Beta", "Alpha")]
        data = checks.reconcile(self.eligible, self.counts.iloc[:0], lines)
        self.assertEqual(data["total_breaches"].tolist(), [0, 0])

    def test_incomplete_counts_cannot_be_filled_with_zeros(self):
        incomplete = self.counts.assign(serious_breaches=None)
        with self.assertRaisesRegex(ValueError, "Incomplete counts"):
            checks.reconcile(self.eligible, incomplete, [SAVED, ABSENT])
