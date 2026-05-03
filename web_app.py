#!/usr/bin/env python3

import json
import uuid
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse


ROOT_DIR = Path(__file__).resolve().parent
STATIC_DIR = ROOT_DIR / "static"
DATA_FILE = ROOT_DIR / "tasks_data.json"


def parse_duration_to_minutes(value):
    if isinstance(value, (int, float)):
        return int(round(float(value) * 60))

    text = str(value).strip()
    if not text:
        raise ValueError("Duration is required")

    if ":" in text:
        hours, minutes = text.split(":", 1)
        return int(hours) * 60 + int(minutes)

    return int(round(float(text) * 60))


def format_minutes(minutes):
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours}:{mins:02d}"


def normalize_duration_minutes(entry):
    if "durationMinutes" in entry:
        return int(entry.get("durationMinutes", 0))
    return parse_duration_to_minutes(entry.get("time", 0))


def task_sort_key(task_number):
    text = str(task_number).strip()
    if text.isdigit():
        return (0, int(text))
    return (1, text)


class FlightLogStore:
    def __init__(self, data_file):
        self.data_file = data_file
        self.entries = self._load_entries()

    def _load_entries(self):
        if not self.data_file.exists():
            return []

        with self.data_file.open("r", encoding="utf-8") as handle:
            raw = json.load(handle)

        if isinstance(raw, dict) and "entries" in raw and isinstance(raw["entries"], list):
            return [self._normalize_entry(entry) for entry in raw["entries"] if self._is_valid_entry(entry)]

        entries = []
        if isinstance(raw, dict):
            for legacy_task_number, task_data in raw.items():
                task_entries = task_data.get("entries", []) if isinstance(task_data, dict) else []
                for item in task_entries:
                    entry = {
                        "id": str(uuid.uuid4()),
                        "date": item.get("date", ""),
                        "flightType": "",
                        "registration": "",
                        "taskNumber": str(legacy_task_number).strip(),
                        "durationMinutes": parse_duration_to_minutes(item.get("time", 0)),
                    }
                    if self._is_valid_entry(entry):
                        entries.append(self._normalize_entry(entry))

        return entries

    def _is_valid_entry(self, entry):
        task_number = str(entry.get("taskNumber", "")).strip()
        return bool(task_number)

    def _normalize_entry(self, entry):
        return {
            "id": str(entry.get("id") or uuid.uuid4()),
            "date": str(entry.get("date", "")).strip(),
            "flightType": str(entry.get("flightType", "")).strip().upper(),
            "registration": str(entry.get("registration", "")).strip().upper(),
            "taskNumber": str(entry.get("taskNumber", "")).strip(),
            "durationMinutes": normalize_duration_minutes(entry),
        }

    def save(self):
        payload = {
            "entries": self.entries,
            "updatedAt": datetime.now().isoformat(timespec="seconds"),
        }
        with self.data_file.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)

    def add_entry(self, payload):
        entry = self._normalize_entry(payload)
        if not entry["date"]:
            entry["date"] = datetime.now().strftime("%d.%m.%Y")

        if not self._is_valid_entry(entry):
            raise ValueError("Task number is required")

        self.entries.append(entry)
        self.entries.sort(key=lambda item: datetime.strptime(item["date"], "%d.%m.%Y"))
        self.save()
        return entry

    def summary(self):
        entries = sorted(self.entries, key=lambda item: datetime.strptime(item["date"], "%d.%m.%Y"))
        task_summary = {}
        total_minutes = 0

        for entry in entries:
            task_number = entry["taskNumber"]
            row = task_summary.setdefault(
                task_number,
                {
                    "taskNumber": task_number,
                    "flightCount": 0,
                    "totalMinutes": 0,
                },
            )
            row["flightCount"] += 1
            row["totalMinutes"] += entry["durationMinutes"]
            total_minutes += entry["durationMinutes"]

        tasks = sorted(task_summary.values(), key=lambda item: task_sort_key(item["taskNumber"]))
        for row in tasks:
            row["totalTime"] = format_minutes(row["totalMinutes"])
            average = row["totalMinutes"] // row["flightCount"] if row["flightCount"] else 0
            row["averageTime"] = format_minutes(average)

        return {
            "entries": [
                {
                    **entry,
                    "duration": format_minutes(entry["durationMinutes"]),
                }
                for entry in entries
            ],
            "tasks": tasks,
            "totals": {
                "flightCount": len(entries),
                "taskCount": len(tasks),
                "totalMinutes": total_minutes,
                "totalTime": format_minutes(total_minutes),
            },
        }


STORE = FlightLogStore(DATA_FILE)


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/flights":
            self._send_json(STORE.summary())
            return

        if parsed.path == "/":
            self._send_static("index.html", "text/html; charset=utf-8")
            return

        static_path = parsed.path.lstrip("/")
        if static_path in {"app.js", "styles.css"}:
            content_type = "application/javascript; charset=utf-8" if static_path.endswith(".js") else "text/css; charset=utf-8"
            self._send_static(static_path, content_type)
            return

        self.send_error(404)

    def do_POST(self):
        if self.path != "/api/flights":
            self.send_error(404)
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(content_length) or b"{}")

        try:
            entry = STORE.add_entry(payload)
        except ValueError as error:
            self._send_json({"error": str(error)}, status=400)
            return

        self._send_json({"ok": True, "entry": entry}, status=201)

    def _send_static(self, file_name, content_type):
        file_path = STATIC_DIR / file_name
        if not file_path.exists():
            self.send_error(404)
            return

        content = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args):
        return


def main():
    server = ThreadingHTTPServer(("0.0.0.0", 8000), RequestHandler)
    print("Open http://127.0.0.1:8000")
    server.serve_forever()


if __name__ == "__main__":
    main()