from sensor_guard_cli.loader import load_csv
from sensor_guard_cli.quality import analyze_quality
from sensor_guard_cli.statistics import calculate_statistics
from sensor_guard_cli.anomalies import detect_anomalies, detect_iqr_anomalies
from sensor_guard_cli.reporter import generate_report
from sensor_guard_cli.operational_limits import load_sensor_limits, detect_operational_violations
from sensor_guard_cli.temporal import detect_stuck_sensors, detect_drift
from sensor_guard_cli.control_chart import control_chart
from sensor_guard_cli.html_report import generate_html_report


def run_pipeline(
    input_path: str = "data/sensors.csv",
    output_path: str = "reports/report.json",
    threshold: float = 3.0,
    iqr_factor: float = 1.5,
    limits_path: str | None = None,
    html_path: str | None = None,
) -> dict:
    """Executa o pipeline completo do sensor-guard-cli."""
    if iqr_factor <= 0:
        raise ValueError("O fator IQR deve ser maior que zero.")

    measurements = load_csv(input_path)
    quality = analyze_quality(measurements)
    valid_measurements = quality["valid_measurements"]
    statistics = calculate_statistics(valid_measurements)
    anomalies = detect_anomalies(valid_measurements, threshold=threshold)

    measurements_by_sensor = {}
    for measurement in valid_measurements:
        sensor_id = measurement["sensor_id"]
        measurements_by_sensor.setdefault(sensor_id, []).append(measurement)

    iqr_measurements = []
    iqr_skipped_sensors = []
    for sensor_id, sensor_measurements in measurements_by_sensor.items():
        if len(sensor_measurements) >= 4:
            iqr_measurements.extend(sensor_measurements)
        else:
            iqr_skipped_sensors.append({
                "sensor_id": sensor_id,
                "measurement_count": len(sensor_measurements),
                "minimum_required": 4
            })

    iqr_anomalies = detect_iqr_anomalies(
        iqr_measurements, factor=iqr_factor
    ) if iqr_measurements else []

    operational_violations = []
    sensors_without_operational_limits = []
    sensor_limits = None
    if limits_path is not None:
        sensor_limits = load_sensor_limits(limits_path)
        operational_result = detect_operational_violations(
            valid_measurements, sensor_limits
        )
        operational_violations = operational_result["violations"]
        sensors_without_operational_limits = operational_result[
            "sensors_without_limits"
        ]

    report = generate_report(
        quality,
        statistics,
        anomalies,
        output_path,
        iqr_anomalies=iqr_anomalies,
        iqr_skipped_sensors=iqr_skipped_sensors,
        operational_violations=operational_violations,
        sensors_without_operational_limits=sensors_without_operational_limits,
        stuck_sensors=detect_stuck_sensors(valid_measurements),
        drift=detect_drift(valid_measurements),
        control_charts=control_chart(valid_measurements)
    )
    if html_path is not None:
        generate_html_report(report, valid_measurements, html_path,
                             operational_limits=sensor_limits)
    return report
