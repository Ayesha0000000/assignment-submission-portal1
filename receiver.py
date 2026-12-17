"""Local report receiver. Run OUTSIDE Docker:  python receiver.py
Listens on 0.0.0.0:5001 and stores every JSON report it receives in received_reports/."""
import json
import os
from datetime import datetime

from flask import Flask, request

app = Flask(__name__)
SAVE_DIR = "received_reports"


@app.route("/report", methods=["POST"])
def report():
    data = request.get_json(silent=True)
    if data is None:
        return {"received": False, "error": "Body must be JSON"}, 400
    os.makedirs(SAVE_DIR, exist_ok=True)
    name = f"report_build{data.get('build_number', 'x')}_{datetime.now():%Y%m%d_%H%M%S}.json"
    with open(os.path.join(SAVE_DIR, name), "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
    print("=" * 60)
    print(f"REPORT RECEIVED -> {name}")
    print(f"Job: {data.get('job_name')}  Build: {data.get('build_number')}  Agent: {data.get('agent_name')}")
    print(f"Status: {data.get('status')}  total={data.get('total')} passed={data.get('passed')} failed={data.get('failed')}")
    print("=" * 60)
    return {"received": True, "file": name}, 200


@app.route("/", methods=["GET"])
def home():
    return {"service": "report receiver", "endpoint": "POST /report"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
