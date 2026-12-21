# Changelog

## 1.1.0
- Resumo visual HTML opcional com `--html`: cartões de indicadores,
  semáforo por sensor, Pareto de ocorrências, carta de controle,
  série temporal e histograma em SVG embutido, arquivo único e
  zero dependências. O JSON continua sendo o contrato de dados.

## 1.0.0
- Projeto renomeado de DataPulse para sensor-guard-cli, pacote interno `sensor_guard_cli`.
- Documentação completa: formato de entrada, decisões estatísticas,
  limitações assumidas e roadmap priorizado.
- Análise temporal: sensor travado e deriva lenta.
- Carta de controle de Shewhart por sensor no relatório.
- Licença MIT, versão declarada e empacotamento com pyproject.toml.

## Anterior
- Ingestão CSV, qualidade de dados, estatísticas descritivas,
  anomalias por Z-score e IQR, limites operacionais por sensor,
  relatório JSON, CLI e 54 testes automatizados.
