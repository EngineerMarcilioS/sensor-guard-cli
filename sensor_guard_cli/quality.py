from math import isfinite


def analyze_quality(measurements: list[dict]) -> dict:
    """
    Analisa a qualidade dos registros dos sensores.

    Verifica:
    - Campos ausentes.
    - Valores numéricos inválidos.
    - Valores não finitos.
    - Registros duplicados.
    """

    valid_measurements = []
    issues = []
    seen = set()

    for line_number, row in enumerate(measurements, start=2):
        row_issues = []

        timestamp = row.get("timestamp")
        sensor_id = row.get("sensor_id")
        raw_value = row.get("value")

        if timestamp is None or not timestamp.strip():
            row_issues.append("Timestamp ausente")

        if sensor_id is None or not sensor_id.strip():
            row_issues.append("Identificação do sensor ausente")

        if raw_value is None or not raw_value.strip():
            row_issues.append("Valor ausente")
        else:
            try:
                value = float(raw_value)
            except ValueError:
                row_issues.append("Valor numérico inválido")
            else:
                if not isfinite(value):
                    row_issues.append("Valor não finito")

        if row_issues:
            issues.append({
                "line": line_number,
                "errors": row_issues
            })
            continue

        timestamp = timestamp.strip()
        sensor_id = sensor_id.strip()

        record_key = (timestamp, sensor_id, value)

        if record_key in seen:
            issues.append({
                "line": line_number,
                "errors": ["Registro duplicado"]
            })
            continue

        seen.add(record_key)

        valid_measurements.append({
            "timestamp": timestamp,
            "sensor_id": sensor_id,
            "value": value
        })

    return {
        "total": len(measurements),
        "valid": len(valid_measurements),
        "invalid": len(issues),
        "valid_measurements": valid_measurements,
        "issues": issues
    }