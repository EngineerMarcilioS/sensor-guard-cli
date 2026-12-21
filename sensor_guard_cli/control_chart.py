"""Carta de controle de Shewhart por sensor.

Média e limites de controle a 3 desvios-padrão populacionais.
Pontos fora dos limites indicam causa especial de variação,
na tradição de Shewhart e Deming: o processo saiu do comportamento
habitual e merece investigação, não ajuste automático.
"""
import statistics


def control_chart(measurements, sigmas=3.0):
    """Resumo da carta de controle e pontos fora de controle por sensor."""
    if sigmas <= 0:
        raise ValueError("O número de desvios deve ser maior que zero.")
    grupos = {}
    for m in measurements:
        grupos.setdefault(m["sensor_id"], []).append(m)
    resultado = {}
    for sensor_id, grupo in grupos.items():
        grupo = sorted(grupo, key=lambda m: m["timestamp"])
        valores = [float(m["value"]) for m in grupo]
        media = statistics.mean(valores)
        desvio = statistics.pstdev(valores) if len(valores) > 1 else 0.0
        lsc = media + sigmas * desvio
        lic = media - sigmas * desvio
        fora = [
            {"timestamp": m["timestamp"], "value": float(m["value"])}
            for m in grupo
            if desvio > 0 and (float(m["value"]) > lsc or float(m["value"]) < lic)
        ]
        resultado[sensor_id] = {
            "mean": media,
            "std_dev": desvio,
            "upper_control_limit": lsc,
            "lower_control_limit": lic,
            "measurement_count": len(valores),
            "out_of_control": fora,
        }
    return resultado
