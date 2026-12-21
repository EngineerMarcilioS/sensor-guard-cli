import unittest
from sensor_guard_cli.temporal import detect_stuck_sensors, detect_drift


def serie(sensor, valores):
    return [{"timestamp": f"2026-11-08 08:{i:02d}:00", "sensor_id": sensor,
             "value": str(v)} for i, v in enumerate(valores)]


class TestTemporal(unittest.TestCase):
    def test_sensor_travado(self):
        achados = detect_stuck_sensors(serie("T1", [25, 25, 25, 25, 25, 26]))
        self.assertEqual(len(achados), 1)
        self.assertEqual(achados[0]["run_length"], 5)

    def test_sem_travamento(self):
        self.assertEqual(detect_stuck_sensors(serie("T1", [25, 25.1, 25, 25.2])), [])

    def test_deriva_para_cima(self):
        achados = detect_drift(serie("T1", [20 + i * 0.5 for i in range(20)]))
        self.assertEqual(len(achados), 1)
        self.assertEqual(achados[0]["direction"], "up")

    def test_serie_estavel_sem_deriva(self):
        self.assertEqual(detect_drift(serie("T1", [25, 25.1] * 10)), [])


if __name__ == "__main__":
    unittest.main()
