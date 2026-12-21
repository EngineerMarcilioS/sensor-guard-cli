import unittest

from sensor_guard_cli.statistics import calculate_statistics


class TestStatistics(unittest.TestCase):

    def test_basic_statistics(self):
        data = [
            {"sensor_id": "TEMP01", "value": 10.0},
            {"sensor_id": "TEMP01", "value": 20.0},
            {"sensor_id": "TEMP01", "value": 30.0},
        ]

        result = calculate_statistics(data)["TEMP01"]

        self.assertEqual(result["count"], 3)
        self.assertAlmostEqual(result["mean"], 20.0)
        self.assertAlmostEqual(result["median"], 20.0)
        self.assertAlmostEqual(result["std_dev"], 8.1649658)
        self.assertEqual(result["min"], 10.0)
        self.assertEqual(result["max"], 30.0)

    def test_single_measurement(self):
        data = [
            {"sensor_id": "TEMP01", "value": "12.5"}
        ]

        result = calculate_statistics(data)["TEMP01"]

        self.assertEqual(result["count"], 1)
        self.assertEqual(result["mean"], 12.5)
        self.assertEqual(result["median"], 12.5)
        self.assertEqual(result["std_dev"], 0.0)
        self.assertEqual(result["min"], 12.5)
        self.assertEqual(result["max"], 12.5)

    def test_sensors_are_calculated_independently(self):
        data = [
            {"sensor_id": "TEMP01", "value": "10"},
            {"sensor_id": "TEMP01", "value": "20"},
            {"sensor_id": "TEMP02", "value": "100"},
            {"sensor_id": "TEMP02", "value": "200"},
        ]

        result = calculate_statistics(data)

        self.assertEqual(set(result), {"TEMP01", "TEMP02"})
        self.assertAlmostEqual(result["TEMP01"]["mean"], 15.0)
        self.assertAlmostEqual(result["TEMP02"]["mean"], 150.0)

    def test_empty_measurements(self):
        result = calculate_statistics([])

        self.assertEqual(result, {})


if __name__ == "__main__":
    unittest.main()