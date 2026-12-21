import tempfile
import unittest

from pathlib import Path
from sensor_guard_cli.loader import load_csv


class TestCSVLoader(unittest.TestCase):

    def test_load_csv_preserves_raw_values(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "sensors.csv"
            input_path.write_text(
                "timestamp,sensor_id,value\n"
                "2026-11-20 08:00:00,TEMP01,25.4\n",
                encoding="utf-8"
            )

            result = load_csv(input_path)

            self.assertEqual(
                result,
                [{
                    "timestamp": "2026-11-20 08:00:00",
                    "sensor_id": "TEMP01",
                    "value": "25.4"
                }]
            )

    def test_empty_file_raises_value_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "empty.csv"
            input_path.write_text("", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "CSV está vazio"):
                load_csv(input_path)

    def test_header_only_file_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "header_only.csv"
            input_path.write_text(
                "timestamp,sensor_id,value\n",
                encoding="utf-8"
            )

            self.assertEqual(load_csv(input_path), [])

    def test_missing_file_raises_file_not_found_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "missing.csv"

            with self.assertRaises(FileNotFoundError):
                load_csv(input_path)


    def test_extra_column_raises_value_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "extra_column.csv"
            input_path.write_text(
                "timestamp,sensor_id,value\n"
                "2026-11-20 08:00:00,TEMP01,25.4,EXTRA\n",
                encoding="utf-8"
            )

            with self.assertRaisesRegex(ValueError, "Linha 2"):
                load_csv(input_path)


if __name__ == "__main__":
    unittest.main()
