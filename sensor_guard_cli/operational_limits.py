import csv
from math import isfinite


_REQUIRED_COLUMNS = {
    "sensor_id",
    "min_value",
    "max_value",
    "reference_value",
    "lower_tolerance",
    "upper_tolerance",
}


def _parse_number(raw_value, field_name, sensor_id):
    try:
        value = float(raw_value)
    except (TypeError, ValueError):
        raise ValueError(
            f"Sensor {sensor_id}: valor inválido para {field_name}."
        ) from None

    if not isfinite(value):
        raise ValueError(
            f"Sensor {sensor_id}: {field_name} deve ser finito."
        )

    return value


def _validate_bounds(min_value, max_value, sensor_id):
    if min_value >= max_value:
        raise ValueError(
            f"Sensor {sensor_id}: o limite mínimo deve ser menor que o máximo."
        )


def load_sensor_limits(file_path):
    """
    Carrega limites operacionais diretos ou calculados por tolerâncias.

    Limites diretos têm prioridade quando ambos estão configurados.
    Sensores sem qualquer limite são omitidos da configuração.
    """
    limits_by_sensor = {}
    seen_sensor_ids = set()

    with open(file_path, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError("O arquivo de limites está vazio.")

        if (
            len(reader.fieldnames) != len(_REQUIRED_COLUMNS)
            or set(reader.fieldnames) != _REQUIRED_COLUMNS
        ):
            raise ValueError(
                "Cabeçalho inválido. Colunas esperadas: "
                + ", ".join(sorted(_REQUIRED_COLUMNS))
            )

        for line_number, row in enumerate(reader, start=2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(
                    f"Linha {line_number}: quantidade de colunas inválida."
                )

            sensor_id = (row["sensor_id"] or "").strip()

            if not sensor_id:
                raise ValueError(
                    f"Linha {line_number}: identificação do sensor ausente."
                )

            if sensor_id in seen_sensor_ids:
                raise ValueError(
                    f"Linha {line_number}: sensor duplicado: {sensor_id}."
                )

            seen_sensor_ids.add(sensor_id)

            fields = {
                name: (row[name] or "").strip()
                for name in _REQUIRED_COLUMNS
                if name != "sensor_id"
            }

            direct_min = fields["min_value"]
            direct_max = fields["max_value"]

            if bool(direct_min) != bool(direct_max):
                raise ValueError(
                    f"Sensor {sensor_id}: informe min_value e max_value juntos."
                )

            if direct_min and direct_max:
                min_value = _parse_number(
                    direct_min, "min_value", sensor_id
                )
                max_value = _parse_number(
                    direct_max, "max_value", sensor_id
                )
                _validate_bounds(min_value, max_value, sensor_id)

                limits_by_sensor[sensor_id] = {
                    "min_value": min_value,
                    "max_value": max_value,
                    "source": "direct",
                }
                continue

            reference = fields["reference_value"]
            lower_tolerance = fields["lower_tolerance"]
            upper_tolerance = fields["upper_tolerance"]

            engineering_values = (
                reference,
                lower_tolerance,
                upper_tolerance,
            )

            if not any(engineering_values):
                continue

            if not all(engineering_values):
                raise ValueError(
                    f"Sensor {sensor_id}: informe reference_value, "
                    "lower_tolerance e upper_tolerance juntos."
                )

            reference_value = _parse_number(
                reference, "reference_value", sensor_id
            )
            lower_value = _parse_number(
                lower_tolerance, "lower_tolerance", sensor_id
            )
            upper_value = _parse_number(
                upper_tolerance, "upper_tolerance", sensor_id
            )

            if lower_value < 0 or upper_value < 0:
                raise ValueError(
                    f"Sensor {sensor_id}: tolerâncias não podem ser negativas."
                )

            min_value = reference_value - lower_value
            max_value = reference_value + upper_value

            if not isfinite(min_value) or not isfinite(max_value):
                raise ValueError(
                    f"Sensor {sensor_id}: limites calculados devem ser finitos."
                )

            _validate_bounds(min_value, max_value, sensor_id)

            limits_by_sensor[sensor_id] = {
                "min_value": min_value,
                "max_value": max_value,
                "source": "calculated",
            }

    return limits_by_sensor


def detect_operational_violations(measurements, sensor_limits):
    """
    Compara medições válidas com limites operacionais configurados.

    Os limites são inclusivos: somente valores estritamente abaixo
    do mínimo ou acima do máximo geram violações.
    """
    violations = []
    sensors_without_limits = []
    seen_unconfigured = set()

    for measurement in measurements:
        sensor_id = measurement["sensor_id"]
        value = measurement["value"]
        limits = sensor_limits.get(sensor_id)

        if limits is None:
            if sensor_id not in seen_unconfigured:
                sensors_without_limits.append(sensor_id)
                seen_unconfigured.add(sensor_id)
            continue

        violation_type = None

        if value < limits["min_value"]:
            violation_type = "below_minimum"
        elif value > limits["max_value"]:
            violation_type = "above_maximum"

        if violation_type is not None:
            violations.append({
                "sensor_id": sensor_id,
                "value": value,
                "min_value": limits["min_value"],
                "max_value": limits["max_value"],
                "source": limits["source"],
                "type": violation_type,
            })

    return {
        "violations": violations,
        "sensors_without_limits": sensors_without_limits,
    }
