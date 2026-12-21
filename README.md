# sensor-guard-cli

**Industrial sensor data-quality pipeline, as a CLI.**

**Data Quality & Anomaly Detection for Industrial Sensor Data**

sensor-guard-cli is a lightweight Python application for analyzing industrial sensor measurements, evaluating data quality, checking configured operational limits, calculating statistical indicators, and identifying potential anomalies using Z-score and Interquartile Range (IQR) methods.

## Features

- CSV ingestion of sensor measurements.
- Data-quality checks for missing fields, invalid and non-finite values, and duplicate records.
- Descriptive statistics: count, mean, median, population standard deviation, minimum, and maximum.
- Z-score anomaly detection.
- IQR anomaly detection, with configurable multiplier.
- Per-sensor operational-limit validation using direct bounds or engineering reference values and tolerances.
- Per-sensor handling of insufficient sample sizes for IQR analysis.
- Structured JSON reports.
- Configurable command-line interface.
- Temporal analysis: stuck-sensor runs and slow drift detection.
- Shewhart control chart per sensor, with out-of-control points.
- Optional visual HTML summary (`--html`): KPI cards, per-sensor status,
  occurrence Pareto by sensor, Shewhart control chart, time series and
  histogram as embedded SVG, in a single dependency-free file, with
  dark charts by default and a light/dark toggle.
- Automated unit and integration tests using `unittest`.

## Project structure

