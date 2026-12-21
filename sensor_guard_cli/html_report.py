"""Relatório visual HTML com gráficos SVG embutidos.

Camada de leitura humana sobre a mesma análise do relatório JSON:
o JSON continua sendo o contrato de dados para máquinas, este HTML
é o resumo visual de uma rodada, em arquivo único, sem dependências
(só um JavaScript mínimo inline para o botão claro/escuro dos gráficos).
Não é dashboard: é documento fechado da análise.
"""
import html
import statistics
from pathlib import Path

CORES_SENSOR = ["#2563eb", "#9333ea", "#0891b2", "#db2777", "#65a30d", "#ea580c"]
ESQ, DIR, TOPO, BASE = 70, 20, 26, 44


def _esc(texto):
    return html.escape(str(texto))


def _escala(valores, altura):
    minimo, maximo = min(valores), max(valores)
    if minimo == maximo:
        minimo -= 1
        maximo += 1
    faixa = maximo - minimo
    minimo -= faixa * 0.08
    maximo += faixa * 0.08

    def y(v):
        return TOPO + (maximo - v) / (maximo - minimo) * (altura - TOPO - BASE)

    return y, minimo, maximo


def _eixos(largura, altura, y, minimo, maximo, rotulo_y, rotulos_x):
    partes = [
        f'<line x1="{ESQ}" x2="{ESQ}" y1="{TOPO}" y2="{altura - BASE}" stroke="#999"/>',
        f'<line x1="{ESQ}" x2="{largura - DIR}" y1="{altura - BASE}" '
        f'y2="{altura - BASE}" stroke="#999"/>',
        f'<text x="14" y="{altura / 2}" font-size="11" fill="#666" '
        f'transform="rotate(-90 14 {altura / 2})" text-anchor="middle">{_esc(rotulo_y)}</text>',
    ]
    for fracao in (0, 0.5, 1):
        valor = minimo + fracao * (maximo - minimo)
        partes.append(
            f'<text x="{ESQ - 6}" y="{y(valor) + 4:.1f}" font-size="10" '
            f'fill="#666" text-anchor="end">{valor:.1f}</text>')
    n = len(rotulos_x)
    for i, rotulo in enumerate(rotulos_x):
        x = ESQ if n == 1 else ESQ + i * (largura - ESQ - DIR) / (n - 1)
        ancora = "start" if i == 0 else ("end" if i == n - 1 else "middle")
        partes.append(
            f'<text x="{x:.1f}" y="{altura - BASE + 16}" font-size="10" '
            f'fill="#666" text-anchor="{ancora}">{_esc(rotulo)}</text>')
    return "".join(partes)


