"""Análise temporal: sensor travado e deriva lenta.

Diferente de Z-score e IQR, que tratam os valores como um conjunto,
aqui a ordem das medições importa: uma sequência longa de valores
idênticos sugere sensor travado, e uma tendência consistente de
subida ou descida sugere deriva (drift) do sensor ou do processo.
"""
import statistics


def _por_sensor(measurements):
    grupos = {}
    for m in measurements:
        grupos.setdefault(m["sensor_id"], []).append(m)
    for grupo in grupos.values():
        grupo.sort(key=lambda m: m["timestamp"])
    return grupos


def detect_stuck_sensors(measurements, min_run=5):
    """Sequências de ao menos min_run valores idênticos seguidos."""
    if min_run < 2:
        raise ValueError("A sequência mínima deve ser de ao menos 2.")
    achados = []
    for sensor_id, grupo in _por_sensor(measurements).items():
        inicio = 0
        for i in range(1, len(grupo) + 1):
            if i == len(grupo) or float(grupo[i]["value"]) != float(grupo[inicio]["value"]):
                tamanho = i - inicio
                if tamanho >= min_run:
                    achados.append({
                        "sensor_id": sensor_id,
                        "value": float(grupo[inicio]["value"]),
                        "run_length": tamanho,
                        "start_timestamp": grupo[inicio]["timestamp"],
                        "end_timestamp": grupo[i - 1]["timestamp"],
                    })
                inicio = i
    return achados


def detect_drift(measurements, min_points=8, min_total_change_std=2.0):
    """Deriva: tendência linear cuja variação total supera N desvios.

    Ajusta uma reta por mínimos quadrados sobre a ordem das medições.
    Sinaliza quando a variação estimada do início ao fim da série é
    maior que min_total_change_std desvios-padrão da própria série.
    """
    achados = []
    for sensor_id, grupo in _por_sensor(measurements).items():
        valores = [float(m["value"]) for m in grupo]
        n = len(valores)
        if n < min_points:
            continue
        desvio = statistics.pstdev(valores)
        if desvio == 0:
            continue
        media_x = (n - 1) / 2
        media_y = statistics.mean(valores)
        numerador = sum((i - media_x) * (v - media_y) for i, v in enumerate(valores))
        denominador = sum((i - media_x) ** 2 for i in range(n))
        inclinacao = numerador / denominador
        variacao_total = inclinacao * (n - 1)
        if abs(variacao_total) >= min_total_change_std * desvio:
            achados.append({
                "sensor_id": sensor_id,
                "direction": "up" if variacao_total > 0 else "down",
                "slope_per_measurement": inclinacao,
                "estimated_total_change": variacao_total,
                "std_dev": desvio,
                "measurement_count": n,
            })
    return achados
