import json
import unittest
import tempfile

from pathlib import Path
from sensor_guard_cli.reporter import generate_report


class TestReporter(unittest.TestCase):

    def setUp(self):
        self.quality = {
            "total": 3,
            "valid": 2,
            "invalid": 1,
            "issues": [
                {
                    "line": 3,
                    "errors": ["Valor numérico inválido"]
                }
            ]
        }

        self.statistics = {
            "TEMP01": {
                "count": 2,
                "mean": 25.5,
                "median": 25.5,
                "std_dev": 0.5,
                "min": 25.0,
                "max": 26.0
            }
        }

        self.anomalies = [
            {
                "sensor_id": "TEMP01",
                "value": 50.0,
                "mean": 25.5,
                "std_dev": 0.5,
                "z_score": 49.0
            }
        ]

    def test_generate_and_read_json_report(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "subdir" / "report.json"

            report = generate_report(
                self.quality,
                self.statistics,
                self.anomalies,
                str(output_path)
            )

            self.assertTrue(output_path.exists())

            with output_path.open("r", encoding="utf-8") as file:
                loaded_report = json.load(file)

            self.assertEqual(loaded_report, report)
            self.assertEqual(report["summary"]["total_measurements"], 3)
            self.assertEqual(report["summary"]["valid_measurements"], 2)
            self.assertEqual(report["summary"]["invalid_measurements"], 1)
            self.assertEqual(report["summary"]["anomalies_detected"], 1)
            self.assertEqual(
                report["quality_issues"][0]["errors"][0],
                "Valor numérico inválido"
            )

    def test_iqr_fields_in_json_report(self):
        iqr_anomalies = [
            {
                "sensor_id": "TEMP01",
                "value": 50.0,
                "q1": 10.0,
                "q3": 10.75,
                "iqr": 0.75,
                "lower_bound": 8.875,
                "upper_bound": 11.875
            }
        ]

        skipped_sensors = [
            {
                "sensor_id": "TEMP02",
                "measurement_count": 3,
                "minimum_required": 4
            }
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "report.json"

            report = generate_report(
                self.quality,
                self.statistics,
                self.anomalies,
                str(output_path),
                iqr_anomalies=iqr_anomalies,
                iqr_skipped_sensors=skipped_sensors
            )

            with output_path.open("r", encoding="utf-8") as file:
                loaded_report = json.load(file)

            self.assertEqual(loaded_report, report)
            self.assertEqual(report["summary"]["iqr_anomalies_detected"], 1)
            self.assertEqual(report["summary"]["iqr_sensors_skipped"], 1)
            self.assertEqual(report["iqr_anomalies"], iqr_anomalies)
            self.assertEqual(report["iqr_skipped_sensors"], skipped_sensors)

    def test_iqr_defaults_preserve_compatibility(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "report.json"

            report = generate_report(
                self.quality,
                self.statistics,
                self.anomalies,
                str(output_path)
            )

            self.assertEqual(report["summary"]["iqr_anomalies_detected"], 0)
            self.assertEqual(report["summary"]["iqr_sensors_skipped"], 0)
            self.assertEqual(report["iqr_anomalies"], [])
            self.assertEqual(report["iqr_skipped_sensors"], [])

    def test_operational_limit_fields_in_json_report(self):
        violations = [
            {
                "sensor_id": "TEMP01",
                "value": 15.0,
                "min_value": 20.0,
                "max_value": 30.0,
                "source": "direct",
                "type": "below_minimum"
            }
        ]
        sensors_without_limits = ["TEMP02"]

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "report.json"

            report = generate_report(
                self.quality,
                self.statistics,
                self.anomalies,
                str(output_path),
                operational_violations=violations,
                sensors_without_operational_limits=sensors_without_limits
            )

            self.assertEqual(
                report["summary"]["operational_violations_detected"],
                1
            )
            self.assertEqual(
                report["summary"]["operational_sensors_without_limits"],
                1
            )
            self.assertEqual(report["operational_violations"], violations)
            self.assertEqual(
                report["sensors_without_operational_limits"],
                sensors_without_limits
            )

    def test_operational_limit_defaults_preserve_compatibility(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "report.json"

            report = generate_report(
                self.quality,
                self.statistics,
                self.anomalies,
                str(output_path)
            )

            self.assertEqual(
                report["summary"]["operational_violations_detected"],
                0
            )
            self.assertEqual(
                report["summary"]["operational_sensors_without_limits"],
                0
            )
            self.assertEqual(report["operational_violations"], [])
            self.assertEqual(
                report["sensors_without_operational_limits"],
                []
            )



if __name__ == "__main__":
    unittest.main()
