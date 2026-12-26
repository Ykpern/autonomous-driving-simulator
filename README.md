# Autonomous Lane-Following Simulator

Lane tracking can be explored using the response of a simple control loop to initial lateral deviations. This software-only project visualizes synthetic error traces and aggregate control metrics.

[![Tests](https://github.com/Ykpern/autonomous-driving-simulator/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/autonomous-driving-simulator/actions/workflows/tests.yml)

## Opposite initial lateral errors

The sample starts the virtual controller at positive and negative error. The positive run has RMS error near 0.7642, no saturated steps and a small final residual; the independent metrics repeat the calculation.

| Measurement | Result | Report field |
| --- | --- | --- |
| Core first-scenario RMS lateral error | `0.7642` | `scenarios.0.rmse` |
| Core saturated steering samples | `0` | `scenarios.0.saturated_steps` |
| Independent default-parameter error metrics | 2 items (see full report) | `engineering_analysis.scenarios` |

`scenarios` specifies IDs and initial error; core simulation options include heading, ticks, time step and speed where supplied.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `scenarios`: array (2 items; object).

## A residual is more useful than only the last position

The lane controller advances a bounded steering command through a simplified heading and lateral error model. The scenario measures error and steering saturation. A separate metrics report reruns demonstration initial errors and calculates maximum absolute deviation, RMS error and the final residual.

Compute error throughout the replay as well as at the final tick. Steering bounds prevent unrealistic commands in the model; this feedback experiment is not software for controlling actual vehicles.

### Synthetic lane control and error evaluation

The lane controller runs a simplified feedback loop. The scenario and independent metrics summarize its synthetic tracking traces, not a road-ready autonomous-driving system.

```mermaid
flowchart TD
    A["Initial lateral error and heading"] --> B["Initialize discrete simulation"]
    B --> C["Compute feedback steering command"]
    C --> D["Limit steering to configured range"]
    D --> E["Advance heading and lateral error"]
    E --> F["Append trace sample"]
    F --> G{"Simulation steps remain?"}
    G -->|Yes| C
    G -->|No| H["Calculate absolute error sequence"]
    H --> I["Calculate RMS and maximum error"]
    H --> J["Read final residual"]
    F --> K["Count saturated steering in primary report"]
    I --> L["Scenario comparison"]
    J --> L
    K --> L
```

## Interpretation limits

Not an autonomous-driving stack or safety controller. The independent metrics use default simulation parameters beyond initial error; it has no perception, real vehicle testing or traffic interaction.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/autonomous-driving-simulator.git
cd autonomous-driving-simulator
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`lane_controller.py`](lane_controller.py) | Simulate feedback steering | `simulate` |
| [`driving_simulation.py`](driving_simulation.py) | Controller comparison report (scenario orchestration) | `base_run`, `run` |
| [`controller_metrics.py`](controller_metrics.py) | Measure tracking error | `analyze` |

## Follow-up experiment

Change the sign or magnitude of the initial deviation, then compare convergence and RMS error under the demonstration parameters.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_controller_metrics.py`](test_controller_metrics.py) checks the sample invariants, including:

```python
self.assertEqual(len(report['scenarios']), 2)
self.assertAlmostEqual(report['scenarios'][0]['rmse'], report['scenarios'][1]['rmse'])
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_lane_controller.py
python test_driving_simulation.py
python test_server.py
python test_controller_metrics.py
python test_client.py
python test_batch_runner.py
```
