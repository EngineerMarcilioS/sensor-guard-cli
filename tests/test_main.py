import json
import tempfile
import unittest

from pathlib import Path
from sensor_guard_cli.main import run_pipeline


class TestMainPipeline(unittest.TestCase):

    def test_complete_pipeline(self):

        with tempfile.TemporaryDirectory() as temp_dir:

            temp_path = Path(temp_dir)

            input_path = temp_path / "sensors.csv"
            output_path = temp_path / "reports" / "report.json"

            input_path.write_text(
                "timestamp,sensor_id,value\n"
                "2026-11-10 08:00:00,TEMP01,25.0\n"
                "2026-11-10 08:01:00,TEMP01,25.5\n"
                "2026-11-10 08:02:00,TEMP01,26.0\n",
                encoding="utf-8"
            )

            report = run_pipeline(
                str(input_path),
                str(output_path)
            )

            self.assertTrue(output_path.exists())

            self.assertEqual(
                report["summary"]["total_measurements"],
                3
            )

            self.assertEqual(
                report["summary"]["valid_measurements"],
                3
            )

            self.assertEqual(
                report["summary"]["invalid_measurements"],
                0
            )

            self.assertIn(
                "TEMP01",
                report["statistics"]
            )

            with output_path.open(
                "r",
                encoding="utf-8"
            ) as file:
                loaded_report = json.load(file)

            self.assertEqual(loaded_report, report)



    def test_iqr_anomaly_integration(self):

        with tempfile.TemporaryDirectory() as temp_dir:

            temp_path = Path(temp_dir)
            input_path = temp_path / "iqr_sensors.csv"
            output_path = temp_path / "reports" / "iqr_report.json"

            input_path.write_text(
                "timestamp,sensor_id,value\n"
                "2026-11-10 08:00:00,TEMP01,9\n"
                "2026-11-10 08:01:00,TEMP01,10\n"
                "2026-11-10 08:02:00,TEMP01,10\n"
                "2026-11-10 08:03:00,TEMP01,10\n"
                "2026-11-10 08:04:00,TEMP01,11\n"
                "2026-11-10 08:05:00,TEMP01,50\n",
                encoding="utf-8"
            )

            report = run_pipeline(
                str(input_path),
                str(output_path)
            )

            self.assertEqual(
                report["summary"]["iqr_anomalies_detected"],
                1
            )
            self.assertEqual(
                report["iqr_anomalies"][0]["sensor_id"],
                "TEMP01"
            )
            self.assertEqual(
                report["iqr_anomalies"][0]["value"],
                50.0
            )

    def test_iqr_skips_sensor_with_insufficient_measurements(self):

        with tempfile.TemporaryDirectory() as temp_dir:

            temp_path = Path(temp_dir)
            input_path = temp_path / "small_sample.csv"
            output_path = temp_path / "reports" / "report.json"

            input_path.write_text(
                "timestamp,sensor_id,value\n"
                "2026-11-10 08:00:00,TEMP01,9\n"
                "2026-11-10 08:01:00,TEMP01,10\n"
                "2026-11-10 08:02:00,TEMP01,11\n",
                encoding="utf-8"
            )

            report = run_pipeline(
                str(input_path),
                str(output_path)
            )

            self.assertEqual(
                report["summary"]["iqr_sensors_skipped"],
                1
            )
            self.assertEqual(
                report["iqr_skipped_sensors"],
                [{
                    "sensor_id": "TEMP01",
                    "measurement_count": 3,
                    "minimum_required": 4
                }]
            )

    def test_invalid_iqr_factor_in_pipeline(self):

        with self.assertRaises(ValueError):
            run_pipeline(iqr_factor=0)
    def test_operational_limits_integration_uses_only_valid_measurements(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_path = temp_path / "sensors.csv"
            limits_path = temp_path / "limits.csv"
            output_path = temp_path / "report.json"

            input_path.write_text(
                "timestamp,sensor_id,value\n"
                "2026-11-10 08:00:00,TEMP01,15\n"
                "2026-11-10 08:01:00,TEMP01,25\n"
                "2026-11-10 08:02:00,TEMP01,35\n"
                "2026-11-10 08:03:00,TEMP01,invalid\n",
                encoding="utf-8"
            )
            limits_path.write_text(
                "sensor_id,min_value,max_value,reference_value,lower_tolerance,upper_tolerance\n"
                "TEMP01,20,30,,,\n",
                encoding="utf-8"
            )

            report = run_pipeline(
                input_path=str(input_path),
                output_path=str(output_path),
                limits_path=str(limits_path)
            )

            self.assertEqual(
                report["summary"]["operational_violations_detected"],
                2
            )
            self.assertEqual(
                [item["value"] for item in report["operational_violations"]],
                [15.0, 35.0]
            )
            self.assertEqual(
                report["operational_violations"][0]["type"],
                "below_minimum"
            )
            self.assertEqual(
                report["operational_violations"][1]["type"],
                "above_maximum"
            )
            self.assertEqual(
                report["summary"]["invalid_measurements"],
                1
            )


if __name__ == "__main__":
    unittest.main()

