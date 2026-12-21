import json
from pathlib import Path


def generate_report(
    quality: dict,
    statistics: dict,
    anomalies: list[dict],
    output_path: str = "reports/report.json",
    iqr_anomalies: list[dict] | None = None,
    iqr_skipped_sensors: list[dict] | None = None,
    operational_violations: list[dict] | None = None,
    sensors_without_operational_limits: list[str] | None = None,
    stuck_sensors: list[dict] | None = None,
    drift: list[dict] | None = None,
    control_charts: dict | None = None
) -> dict:
    """
    Gera um relatório JSON com qualidade, estatísticas,
    anomalias estatísticas e violações de limites operacionais.
    """

    if iqr_anomalies is None:
        iqr_anomalies = []

    if iqr_skipped_sensors is None:
        iqr_skipped_sensors = []

    if operational_violations is None:
        operational_violations = []

    if sensors_without_operational_limits is None:
        sensors_without_operational_limits = []

    if stuck_sensors is None:
        stuck_sensors = []

    if drift is None:
        drift = []

    if control_charts is None:
        control_charts = {}

    report = {
        "summary": {
            "total_measurements": quality['total'],
            "valid_measurements": quality['valid'],
            "invalid_measurements": quality['invalid'],
            "anomalies_detected": len(anomalies),
            "iqr_anomalies_detected": len(iqr_anomalies),
            "iqr_sensors_skipped": len(iqr_skipped_sensors),
            "operational_violations_detected": len(operational_violations),
            "operational_sensors_without_limits": len(
                sensors_without_operational_limits
            ),
            "stuck_sensors_detected": len(stuck_sensors),
            "drift_detected": len(drift),
            "out_of_control_points": sum(
                len(c["out_of_control"]) for c in control_charts.values()
            )
        },
        "statistics": statistics,
        "anomalies": anomalies,
        "iqr_anomalies": iqr_anomalies,
        "iqr_skipped_sensors": iqr_skipped_sensors,
        "operational_violations": operational_violations,
        "sensors_without_operational_limits": sensors_without_operational_limits,
        "stuck_sensors": stuck_sensors,
        "drift": drift,
        "control_charts": control_charts,
        "quality_issues": quality['issues']
    }

    destination = Path(output_path)

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with destination.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    return report
