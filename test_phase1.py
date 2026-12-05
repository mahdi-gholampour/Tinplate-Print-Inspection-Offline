import contextlib
import csv
import io
import json
import zipfile
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from phase1 import audit, synthetic


class SyntheticInspectionTest(unittest.TestCase):
    def test_synthetic_regression(self):
        with tempfile.TemporaryDirectory() as folder:
            with contextlib.redirect_stdout(io.StringIO()):
                synthetic(Path(folder))
            with (Path(folder) / 'synthetic_metrics.csv').open() as stream:
                rows = {(r['case'], r['mode']): r for r in csv.DictReader(stream)}
            reference_path = Path(__file__).with_name('docs') / 'phase1-results.csv'
            with reference_path.open() as stream:
                archived = {(r['case'], r['mode']): r for r in csv.DictReader(stream)}

            def without_timing(results):
                return {
                    case: {key: value for key, value in row.items() if key != 'elapsed_ms'}
                    for case, row in results.items()
                }

            self.assertEqual(len(rows), 12)
            self.assertEqual(without_timing(rows), without_timing(archived))
            self.assertEqual(int(rows['identical', 'raw']['fp']), 0)
            for case in ('ink_spot', 'scratch'):
                self.assertEqual(float(rows[case, 'raw']['iou']), 1.0)
            self.assertGreater(float(rows['local_color_change', 'raw']['iou']), .99)
            self.assertGreater(float(rows['illumination_only', 'raw']['false_positive_rate']), .5)
            self.assertGreater(int(rows['translation_only', 'raw']['fp']), 0)
            self.assertEqual(int(rows['translation_only', 'known_translation_corrected']['fp']), 0)


class DatasetAuditTest(unittest.TestCase):
    def make_fixture(self, directory):
        def write(split, part, filename, mode, color):
            path = directory / split / part / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            Image.new(mode, (12, 8), color).save(path)
        # Exact cross-split duplicates are intentional controls.
        for split in ("train", "val", "test"):
            write(split, "A", "blackspot_001.png", "RGB", (10, 20, 30))
            write(split, "B", "blackspot_001.png", "RGB", (70, 80, 90))
            write(split, "OUT", "blackspot_001.png", "L", 127 if split == "test" else 255)
        write("test", "A", "line_002.png", "RGB", (0, 0, 0))

    def test_audit_directory_and_zip_agree(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "input"
            self.make_fixture(source)
            archive = root / "input.zip"
            with zipfile.ZipFile(archive, "w") as z:
                for path in sorted(source.rglob("*.png")):
                    z.write(path, path.relative_to(source).as_posix())
            summaries = []
            for index, src in enumerate((source, archive)):
                out = root / str(index)
                with contextlib.redirect_stdout(io.StringIO()):
                    audit(src, out)
                report = json.loads((out / "audit_summary.json").read_text())
                self.assertEqual(report["pair_counts"], {"test": 2, "train": 1, "val": 1})
                self.assertEqual(report["issues"]["nonbinary_mask"], 1)
                self.assertEqual(report["issues"]["missing_or_duplicate_triplet_member"], 1)
                self.assertEqual(report["cross_split_exact_image_groups"], 2)
                with (out / "audit_rows.csv").open() as stream:
                    rows = list(csv.DictReader(stream))
                self.assertEqual(sum(r["status"] == "ok" for r in rows), 2)
                summaries.append((report["pair_counts"], report["issues"], report["cross_split_exact_image_groups"]))
            self.assertEqual(summaries[0], summaries[1])

    def test_nonexistent_source_is_not_an_empty_success(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            out = root / "output"
            with self.assertRaises(FileNotFoundError):
                audit(root / "absent", out)
            self.assertFalse(out.exists())


if __name__ == '__main__':
    unittest.main()
