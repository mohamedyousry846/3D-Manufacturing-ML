import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from openpyxl import Workbook
from sklearn.dummy import DummyRegressor

from evaluation import evaluate, folds, metrics
from specimens import FEATURES, TARGET, demo_data, load_data


class WorkbookTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "fixture.xlsx"
        self.book = Workbook()
        self.sheet = self.book.active
        self.sheet.title = "1.5° 3mm P1"
        self.sheet["B1"] = " Initial "

    def read(self):
        self.book.save(self.path)
        return load_data(self.path)

    def test_absolute_before_mean_and_ignore_blank(self):
        self.sheet["B2"], self.sheet["B4"] = -3, 5
        row = self.read().iloc[0]
        self.assertEqual((row[TARGET], row.measurement_count), (4, 2))

    def test_invalid_nonempty_readings_are_not_silently_removed(self):
        self.sheet["B2"] = 4
        for invalid in ("oops", True, "=1+2", "#N/A"):
            with self.subTest(value=invalid):
                self.sheet["B3"] = invalid
                with self.assertRaisesRegex(ValueError, "B3"):
                    self.read()

    def test_missing_header_empty_data_and_malformed_sheet(self):
        with self.assertRaisesRegex(ValueError, "no initial"):
            self.read()
        self.sheet["B1"] = None
        with self.assertRaisesRegex(ValueError, "B1"):
            self.read()
        self.sheet.title = "notes"
        with self.assertRaisesRegex(ValueError, "name"):
            self.read()

    def test_aliases_do_not_duplicate_a_specimen(self):
        self.sheet["B2"] = 1
        self.book.create_sheet("1.50°3mm P01")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.read()


class EvaluationTests(unittest.TestCase):
    def test_each_specimen_predicted_once_without_group_overlap(self):
        frame = demo_data()
        for split, partitions in folds(frame).items():
            held = []
            for train, test in partitions:
                self.assertFalse(set(train) & set(test))
                if split == "Geometry":
                    keys = list(map(tuple, frame[FEATURES].values))
                    self.assertTrue({keys[i] for i in train}.isdisjoint(keys[i] for i in test))
                held.extend(test)
            self.assertEqual(sorted(held), list(range(len(frame))))

    def test_grouped_mean_cannot_use_held_out_targets(self):
        frame = demo_data()
        model = {"mean": DummyRegressor()}
        _, original = evaluate(frame, model)
        frame.loc[:2, TARGET] += 1000
        _, changed = evaluate(frame, model)
        mask = (original.split == "Geometry") & (original.fold == 1)
        self.assertEqual(mask.sum(), 3)
        np.testing.assert_allclose(original.predicted_N[mask], changed.predicted_N[mask])

    def test_metric_arithmetic_and_undefined_r2(self):
        scores = metrics([1, 3], [2, 5])
        self.assertAlmostEqual(scores["MAE_N"], 1.5)
        self.assertAlmostEqual(scores["RMSE_N"], math.sqrt(2.5))
        self.assertAlmostEqual(scores["R2"], -1.5)
        self.assertTrue(math.isnan(metrics([1, 1], [1, 1])["R2"]))

    def test_one_geometry_cannot_be_evaluated(self):
        with self.assertRaisesRegex(ValueError, "two geometries"):
            folds(demo_data().iloc[:3])
