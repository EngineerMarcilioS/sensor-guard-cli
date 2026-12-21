import tempfile
import unittest
from pathlib import Path

from sensor_guard_cli.operational_limits import (
    load_sensor_limits,
    detect_operational_violations,
)


class TestOperationalLimits(unittest.TestCase):

    def test_load_direct_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "limits.csv"
            path.write_text(
                "sensor_id,min_value,max_value,reference_value,lower_tolerance,upper_tolerance\n"
                "TEMP01,18,39,,,\n",
                encoding="utf-8",
            )
            result = load_sensor_limits(path)
            self.assertEqual(result["TEMP01"]["min_value"], 18.0)
            self.assertEqual(result["TEMP01"]["max_value"], 39.0)
            self.assertEqual(result["TEMP01"]["source"], "direct")

    def test_calculate_asymmetric_tolerances(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "limits.csv"
            path.write_text(
                "sensor_id,min_value,max_value,reference_value,lower_tolerance,upper_tolerance\n"
                "TEMP01,,,30,12,9\n",
                encoding="utf-8",
            )
            result = load_sensor_limits(path)["TEMP01"]
            self.assertEqual(result["min_value"], 18.0)
            self.assertEqual(result["max_value"], 39.0)
            self.assertEqual(result["source"], "calculated")

    def test_direct_limits_take_priority(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "limits.csv"
            path.write_text(
                "sensor_id,min_value,max_value,reference_value,lower_tolerance,upper_tolerance\n"
                "TEMP01,10,40,30,12,9\n",
                encoding="utf-8",
            )
            result = load_sensor_limits(path)["TEMP01"]
            self.assertEqual(result["min_value"], 10.0)
            self.assertEqual(result["max_value"], 40.0)
            self.assertEqual(result["source"], "direct")

    def test_detect_lower_and_upper_violations(self):
        measurements = [
            {"sensor_id": "TEMP01", "value": 17.9},
            {"sensor_id": "TEMP01", "value": 39.1},
        ]
        limits = {
            "TEMP01": {
                "min_value": 18.0,
                "max_value": 39.0,
                "source": "calculated",
            }
        }
        result = detect_operational_violations(measurements, limits)
        self.assertEqual(len(result["violations"]), 2)
        self.assertEqual(
            [item["type"] for item in result["violations"]],
            ["below_minimum", "above_maximum"],
        )


    def test_limits_are_inclusive(self):
        measurements = [
            {"sensor_id": "TEMP01", "value": 18.0},
            {"sensor_id": "TEMP01", "value": 39.0},
        ]
        limits = {
            "TEMP01": {
                "min_value": 18.0,
                "max_value": 39.0,
                "source": "direct",
            }
        }
        result = detect_operational_violations(measurements, limits)
        self.assertEqual(result["violations"], [])

    def test_sensor_without_configuration_is_reported(self):
        measurements = [
            {"sensor_id": "TEMP02", "value": 25.0},
        ]
        result = detect_operational_violations(measurements, {})
        self.assertEqual(result["violations"], [])
        self.assertEqual(result["sensors_without_limits"], ["TEMP02"])


    def test_rejects_incomplete_direct_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "limits.csv"
            path.write_text(
                "sensor_id,min_value,max_value,reference_value,lower_tolerance,upper_tolerance\n"
                "TEMP01,18,,,,\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_sensor_limits(path)

    def test_rejects_duplicate_sensor_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "limits.csv"
            path.write_text(
                "sensor_id,min_value,max_value,reference_value,lower_tolerance,upper_tolerance\n"
                "TEMP01,18,39,,,\n"
                "TEMP01,20,40,,,\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_sensor_limits(path)

    def test_rejects_negative_tolerance(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "limits.csv"
            path.write_text(
                "sensor_id,min_value,max_value,reference_value,lower_tolerance,upper_tolerance\n"
                "TEMP01,,,30,-2,9\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_sensor_limits(path)

    def test_rejects_duplicate_sensor_when_first_row_has_no_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "limits.csv"
            path.write_text(
                "sensor_id,min_value,max_value,reference_value,lower_tolerance,upper_tolerance\n"
                "TEMP03,,,,,\n"
                "TEMP03,10,40,,,\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "duplicado"):
                load_sensor_limits(path)

    def test_rejects_non_finite_direct_limit(self):
        for invalid_value in ("nan", "inf", "-inf"):
            with self.subTest(value=invalid_value):
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory) / "limits.csv"
                    path.write_text(
                        "sensor_id,min_value,max_value,reference_value,lower_tolerance,upper_tolerance\n"
                        f"TEMP01,{invalid_value},40,,,\n",
                        encoding="utf-8",
                    )
                    with self.assertRaisesRegex(ValueError, "finito"):
                        load_sensor_limits(path)

    def test_rejects_non_finite_calculated_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "limits.csv"
            path.write_text(
                "sensor_id,min_value,max_value,reference_value,lower_tolerance,upper_tolerance\n"
                "TEMP01,,,1.7e308,1,1.7e308\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "calculados"):
                load_sensor_limits(path)


if __name__ == "__main__":
    unittest.main()

