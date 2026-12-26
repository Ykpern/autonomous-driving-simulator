# Autonomous Lane-Following Simulator

[![Tests](https://github.com/Ykpern/autonomous-driving-simulator/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/autonomous-driving-simulator/actions/workflows/tests.yml)

Lane tracking can be explored using the response of a simple control loop to initial lateral deviations. This software-only project visualizes synthetic error traces and aggregate control metrics.

## How it works

The lane controller advances a bounded steering command through a simplified heading and lateral error model. The scenario measures error and steering saturation. A separate metrics report reruns demonstration initial errors and calculates maximum absolute deviation, RMS error and the final residual.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/autonomous-driving-simulator.git
cd autonomous-driving-simulator
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`scenarios` specifies IDs and initial error; core simulation options include heading, ticks, time step and speed where supplied.

| Field | Shape in the fixture |
| --- | --- |
| `scenarios` | array (2 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "scenarios": [
    {
      "id": "positive",
      "initial_error": 2
    },
    {
      "id": "negative",
      "initial_error": -2
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `scenarios.0.rmse` | Core first-scenario RMS lateral error | `0.7642` |
| `scenarios.0.saturated_steps` | Core saturated steering samples | `0` |
| `engineering_analysis.scenarios` | Independent default-parameter error metrics | 2 items (see full report) |

The `engineering_analysis` section comes from `controller_metrics.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Change the sign or magnitude of the initial deviation, then compare convergence and RMS error under the demonstration parameters.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`lane_controller.py`](lane_controller.py) | Simulate feedback steering. |
| [`driving_simulation.py`](driving_simulation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`controller_metrics.py`](controller_metrics.py) | Measure tracking error. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `controller_metrics.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_controller_metrics.py`](test_controller_metrics.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(len(report['scenarios']), 2)
self.assertAlmostEqual(report['scenarios'][0]['rmse'], report['scenarios'][1]['rmse'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_lane_controller.py
python test_driving_simulation.py
python test_server.py
python test_controller_metrics.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

Not an autonomous-driving stack or safety controller. The independent metrics use default simulation parameters beyond initial error; it has no perception, real vehicle testing or traffic interaction.
