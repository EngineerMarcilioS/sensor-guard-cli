import tempfile
import unittest
from pathlib import Path
from sensor_guard_cli.main import run_pipeline


class TestHtmlReport(unittest.TestCase):
    def test_gera_html_com_graficos(self):
        with tempfile.TemporaryDirectory() as tmp:
            html_path = str(Path(tmp) / "report.html")
            run_pipeline(output_path=str(Path(tmp) / "r.json"),
                         limits_path="data/sensor_limits.csv",
                         html_path=html_path)
            conteudo = Path(html_path).read_text(encoding="utf-8")
            self.assertIn("Carta de controle", conteudo)
            self.assertIn("Pareto de ocorrências", conteudo)
            self.assertIn("<svg", conteudo)
            self.assertIn("TEMP01", conteudo)

    def test_sem_html_nao_gera_arquivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_pipeline(output_path=str(Path(tmp) / "r.json"))
            self.assertFalse((Path(tmp) / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