def _rotulos_tempo(medicoes):
    if not medicoes:
        return []
    idx = sorted({0, len(medicoes) // 2, len(medicoes) - 1})
    return [str(medicoes[i]["timestamp"])[5:16] for i in idx]


def _carta_controle(sensor_id, medicoes, carta, fora_ts, cor):
    largura, altura = 720, 260
    valores = [float(m["value"]) for m in medicoes]
    y, minimo, maximo = _escala(
        valores + [carta["upper_control_limit"], carta["lower_control_limit"]], altura)
    passo = (largura - ESQ - DIR) / max(len(valores) - 1, 1)
    pontos = " ".join(f"{ESQ + i * passo:.1f},{y(v):.1f}" for i, v in enumerate(valores))
    circulos = "".join(
        f'<circle cx="{ESQ + i * passo:.1f}" cy="{y(v):.1f}" r="4" '
        f'fill="{"#d33" if medicoes[i]["timestamp"] in fora_ts else cor}"/>'
        for i, v in enumerate(valores))
    linhas = ""
    for valor, rotulo, cor_linha in [
            (carta["upper_control_limit"], "LSC", "#d33"),
            (carta["mean"], "Média", "#16a34a"),
            (carta["lower_control_limit"], "LIC", "#d33")]:
        linhas += (f'<line x1="{ESQ}" x2="{largura - DIR}" y1="{y(valor):.1f}" '
                   f'y2="{y(valor):.1f}" stroke="{cor_linha}" stroke-dasharray="5 4"/>'
                   f'<text x="{ESQ + 4}" y="{y(valor) - 4:.1f}" font-size="11" '
                   f'fill="{cor_linha}">{rotulo} {valor:.2f}</text>')
    return (f'<h3>Carta de controle — {_esc(sensor_id)}</h3>'
            f'<svg viewBox="0 0 {largura} {altura}" role="img">'
            f'{_eixos(largura, altura, y, minimo, maximo, "Valor medido", _rotulos_tempo(medicoes))}'
            f'{linhas}<polyline points="{pontos}" fill="none" stroke="{cor}" stroke-width="2"/>'
            f'{circulos}</svg>'
            f'<p class="nota">Pontos vermelhos fora dos limites de Shewhart indicam causa '
            f'especial de variação. Horizontal: tempo.</p>')


def _serie_temporal(sensor_id, medicoes, anomalias_valores, deriva, cor):
    largura, altura = 720, 220
    valores = [float(m["value"]) for m in medicoes]
    y, minimo, maximo = _escala(valores, altura)
    passo = (largura - ESQ - DIR) / max(len(valores) - 1, 1)
    pontos = " ".join(f"{ESQ + i * passo:.1f},{y(v):.1f}" for i, v in enumerate(valores))
    marcas = "".join(
        f'<circle cx="{ESQ + i * passo:.1f}" cy="{y(v):.1f}" r="8" fill="none" '
        f'stroke="#d33" stroke-width="2"/>'
        for i, v in enumerate(valores) if v in anomalias_valores)
    reta = ""
    if deriva:
        v0 = valores[0]
        v1 = v0 + deriva["estimated_total_change"]
        reta = (f'<line x1="{ESQ}" x2="{ESQ + (len(valores) - 1) * passo:.1f}" '
                f'y1="{y(v0):.1f}" y2="{y(v1):.1f}" stroke="#f59e0b" '
                f'stroke-width="2" stroke-dasharray="6 3"/>'
                f'<text x="{ESQ + 4}" y="{TOPO - 6}" font-size="11" fill="#b45309">'
                f'deriva estimada {deriva["estimated_total_change"]:+.2f}</text>')
    return (f'<h3>Série temporal — {_esc(sensor_id)}</h3>'
            f'<svg viewBox="0 0 {largura} {altura}" role="img">'
            f'{_eixos(largura, altura, y, minimo, maximo, "Valor medido", _rotulos_tempo(medicoes))}'
            f'<polyline points="{pontos}" fill="none" stroke="{cor}" stroke-width="2"/>'
            f'{reta}{marcas}</svg>'
            f'<p class="nota">Horizontal: tempo (mês-dia hora). Círculos vermelhos: anomalias. '
            f'Linha laranja tracejada: deriva.</p>')


def _histograma(sensor_id, medicoes, limites, cor):
    valores = [float(m["value"]) for m in medicoes]
    faixas = 8
    minimo, maximo = min(valores), max(valores)
    if minimo == maximo:
        maximo = minimo + 1
    largura_faixa = (maximo - minimo) / faixas
    contagens = [0] * faixas
    for v in valores:
        contagens[min(int((v - minimo) / largura_faixa), faixas - 1)] += 1
    largura, altura = 720, 240
    topo = max(contagens) or 1
    bw = (largura - ESQ - DIR) / faixas
    barras = ""
    for i, c in enumerate(contagens):
        h = c / topo * (altura - TOPO - BASE - 34)
        barras += (f'<rect x="{ESQ + i * bw + 2:.1f}" y="{altura - BASE - h:.1f}" '
                   f'width="{bw - 4:.1f}" height="{h:.1f}" fill="{cor}"/>'
                   f'<text x="{ESQ + i * bw + bw / 2:.1f}" y="{altura - BASE - h - 4:.1f}" '
                   f'font-size="11" text-anchor="middle">{c}</text>'
                   f'<text x="{ESQ + i * bw + bw / 2:.1f}" y="{altura - BASE + 16}" '
                   f'font-size="10" fill="#666" text-anchor="middle">'
                   f'{minimo + i * largura_faixa:.1f}</text>')
    media = statistics.mean(valores)
    x_media = ESQ + (media - minimo) / (maximo - minimo) * (largura - ESQ - DIR)
    marcas = (f'<line x1="{x_media:.1f}" x2="{x_media:.1f}" y1="{TOPO + 20}" '
              f'y2="{altura - BASE}" stroke="#16a34a" stroke-width="2"/>')
    legenda = [(f"média {media:.2f}", "#16a34a", False)]
    if limites:
        for valor, rotulo in [(limites[0], "mín op."), (limites[1], "máx op.")]:
            if minimo <= valor <= maximo:
                x = ESQ + (valor - minimo) / (maximo - minimo) * (largura - ESQ - DIR)
                marcas += (f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{TOPO + 20}" '
                           f'y2="{altura - BASE}" stroke="#d33" stroke-dasharray="5 4"/>')
                legenda.append((f"{rotulo} {valor:.1f}", "#d33", True))
    eixos = (f'<line x1="{ESQ}" x2="{ESQ}" y1="{TOPO}" y2="{altura - BASE}" stroke="#999"/>'
             f'<line x1="{ESQ}" x2="{largura - DIR}" y1="{altura - BASE}" '
             f'y2="{altura - BASE}" stroke="#999"/>'
             f'<text x="14" y="{altura / 2}" font-size="11" fill="#666" '
             f'transform="rotate(-90 14 {altura / 2})" text-anchor="middle">Frequência</text>'
             f'<text x="{(largura + ESQ) / 2}" y="{altura - 6}" font-size="11" fill="#666" '
             f'text-anchor="middle">Faixa de valores medidos</text>')
    largura_legenda = sum(34 + len(texto) * 7 for texto, _, _ in legenda)
    x_leg = (largura - largura_legenda) / 2
    itens_legenda = ""
    for texto, cor_leg, tracejado in legenda:
        dash = ' stroke-dasharray="5 4"' if tracejado else ""
        itens_legenda += (
            f'<line x1="{x_leg:.0f}" x2="{x_leg + 22:.0f}" y1="{TOPO - 8}" y2="{TOPO - 8}" '
            f'stroke="{cor_leg}" stroke-width="3"{dash}/>'
            f'<text x="{x_leg + 28:.0f}" y="{TOPO - 4}" font-size="12">{texto}</text>')
        x_leg += 34 + len(texto) * 7
    return (f'<h3>Histograma — {_esc(sensor_id)}</h3>'
            f'<svg viewBox="0 0 {largura} {altura}" role="img">{eixos}{barras}{marcas}'
            f'{itens_legenda}</svg>'
            f'<p class="nota">Barras: quantas medições em cada faixa. Verde: média. '
            f'Vermelho tracejado: limites operacionais.</p>')


def _pareto(contagens, cor_sensor=None):
    cores = cor_sensor or {}
    itens = sorted([(k, v) for k, v in contagens.items() if v > 0], key=lambda kv: -kv[1])
    if not itens:
        return "<h3>Pareto de ocorrências por sensor</h3><p>Nenhuma ocorrência detectada.</p>"
    total = sum(v for _, v in itens)
    largura, altura = 720, 260
    topo = itens[0][1]
    bw = (largura - ESQ - DIR) / len(itens)
    barras, acumulado, pontos_curva = "", 0, []
    for i, (rotulo, c) in enumerate(itens):
        h = c / topo * (altura - TOPO - BASE - 34)
        x_centro = ESQ + i * bw + bw / 2
        acumulado += c
        pct = acumulado / total * 100
        y_curva = TOPO + (100 - pct) / 100 * (altura - TOPO - BASE)
        pontos_curva.append(f"{x_centro:.1f},{y_curva:.1f}")
        barras += (f'<rect x="{ESQ + i * bw + 4:.1f}" y="{altura - BASE - h:.1f}" '
                   f'width="{bw - 8:.1f}" height="{h:.1f}" fill="{cores.get(rotulo, "#2563eb")}"/>'
                   f'<text x="{x_centro:.1f}" y="{altura - BASE - h - 4:.1f}" font-size="12" '
                   f'text-anchor="middle">{c} ({c / total * 100:.0f}%)</text>'
                   f'<text x="{x_centro:.1f}" y="{altura - BASE + 16}" font-size="10" '
                   f'text-anchor="middle">{_esc(rotulo)}</text>'
                   f'<circle cx="{x_centro:.1f}" cy="{y_curva:.1f}" r="4" fill="#111"/>'
                   f'<text x="{x_centro:.1f}" y="{y_curva - 8:.1f}" font-size="11" '
                   f'text-anchor="middle">{pct:.0f}%</text>')
    curva = (f'<polyline points="{" ".join(pontos_curva)}" fill="none" '
             f'stroke="#111" stroke-width="2"/>')
    eixos = (f'<line x1="{ESQ}" x2="{ESQ}" y1="{TOPO}" y2="{altura - BASE}" stroke="#999"/>'
             f'<line x1="{ESQ}" x2="{largura - DIR}" y1="{altura - BASE}" '
             f'y2="{altura - BASE}" stroke="#999"/>'
             f'<text x="14" y="{altura / 2}" font-size="11" fill="#666" '
             f'transform="rotate(-90 14 {altura / 2})" text-anchor="middle">Ocorrências</text>')
    return (f'<h3>Pareto de ocorrências por sensor</h3>'
            f'<svg viewBox="0 0 {largura} {altura}" role="img">{eixos}{barras}{curva}</svg>'
            f'<p class="nota">Colunas: ocorrências por sensor. Linha: % acumulado.</p>')


def generate_html_report(report, measurements, output_path="reports/report.html",
                         operational_limits=None):
    """Gera o resumo visual HTML a partir do relatório e das medições válidas."""
    resumo = report["summary"]
    por_sensor = {}
    for m in measurements:
        por_sensor.setdefault(m["sensor_id"], []).append(m)
    for grupo in por_sensor.values():
        grupo.sort(key=lambda m: m["timestamp"])
    sensores = sorted(por_sensor)
    cor_sensor = {s: CORES_SENSOR[i % len(CORES_SENSOR)] for i, s in enumerate(sensores)}

    deriva_por_sensor = {d["sensor_id"]: d for d in report.get("drift", [])}
    travados = {s["sensor_id"] for s in report.get("stuck_sensors", [])}
    violacoes = {}
    for v in report.get("operational_violations", []):
        violacoes[v["sensor_id"]] = violacoes.get(v["sensor_id"], 0) + 1

    indicadores = [
        ("Medições válidas", resumo["valid_measurements"],
         "Leituras aproveitadas na análise, depois de remover linhas inválidas e duplicadas."),
        ("Anomalias Z-score", resumo["anomalies_detected"],
         "Valores muito afastados da média do sensor, possíveis erros de leitura."),
        ("Anomalias IQR", resumo["iqr_anomalies_detected"],
         "Valores fora da faixa típica central das medições do sensor."),
        ("Violações operacionais", resumo["operational_violations_detected"],
         "Medições fora dos limites de engenharia definidos para o sensor."),
        ("Deriva detectada", resumo.get("drift_detected", 0),
         "Sensores escorregando lentamente ao longo do tempo, calibração ou processo."),
        ("Fora de controle", resumo.get("out_of_control_points", 0),
         "Pontos fora dos limites de Shewhart: o processo saiu do comportamento habitual."),
    ]
    cartoes = "".join(
        f'<div class="linha"><div class="card"><div class="num">{valor}</div>'
        f'<div class="rotulo">{rotulo}</div></div><p class="explica">{explica}</p></div>'
        for rotulo, valor, explica in indicadores)

    semaforo = ""
    for sensor_id in sensores:
        carta = report.get("control_charts", {}).get(sensor_id, {})
        fora = len(carta.get("out_of_control", []))
        if fora or violacoes.get(sensor_id):
            cor, estado = "#d33", "Atenção: fora de controle ou violação operacional"
        elif sensor_id in deriva_por_sensor or sensor_id in travados:
            cor, estado = "#f59e0b", "Observar: deriva ou sensor travado"
        else:
            cor, estado = "#16a34a", "Sob controle"
        semaforo += (
            f'<tr><td><span class="dot" style="background:{cor_sensor[sensor_id]}"></span>'
            f'{_esc(sensor_id)}</td>'
            f'<td style="color:{cor};font-weight:600">{estado}</td>'
            f'<td>{fora}</td><td>{violacoes.get(sensor_id, 0)}</td></tr>')

    anomalias_valores = {}
    for a in report.get("anomalies", []):
        anomalias_valores.setdefault(a["sensor_id"], set()).add(a["value"])

    graficos = ""
    for sensor_id in sensores:
        medicoes = por_sensor[sensor_id]
        cor = cor_sensor[sensor_id]
        carta = report.get("control_charts", {}).get(sensor_id)
        if carta:
            fora_ts = {p["timestamp"] for p in carta["out_of_control"]}
            graficos += _carta_controle(sensor_id, medicoes, carta, fora_ts, cor)
        graficos += _serie_temporal(sensor_id, medicoes,
                                     anomalias_valores.get(sensor_id, set()),
                                     deriva_por_sensor.get(sensor_id), cor)
        limites = None
        if operational_limits and sensor_id in operational_limits:
            lim = operational_limits[sensor_id]
            limites = (lim["min_value"], lim["max_value"])
        graficos += _histograma(sensor_id, medicoes, limites, cor)

    ocorrencias_sensor = {sensor_id: 0 for sensor_id in sensores}
    for a in report.get("anomalies", []) + report.get("iqr_anomalies", []):
        ocorrencias_sensor[a["sensor_id"]] = ocorrencias_sensor.get(a["sensor_id"], 0) + 1
    for sensor_id, qtd in violacoes.items():
        ocorrencias_sensor[sensor_id] = ocorrencias_sensor.get(sensor_id, 0) + qtd
    for sensor_id in sensores:
        carta = report.get("control_charts", {}).get(sensor_id, {})
        ocorrencias_sensor[sensor_id] += len(carta.get("out_of_control", []))
        if sensor_id in deriva_por_sensor:
            ocorrencias_sensor[sensor_id] += 1
        if sensor_id in travados:
            ocorrencias_sensor[sensor_id] += 1
    pareto = _pareto(ocorrencias_sensor, cor_sensor)

    linhas = ""
    for a in report.get("anomalies", []):
        linhas += (f'<tr><td>Z-score</td><td>{_esc(a["sensor_id"])}</td>'
                   f'<td>{a["value"]}</td><td>z = {a["z_score"]:.2f}, média {a["mean"]:.2f}</td></tr>')
    for a in report.get("iqr_anomalies", []):
        linhas += (f'<tr><td>IQR</td><td>{_esc(a["sensor_id"])}</td>'
                   f'<td>{a["value"]}</td>'
                   f'<td>faixa típica {a["lower_bound"]:.2f} a {a["upper_bound"]:.2f}</td></tr>')
    for v in report.get("operational_violations", []):
        linhas += (f'<tr><td>Violação operacional</td><td>{_esc(v["sensor_id"])}</td>'
                   f'<td>{v.get("value", "")}</td><td>{_esc(v.get("timestamp", ""))}</td></tr>')
    tabela = (f'<h3>Ocorrências</h3><table><tr><th>Tipo</th><th>Sensor</th><th>Valor</th>'
              f'<th>Detalhe</th></tr>{linhas}</table>') if linhas else ""

    pagina = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>sensor-guard-cli — resumo visual</title>
<style>
body{{font-family:-apple-system,Segoe UI,Roboto,sans-serif;margin:20px;line-height:1.45;color:#111;background:#fff;max-width:820px}}
.linha{{display:flex;align-items:flex-start;gap:16px;margin:18px 0}}
.card{{border:1px solid #ddd;border-radius:14px;box-shadow:0 2px 8px rgba(0,0,0,.08);padding:12px;width:150px;flex:none;text-align:center}}
.num{{font-size:20px;font-weight:700}}
.rotulo{{font-size:12px}}
.explica{{margin:0;font-size:14px;line-height:1.5;color:#444}}
.nota{{font-size:12px;color:#555;margin:4px 0 18px}}
svg{{width:100%;height:auto;border:1px solid #333;border-radius:12px;background:#16181d;color:#eee;box-shadow:0 2px 10px rgba(0,0,0,.18)}}
#tema:checked ~ svg, #tema:checked ~ * svg{{background:#fff;color:#111;border-color:#e5e7eb}}
svg text{{fill:#eee}}
#tema:checked ~ svg, #tema:checked ~ * svg text{{fill:#111}}
svg polyline[stroke="#111"]{{stroke:#eee}}
#tema:checked ~ svg, #tema:checked ~ * svg polyline[stroke="#111"]{{stroke:#111}}
svg circle[fill="#111"]{{fill:#eee}}
#tema:checked ~ svg, #tema:checked ~ * svg circle[fill="#111"]{{fill:#111}}
#tema{{display:none}}
label.tema{{display:inline-block;border:1px solid #888;border-radius:999px;padding:8px 16px;font-size:14px;cursor:pointer}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ddd;padding:6px 8px;text-align:left}}
.dot{{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:8px}}
@media (prefers-color-scheme:dark){{body{{background:#111;color:#eee}}.card{{border-color:#444}}.explica,.nota{{color:#bbb}}td,th{{border-color:#444}}svg{{border-color:#333}}}}
</style></head><body>
<h1>sensor-guard-cli — resumo visual</h1>
<input type="checkbox" id="tema"><p><label class="tema" for="tema">Gráficos: escuro / claro</label></p>
<p>Industrial sensor data-quality pipeline CLI. Resumo de uma rodada de análise; o relatório JSON continua sendo o contrato de dados.</p>
{cartoes}
<h2>Sensores</h2>
<table><tr><th>Sensor</th><th>Estado</th><th>Fora de controle</th><th>Violações</th></tr>{semaforo}</table>
{pareto}
{graficos}
{tabela}
</body></html>"""

    destino = Path(output_path)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(pagina, encoding="utf-8")
    return str(destino)
