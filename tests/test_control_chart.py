import unittest
from sensor_guard_cli.control_chart import control_chart


def serie(sensor, valores):
    return [{"timestamp": f"2026-11-08 08:{i:02d}:00", "sensor_id": sensor,
             "value": str(v)} for i, v in enumerate(valores)]


class TestControlChart(unittest.TestCase):
    def test_ponto_fora_de_controle(self):
        resultado = control_chart(serie("T1", [10] * 19 + [30]))
        self.assertEqual(len(resultado["T1"]["out_of_control"]), 1)
        self.assertGreater(resultado["T1"]["upper_control_limit"],
                           resultado["T1"]["mean"])

    def test_serie_estavel(self):
        resultado = control_chart(serie("T1", [25, 25.1] * 10))
        self.assertEqual(resultado["T1"]["out_of_control"], [])


if __name__ == "__main__":
    unittest.main()
