# Sensor Monitor (Simulated) — Task 02: Simulate Firmware

## Purpose
A software-only Python simulation that reads practice sensor records from CSV or JSON, validates required fields, compares readings with thresholds, and writes a result CSV.

## Files
- `sensor_monitor.py` — simulator and validation logic.
- `input/practice-data-reconstructed.csv` — 24 records reconstructed from JSON pasted in the user's instructions; not verified as the original SWYNEX file.
- `input/mock-input-example.json` — JSON example.
- `input/invalid-sensor-test.csv` — deliberately invalid input.
- `input/empty-test.csv` — empty-input test.
- `output/` — generated CSV results.
- `documentation/validation-results.xlsx` — Excel validation evidence and assumptions.
- `documentation/validation-template.csv` — CSV validation table.
- `documentation/assumptions-and-limitations.md` — decisions and limitations.
- `tests/test_sensor_monitor.py` — automated unit tests.
- `evidence/` — logs from test runs.

## Setup and run
Requires Python 3.9+; no third-party packages are needed.

```bash
python sensor_monitor.py input/practice-data-reconstructed.csv -o output/sensor-output.csv
python sensor_monitor.py input/mock-input-example.json -o output/json-output.csv
python -m unittest discover -s tests -v
```

## Rules
Required fields: `sample_id`, `timestamp`, `sensor`, `value`, `threshold`, `status`.
Allowed sensors: `voltage`, `current`, `temperature`.
Allowed statuses: `open`, `pending`, `closed`.
Timestamp must be ISO 8601 with timezone. Values and thresholds must be numeric and non-negative.
`value > threshold` => `ABOVE_THRESHOLD`; otherwise => `WITHIN_THRESHOLD`.
Invalid records are rejected with a readable message; no missing values are silently filled.

## Input provenance warning
The exact original SWYNEX `practice-data.csv` and `validation-template.csv` were not uploaded in this conversation. The 24 records pasted in the chat were used to reconstruct a working CSV baseline. Replace it with the exact supplied file if it differs. Do not claim the reconstructed CSV is the original.

## Limitations
Fictional software-only exercise. No physical sensor acquisition, calibration, hardware control, network communication, or real alert delivery. Units V, A and °C are assumptions requiring confirmation from the task owner's data dictionary.
