import argparse

from sensor_guard_cli.main import run_pipeline


def main():
    parser = argparse.ArgumentParser(
        prog="sensor-guard-cli",
        description="Análise de qualidade e anomalias em sensores."
    )

    parser.add_argument(
        "--input",
        default="data/sensors.csv",
        help="Caminho do arquivo CSV de entrada."
    )

    parser.add_argument(
        "--output",
        default="reports/report.json",
        help="Caminho do relatório JSON."
    )

    parser.add_argument(
        "--threshold",
        type=float,
        default=3.0,
        help="Limite de Z-score para detectar anomalias."
    )

    parser.add_argument(
        "--iqr-factor",
        type=float,
        default=1.5,
        help="Fator multiplicador do IQR (padrão: 1.5)."
    )

    parser.add_argument(
        "--limits",
        default=None,
        help="Caminho do CSV com limites operacionais dos sensores."
    )

    parser.add_argument(
        "--html",
        nargs="?",
        const="reports/report.html",
        default=None,
        help="Gera também o resumo visual HTML (caminho opcional)."
    )

    args = parser.parse_args()

    if args.threshold <= 0:
        parser.error("--threshold deve ser maior que zero.")

    if args.iqr_factor <= 0:
        parser.error("--iqr-factor deve ser maior que zero.")

    try:
        report = run_pipeline(
            input_path=args.input,
            output_path=args.output,
            threshold=args.threshold,
            iqr_factor=args.iqr_factor,
            limits_path=args.limits,
            html_path=args.html
        )

    except (FileNotFoundError, ValueError) as error:
        parser.exit(
            1,
            f"\nErro: {error}\n"
        )

    summary = report["summary"]

    print("\n========== SENSOR-GUARD-CLI ==========")
    print("Análise concluída com sucesso!")
    print("==============================")

    print(f"Total de medições: {summary['total_measurements']}")
    print(f"Medições válidas:  {summary['valid_measurements']}")
    print(f"Medições inválidas: {summary['invalid_measurements']}")
    print(f"Anomalias Z-score: {summary['anomalies_detected']}")
    print(f"Anomalias IQR: {summary['iqr_anomalies_detected']}")
    print(f"Sensores ignorados pelo IQR: {summary['iqr_sensors_skipped']}")
    print(
        f"Violações operacionais: "
        f"{summary['operational_violations_detected']}"
    )
    print(
        f"Sensores sem limites operacionais: "
        f"{summary['operational_sensors_without_limits']}"
    )

    print("==============================")
    print(f"Relatório gerado: {args.output}")
    if args.html:
        print(f"Resumo visual HTML: {args.html}")
    print("==============================")


if __name__ == "__main__":
    main()
