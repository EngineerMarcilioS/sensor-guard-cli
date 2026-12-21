import unittest
import sys
import io

from unittest.mock import patch
from contextlib import redirect_stdout, redirect_stderr

from sensor_guard_cli.__main__ import main


class TestCLI(unittest.TestCase):

    def setUp(self):
        self.report = {
            "summary": {
                "total_measurements": 5,
                "valid_measurements": 5,
                "invalid_measurements": 0,
                "anomalies_detected": 0,
                "iqr_anomalies_detected": 0,
                "iqr_sensors_skipped": 0,
                "operational_violations_detected": 0,
                "operational_sensors_without_limits": 0
            }
        }

    def test_default_arguments(self):

        with patch("sys.argv", ["sensor_guard_cli"]):
            with patch(
                "sensor_guard_cli.__main__.run_pipeline",
                return_value=self.report
            ) as mock_pipeline:

                output = io.StringIO()

                with redirect_stdout(output):
                    main()

                mock_pipeline.assert_called_once_with(
                    input_path="data/sensors.csv",
                    output_path="reports/report.json",
                    threshold=3.0,
                    iqr_factor=1.5,
                    limits_path=None,
            html_path=None
                )

                self.assertIn(
                    "Análise concluída com sucesso!",
                    output.getvalue()
                )

    def test_custom_arguments(self):

        arguments = [
            "sensor_guard_cli",
            "--input", "data/custom.csv",
            "--output", "reports/custom.json",
            "--threshold", "2.5"
        ]

        with patch("sys.argv", arguments):
            with patch(
                "sensor_guard_cli.__main__.run_pipeline",
                return_value=self.report
            ) as mock_pipeline:

                with redirect_stdout(io.StringIO()):
                    main()

                mock_pipeline.assert_called_once_with(
                    input_path="data/custom.csv",
                    output_path="reports/custom.json",
                    threshold=2.5,
                    iqr_factor=1.5,
                    limits_path=None,
            html_path=None
                )

    def test_missing_input_file(self):

        with patch("sys.argv", ["sensor_guard_cli"]):
            with patch(
                "sensor_guard_cli.__main__.run_pipeline",
                side_effect=FileNotFoundError("Arquivo não encontrado")
            ):

                error_output = io.StringIO()

                with redirect_stderr(error_output):
                    with self.assertRaises(SystemExit) as context:
                        main()

                self.assertEqual(context.exception.code, 1)

                self.assertIn(
                    "Arquivo não encontrado",
                    error_output.getvalue()
                )

    def test_invalid_threshold(self):

        arguments = [
            "sensor_guard_cli",
            "--threshold", "0"
        ]

        with patch("sys.argv", arguments):
            with patch(
                "sensor_guard_cli.__main__.run_pipeline"
            ) as mock_pipeline:

                error_output = io.StringIO()

                with redirect_stderr(error_output):
                    with self.assertRaises(SystemExit) as context:
                        main()

                self.assertEqual(context.exception.code, 2)

                self.assertIn(
                    "--threshold deve ser maior que zero.",
                    error_output.getvalue()
                )

                mock_pipeline.assert_not_called()


    def test_custom_iqr_factor(self):

        arguments = [
            "sensor_guard_cli",
            "--iqr-factor", "2.0"
        ]

        with patch("sys.argv", arguments):
            with patch(
                "sensor_guard_cli.__main__.run_pipeline",
                return_value=self.report
            ) as mock_pipeline:

                with redirect_stdout(io.StringIO()):
                    main()

                mock_pipeline.assert_called_once_with(
                    input_path="data/sensors.csv",
                    output_path="reports/report.json",
                    threshold=3.0,
                    iqr_factor=2.0,
                    limits_path=None,
            html_path=None
                )

    def test_invalid_iqr_factor_zero(self):

        arguments = [
            "sensor_guard_cli",
            "--iqr-factor", "0"
        ]

        with patch("sys.argv", arguments):
            with patch(
                "sensor_guard_cli.__main__.run_pipeline"
            ) as mock_pipeline:

                error_output = io.StringIO()

                with redirect_stderr(error_output):
                    with self.assertRaises(SystemExit) as context:
                        main()

                self.assertEqual(context.exception.code, 2)
                self.assertIn(
                    "--iqr-factor deve ser maior que zero.",
                    error_output.getvalue()
                )
                mock_pipeline.assert_not_called()

    def test_invalid_iqr_factor_negative(self):

        arguments = [
            "sensor_guard_cli",
            "--iqr-factor", "-1.0"
        ]

        with patch("sys.argv", arguments):
            with patch(
                "sensor_guard_cli.__main__.run_pipeline"
            ) as mock_pipeline:

                error_output = io.StringIO()

                with redirect_stderr(error_output):
                    with self.assertRaises(SystemExit) as context:
                        main()

                self.assertEqual(context.exception.code, 2)
                self.assertIn(
                    "--iqr-factor deve ser maior que zero.",
                    error_output.getvalue()
                )
                mock_pipeline.assert_not_called()


    def test_limits_argument(self):

        arguments = [
            "sensor_guard_cli",
            "--limits", "data/sensor_limits.csv"
        ]

        with patch("sys.argv", arguments):
            with patch(
                "sensor_guard_cli.__main__.run_pipeline",
                return_value=self.report
            ) as mock_pipeline:

                with redirect_stdout(io.StringIO()):
                    main()

                mock_pipeline.assert_called_once_with(
                    input_path="data/sensors.csv",
                    output_path="reports/report.json",
                    threshold=3.0,
                    iqr_factor=1.5,
                    limits_path="data/sensor_limits.csv",
            html_path=None
                )

if __name__ == "__main__":
    unittest.main()
