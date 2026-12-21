
from collections import defaultdict
from statistics import mean, median, pstdev


def calculate_statistics(measurements: list[dict]) -> dict:
    """
    Calcula indicadores estatísticos para cada sensor.

    Recebe medições previamente validadas pelo quality.py.

    Retorna:
    - count: quantidade de medições
    - mean: média
    - median: mediana
    - std_dev: desvio-padrão populacional
    - min: menor valor
    - max: maior valor
    """

    sensor_values = defaultdict(list)

    for measurement in measurements:
        sensor_id = measurement["sensor_id"]
        value = float(measurement["value"])

        sensor_values[sensor_id].append(value)

    results = {}

    for sensor_id, values in sensor_values.items():
        results[sensor_id] = {
            "count": len(values),
            "mean": mean(values),
            "median": median(values),
            "std_dev": pstdev(values),
            "min": min(values),
            "max": max(values)
        }

    return results