```text
sensor-guard-cli/
|-- sensor_guard_cli/
|   |-- __init__.py
|   |-- __main__.py
|   |-- main.py
|   |-- loader.py
|   |-- quality.py
|   |-- statistics.py
|   |-- anomalies.py
|   |-- operational_limits.py
|   |-- temporal.py
|   |-- control_chart.py
|   |-- html_report.py
|   `-- reporter.py
|-- data/
|   |-- .gitkeep
|   |-- sensors.csv
|   `-- sensor_limits.csv
|-- tests/
|   |-- .gitkeep
|   |-- test_quality.py
|   |-- test_statistics.py
|   |-- test_anomalies.py
|   |-- test_reporter.py
|   |-- test_main.py
|   |-- test_cli.py
|   |-- test_loader.py
|   |-- test_operational_limits.py
|   |-- test_temporal.py
|   |-- test_control_chart.py
|   |-- test_html_report.py
|   |-- test_missing.csv
|   `-- test_invalid.csv
|-- reports/
|   `-- .gitkeep
|-- README.md
|-- LICENSE
|-- CHANGELOG.md
|-- pyproject.toml
`-- .gitignore
```

## Module responsibilities

| Module | Responsibility |
|---|---|
| `loader.py` | Loads records from CSV files. |
| `quality.py` | Validates records and identifies quality issues. |
| `statistics.py` | Calculates descriptive statistics per sensor. |
| `anomalies.py` | Detects potential anomalies using Z-score and IQR. |
| `operational_limits.py` | Loads per-sensor operational limits and detects limit violations. |
| `temporal.py` | Detects stuck sensors and slow drift over time. |
| `control_chart.py` | Shewhart control limits and out-of-control points per sensor. |
| `reporter.py` | Writes results in JSON format. |
| `html_report.py` | Generates the optional visual HTML summary with embedded SVG charts. |
| `main.py` | Coordinates the analysis pipeline. |
| `__main__.py` | Exposes the command-line interface. |

## Requirements

- Python 3.10 or newer.
- No third-party dependencies; only the Python standard library is required.

## Input format

The input CSV must contain these columns:

| Column | Description | Example |
|---|---|---|
| `timestamp` | Measurement timestamp, kept as text. It is checked for presence and used in duplicate detection; measurement order feeds the temporal analysis (stuck-sensor and drift detection) and the control chart. | `2026-11-08 08:00:00` |
| `sensor_id` | Sensor identifier. Measurements are grouped by this value, so one identifier must always mean the same sensor and engineering unit. | `TEMP01` |
| `value` | Numeric measurement value. | `25.0` |

Example:

```csv
timestamp,sensor_id,value
2026-11-08 08:00:00,TEMP01,25.0
2026-11-08 08:01:00,TEMP01,25.1
2026-11-08 08:02:00,TEMP01,25.2
```

Rows with a missing timestamp, sensor identifier or value, a non-numeric or non-finite value (`NaN`, infinity), or an exact duplicate of an earlier `(timestamp, sensor_id, value)` record are reported as quality issues and excluded from the analysis. The pipeline continues with the valid measurements.

## Getting started

Run the application from the project root with the default settings:

```bash
python -m sensor_guard_cli
```

Default configuration:

- Input: `data/sensors.csv`
- Output: `reports/report.json`
- Z-score threshold: `3.0`
- IQR factor: `1.5`

## Command-line options

| Option | Description | Default |
|---|---|---|
| `--input` | Input CSV path. | `data/sensors.csv` |
| `--output` | JSON report path. | `reports/report.json` |
| `--threshold` | Z-score anomaly detection threshold. | `3.0` |
| `--iqr-factor` | IQR multiplier used to define anomaly bounds. | `1.5` |
| `--limits` | CSV file containing per-sensor operational limits. | Disabled |
| `--html [path]` | Also generate the visual HTML summary. | Disabled; `reports/report.html` when given without a path |

Example with custom anomaly-detection parameters:

```bash
python -m sensor_guard_cli --input data/sensors.csv --output reports/report.json --threshold 2.0 --iqr-factor 1.5
```

## Running tests

Run all tests from the project root:

```bash
python -m unittest discover -s tests -v
```

The current test suite contains 62 tests covering data quality, descriptive statistics, Z-score and IQR detection, operational limits, temporal analysis, Shewhart control charts, report generation, and pipeline and CLI integration.

## Z-score interpretation

The Z-score measures the distance from the mean in standard-deviation units:

```text
z = (x - mean) / standard_deviation
```

A measurement is flagged when its absolute Z-score is greater than or equal to the configured threshold.

**Important:** a statistical anomaly does not prove that a sensor is defective. Results depend on the data distribution and sample size. In small datasets, an extreme value can influence the mean and standard deviation, making it harder to detect.

## IQR interpretation

The Interquartile Range (IQR) measures the spread of the middle 50% of the data:

```text
IQR = Q3 - Q1
lower_bound = Q1 - (factor * IQR)
upper_bound = Q3 + (factor * IQR)
```

A measurement is flagged when its value is strictly below the lower bound or strictly above the upper bound. The default factor is `1.5` and can be changed with `--iqr-factor`.

IQR analysis requires at least four valid measurements per sensor. Sensors with fewer measurements are skipped and listed in the report; this does not interrupt the pipeline.

Unlike Z-score, IQR uses quartiles and is generally less sensitive to extreme values when defining its bounds. Both methods are complementary. A statistical anomaly does not necessarily indicate a defective sensor.

## Statistical decisions

- **Population standard deviation** (`statistics.pstdev`) is used for the descriptive statistics and the Z-score: the input file is treated as the complete set of measurements under analysis, not as a sample used to estimate a larger population. If a file is a sample of a continuing process, this choice should be revisited.
- **Quartiles** are calculated with the Python standard library `statistics.quantiles(..., n=4, method="inclusive")`. The convention matters in small samples: different quartile methods produce different Q1/Q3 values and therefore different IQR bounds.
- A sensor whose measurements are all identical has a standard deviation of zero. There is no Z-score in that case, so the sensor is skipped by the Z-score detection instead of dividing by zero.

## Demonstration dataset and observed results

The included `data/sensors.csv` file contains 25 valid measurements from two sensors:

- `TEMP01`: 15 measurements, including one reading above the upper operational limit (`45.0`) and three readings below the lower operational limit (`23.5`, `23.8`, and `23.9`).
- `TEMP02`: 10 measurements within its configured operational range.

Running the application with the default statistical parameters and operational limits enabled produces the following results:

| Metric | Result |
|---|---:|
| Total measurements | 25 |
| Valid measurements | 25 |
| Invalid measurements | 0 |
| Z-score anomalies | 1 |
| IQR anomalies | 4 |
| Sensors skipped by IQR | 0 |
| Operational violations | 4 |
| Sensors without operational limits | 0 |
| Stuck sensors detected | 0 |
| Drift detected | 1 |
| Out-of-control points | 1 |

The operational-limit configuration demonstrates both supported methods:

- **TEMP01:** direct limits from `24.0` to `26.0`.
- **TEMP02:** calculated limits from reference value `31.3` and symmetric tolerances of `0.8`, resulting in bounds from `30.5` to `32.1`.

The four operational violations belong to `TEMP01`: one reading above the upper limit and three below the lower limit. Z-score and IQR remain independent statistical methods and may identify different measurements from the operational-limit validation.

These are observed results for the included demonstration data and configuration; different datasets or limits can produce different results.

## Operational limits

Operational limits are engineering-defined lower and upper bounds for each sensor. They are evaluated independently from data-quality checks and statistical anomaly detection (Z-score and IQR).

To enable this analysis, provide a configuration CSV with the `--limits` option. Without this option, operational-limit validation remains disabled.

The configuration file uses these columns:

| Column | Description |
|---|---|
| `sensor_id` | Sensor identifier. |
| `min_value` | Direct lower operational limit. |
| `max_value` | Direct upper operational limit. |
| `reference_value` | Engineering reference or nominal value. |
| `lower_tolerance` | Absolute tolerance below the reference value. |
| `upper_tolerance` | Absolute tolerance above the reference value. |

Two configuration methods are supported:

1. **Direct limits:** configure both `min_value` and `max_value`. When both are present, they take priority over reference and tolerance fields.
2. **Calculated limits:** when direct limits are not configured, provide `reference_value`, `lower_tolerance`, and `upper_tolerance`. Tolerances are absolute deviations in the engineering unit, not percentages:

```text
minimum = reference_value - lower_tolerance
maximum = reference_value + upper_tolerance
```

For example, a reference value of `30 °C`, lower tolerance of `12 °C`, and upper tolerance of `9 °C` produce limits from `18 °C` to `39 °C`.

Both limits are inclusive: a measurement exactly at either boundary is within the configured range. Values below the minimum or above the maximum are reported as operational violations. Sensors without a configuration entry are listed separately and do not interrupt the pipeline.

Only measurements that pass data-quality validation are checked against operational limits. The responsible engineering team must define and approve the limits; sensor-guard-cli reports violations against the supplied configuration and does not certify that those limits are safe or appropriate.

Run the analysis with operational limits enabled:

```bash
python -m sensor_guard_cli --limits data/sensor_limits.csv
```

Add `--html` to also generate the visual summary at `reports/report.html` (or `--html path/to/file.html`):

```bash
python -m sensor_guard_cli --limits data/sensor_limits.csv --html
```

## JSON report

The generated JSON report contains:

- `summary`: measurement totals, valid and invalid counts, detected anomalies, and skipped IQR sensors.
- `statistics`: descriptive statistics grouped by sensor.
- `anomalies`: anomalies detected by Z-score.
- `iqr_anomalies`: anomalies detected by IQR, including quartiles and calculated bounds.
- `iqr_skipped_sensors`: sensors with insufficient measurements for IQR analysis.
- `quality_issues`: data-quality problems identified during validation.
- `operational_violations`: valid measurements outside their configured operational limits.
- `sensors_without_operational_limits`: sensors without a configured limit entry.
- `stuck_sensors`: runs of 5 or more identical consecutive values.
- `drift`: sensors with a slow linear trend over time.
- `control_charts`: Shewhart mean, control limits and out-of-control points per sensor.

### Example report (excerpt)

Real excerpt from the report generated with the demonstration data and operational limits enabled (`python -m sensor_guard_cli --limits data/sensor_limits.csv`):

```json
{
    "summary": {
        "total_measurements": 25,
        "valid_measurements": 25,
        "invalid_measurements": 0,
        "anomalies_detected": 1,
        "iqr_anomalies_detected": 4,
        "iqr_sensors_skipped": 0,
        "operational_violations_detected": 4,
        "operational_sensors_without_limits": 0,
        "stuck_sensors_detected": 0,
        "drift_detected": 1,
        "out_of_control_points": 1
    },
    "anomalies": [
        {
            "sensor_id": "TEMP01",
            "value": 45.0,
            "mean": 26.14666666666667,
            "std_dev": 5.068447055613342,
            "z_score": 3.719745540688469
        }
    ]
}
```

## Design principles

- Separation of responsibilities through focused modules.
- Data-quality checks before statistical analysis.
- Reproducible behavior supported by automated tests.
- Standard-library implementation.
- Explicit command-line configuration.

## Project status

The current version includes CSV ingestion, data-quality analysis, descriptive statistics, Z-score and IQR anomaly detection, per-sensor operational-limit validation, temporal analysis (stuck sensors and drift), Shewhart control charts, JSON reporting, an optional visual HTML summary, a CLI, and automated tests.

## Error handling

- Missing input or limits file: the CLI prints a clean error message (no traceback) and exits with code `1`.
- Empty CSV file, or a row with more columns than the header: the CLI prints the error, including the line number for the extra-columns case, and exits with code `1`.
- Invalid rows (missing fields, non-numeric or non-finite values, duplicates): counted in the report as `quality_issues` with their line numbers; the pipeline continues with the valid measurements.
- `--threshold` and `--iqr-factor` must be greater than zero; invalid values are rejected before the analysis starts.

## Limitations

- Temporal analysis uses measurement order: stuck-sensor detection flags runs of 5 or more identical values, and drift detection flags a linear trend whose estimated total change exceeds 2 standard deviations of the series. Both are heuristics with fixed thresholds, not yet configurable from the CLI.
- Drift regression is computed over the sample index (measurement order), not over elapsed time (Δt). With irregular sampling intervals, the slope per measurement does not equal the slope per hour; evenly sampled series are assumed.
- A detected drift does not distinguish sensor drift (calibration or hardware degradation) from process drift (the measured variable itself moving). The tool flags the trend; deciding the cause requires checking the sensor against a reference or the process conditions.
- Z-score assumes the mean and standard deviation are meaningful summaries of the data. In small or strongly skewed samples, an extreme value inflates both and can mask itself.
- Statistical anomalies and operational-limit violations answer different questions and may flag different measurements. Neither, alone, proves that a sensor is defective.

## Roadmap

1. Configurable thresholds for stuck-sensor, drift and control-chart analysis.
2. Configurable data-quality rules.
3. Larger datasets and streaming input.
4. Expanded test coverage.
