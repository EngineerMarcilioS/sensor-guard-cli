import statistics
from sensor_guard_cli.statistics import calculate_statistics


def detect_anomalies(
    measurements: list[dict],
    threshold: float = 3.0
) -> list[dict]:
    """
    Identifica anomalias utilizando Z-score.

    Uma medição é considerada anômala quando
    o valor absoluto do Z-score é maior ou igual
    ao limite configurado.

    O desvio-padrão utilizado é populacional.
    """

    if threshold <= 0:
        raise ValueError("O limite deve ser maior que zero.")

    statistics = calculate_statistics(measurements)

    anomalies = []

    for measurement in measurements:
        sensor_id = measurement["sensor_id"]
        value = float(measurement["value"])

        sensor_stats = statistics[sensor_id]

        std_dev = sensor_stats["std_dev"]

        # Não existe Z-score quando não há variação.
        if std_dev == 0:
            continue

        z_score = (
            value - sensor_stats["mean"]
        ) / std_dev

        if abs(z_score) >= threshold:
            anomalies.append({
                "sensor_id": sensor_id,
                "value": value,
                "mean": sensor_stats["mean"],
                "std_dev": std_dev,
                "z_score": z_score
            })

    return anomalies

def detect_iqr_anomalies(measurements: list[dict], factor: float = 1.5) -> list[dict]:
    """Identifica anomalias utilizando o método IQR."""
    if factor <= 0:
        raise ValueError("O fator IQR deve ser maior que zero.")

    sensor_values = {}
    for measurement in measurements:
        sensor_id = measurement["sensor_id"]
        value = float(measurement["value"])
        sensor_values.setdefault(sensor_id, []).append(value)

    anomalies = []
    for sensor_id, values in sensor_values.items():
        if len(values) < 4:
            raise ValueError(f"O sensor {sensor_id} precisa de pelo menos 4 medições.")

        q1, _, q3 = statistics.quantiles(values, n=4, method="inclusive")
        iqr = q3 - q1
        lower_bound = q1 - factor * iqr
        upper_bound = q3 + factor * iqr

        for value in values:
            if value < lower_bound or value > upper_bound:
                anomalies.append({
                    "sensor_id": sensor_id,
                    "value": value,
                    "q1": q1,
                    "q3": q3,
                    "iqr": iqr,
                    "lower_bound": lower_bound,
                    "upper_bound": upper_bound
                })

    return anomalies
