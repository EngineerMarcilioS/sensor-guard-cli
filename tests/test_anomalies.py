import unittest

from sensor_guard_cli.anomalies import detect_anomalies, detect_iqr_anomalies


class TestAnomalyDetection(unittest.TestCase):

    def test_detect_high_anomaly(self):
        data = [
            {"sensor_id": "TEMP01", "value": 10},
            {"sensor_id": "TEMP01", "value": 11},
            {"sensor_id": "TEMP01", "value": 10},
            {"sensor_id": "TEMP01", "value": 9},
            {"sensor_id": "TEMP01", "value": 10},
            {"sensor_id": "TEMP01", "value": 50},
        ]

        result = detect_anomalies(data, threshold=2.0)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["value"], 50)
        self.assertGreater(result[0]["z_score"], 0)

    def test_detect_low_anomaly(self):
        data = [
            {"sensor_id": "TEMP01", "value": 10},
            {"sensor_id": "TEMP01", "value": 11},
            {"sensor_id": "TEMP01", "value": 10},
            {"sensor_id": "TEMP01", "value": 9},
            {"sensor_id": "TEMP01", "value": 10},
            {"sensor_id": "TEMP01", "value": -30},
        ]

        result = detect_anomalies(data, threshold=2.0)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["value"], -30)
        self.assertLess(result[0]["z_score"], 0)

    def test_zero_standard_deviation(self):
        data = [
            {"sensor_id": "TEMP01", "value": 25},
            {"sensor_id": "TEMP01", "value": 25},
            {"sensor_id": "TEMP01", "value": 25},
        ]

        result = detect_anomalies(data)

        self.assertEqual(result, [])

    def test_invalid_threshold(self):
        data = [
            {"sensor_id": "TEMP01", "value": 10}
        ]

        with self.assertRaises(ValueError):
            detect_anomalies(data, threshold=0)


    def test_detect_high_iqr_anomaly(self):
        data = [
            {"sensor_id": "TEMP01", "value": value}
            for value in [9, 10, 10, 10, 11, 50]
        ]

        result = detect_iqr_anomalies(data)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["value"], 50)
        self.assertGreater(result[0]["value"], result[0]["upper_bound"])

    def test_detect_low_iqr_anomaly(self):
        data = [
            {"sensor_id": "TEMP01", "value": value}
            for value in [-30, 9, 10, 10, 10, 11]
        ]

        result = detect_iqr_anomalies(data)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["value"], -30)
        self.assertLess(result[0]["value"], result[0]["lower_bound"])

    def test_no_iqr_anomalies(self):
        data = [
            {"sensor_id": "TEMP01", "value": value}
            for value in [9, 10, 10, 10, 11, 11]
        ]

        result = detect_iqr_anomalies(data)

        self.assertEqual(result, [])

    def test_zero_iqr_detects_different_value(self):
        data = [
            {"sensor_id": "TEMP01", "value": value}
            for value in [10, 10, 10, 10, 10, 50]
        ]

        result = detect_iqr_anomalies(data)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["value"], 50)

    def test_invalid_iqr_factor(self):
        data = [
            {"sensor_id": "TEMP01", "value": value}
            for value in [9, 10, 10, 10, 11]
        ]

        with self.assertRaises(ValueError):
            detect_iqr_anomalies(data, factor=0)

    def test_insufficient_iqr_measurements(self):
        data = [
            {"sensor_id": "TEMP01", "value": value}
            for value in [9, 10, 11]
        ]

        with self.assertRaises(ValueError):
            detect_iqr_anomalies(data)


if __name__ == "__main__":
    unittest.main()
