import unittest

from sensor_guard_cli.quality import analyze_quality


class TestDataQuality(unittest.TestCase):

    def test_valid_measurement(self):
        data = [{
            "timestamp": "2026-11-08 08:00:00",
            "sensor_id": "TEMP01",
            "value": "25.4"
        }]

        result = analyze_quality(data)

        self.assertEqual(result["valid"], 1)
        self.assertEqual(result["invalid"], 0)

    def test_invalid_numeric_value(self):
        data = [{
            "timestamp": "2026-11-08 08:00:00",
            "sensor_id": "TEMP01",
            "value": "ERRO"
        }]

        result = analyze_quality(data)

        self.assertEqual(result["invalid"], 1)
        self.assertIn(
            "Valor numérico inválido",
            result["issues"][0]["errors"]
        )

    def test_missing_value(self):
        data = [{
            "timestamp": "2026-11-08 08:00:00",
            "sensor_id": "TEMP01",
            "value": None
        }]

        result = analyze_quality(data)

        self.assertEqual(result["invalid"], 1)
        self.assertIn(
            "Valor ausente",
            result["issues"][0]["errors"]
        )

    def test_non_finite_value(self):
        for value in ["NaN", "inf", "-inf"]:
            with self.subTest(value=value):
                data = [{
                    "timestamp": "2026-11-08 08:00:00",
                    "sensor_id": "TEMP01",
                    "value": value
                }]

                result = analyze_quality(data)

                self.assertEqual(result["invalid"], 1)
                self.assertIn(
                    "Valor não finito",
                    result["issues"][0]["errors"]
                )

    def test_duplicate_measurement(self):
        measurement = {
            "timestamp": "2026-11-08 08:00:00",
            "sensor_id": "TEMP01",
            "value": "25.4"
        }

        data = [measurement, measurement.copy()]

        result = analyze_quality(data)

        self.assertEqual(result["valid"], 1)
        self.assertEqual(result["invalid"], 1)
        self.assertIn(
            "Registro duplicado",
            result["issues"][0]["errors"]
        )


if __name__ == "__main__":
    unittest.main()