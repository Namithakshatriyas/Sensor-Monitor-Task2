#!/usr/bin/env python3
"""Software-only sensor monitor simulator for SWYNEX Internship Task 02."""
import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REQUIRED_FIELDS = ("sample_id", "timestamp", "sensor", "value", "threshold", "status")
SENSORS = {"voltage", "current", "temperature"}
STATUSES = {"open", "pending", "closed"}
OUTPUT_FIELDS = list(REQUIRED_FIELDS) + ["result", "validation_message"]

def parse_timestamp(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp must be a non-empty ISO 8601 string")
    normalized = value.strip().replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise ValueError("timestamp must be valid ISO 8601") from exc
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a timezone (for example, Z)")
    return parsed

def validate_record(record):
    errors = []
    missing = [field for field in REQUIRED_FIELDS if field not in record or record[field] in (None, "")]
    if missing:
        return None, "Missing required field(s): " + ", ".join(missing)
    sample_id = str(record["sample_id"]).strip()
    if not sample_id:
        errors.append("sample_id must not be empty")
    try:
        parse_timestamp(record["timestamp"])
    except ValueError as exc:
        errors.append(str(exc))
    sensor = str(record["sensor"]).strip().lower()
    if sensor not in SENSORS:
        errors.append("sensor must be voltage, current, or temperature")
    try:
        value = float(record["value"])
        if value < 0:
            errors.append("value must be non-negative")
    except (TypeError, ValueError):
        value = None
        errors.append("value must be numeric")
    try:
        threshold = float(record["threshold"])
        if threshold < 0:
            errors.append("threshold must be non-negative")
    except (TypeError, ValueError):
        threshold = None
        errors.append("threshold must be numeric")
    status = str(record["status"]).strip().lower()
    if status not in STATUSES:
        errors.append("status must be open, pending, or closed")
    if errors:
        return None, "; ".join(errors)
    clean = {
        "sample_id": sample_id,
        "timestamp": str(record["timestamp"]).strip(),
        "sensor": sensor,
        "value": value,
        "threshold": threshold,
        "status": status,
    }
    clean["result"] = "ABOVE_THRESHOLD" if value > threshold else "WITHIN_THRESHOLD"
    clean["validation_message"] = "VALID"
    return clean, "VALID"

def load_records(path):
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with path.open("r", newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))
    if suffix == ".json":
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("JSON input must be a list of objects")
        if not all(isinstance(item, dict) for item in data):
            raise ValueError("Every JSON list item must be an object")
        return data
    raise ValueError("Input file must be CSV or JSON")

def process_file(input_path, output_path):
    input_path = Path(input_path)
    output_path = Path(output_path)
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")
    records = load_records(input_path)
    if not records:
        raise ValueError("Input file contains no records")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    accepted, rejected = 0, 0
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        for record in records:
            clean, message = validate_record(record)
            if clean is None:
                rejected += 1
                row = {field: record.get(field, "") for field in REQUIRED_FIELDS}
                row.update({"result": "REJECTED", "validation_message": message})
            else:
                accepted += 1
                row = clean
            writer.writerow(row)
    return {"total": len(records), "accepted": accepted, "rejected": rejected, "output": str(output_path)}

def main():
    parser = argparse.ArgumentParser(description="Simulated sensor read and threshold monitor")
    parser.add_argument("input", help="CSV or JSON input file")
    parser.add_argument("-o", "--output", default="output/sensor-output.csv", help="Output CSV path")
    args = parser.parse_args()
    try:
        summary = process_file(args.input, args.output)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print("Sensor monitor simulation completed.")
    print(f"Records: {summary['total']} | Accepted: {summary['accepted']} | Rejected: {summary['rejected']}")
    print(f"Output: {summary['output']}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
