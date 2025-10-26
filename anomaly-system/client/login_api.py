# client/login_api.py
import requests
from flask import Flask, request, jsonify
import socket
import time

MCP_URL = "http://localhost:8000/predict"  # change port if you run uvicorn differently

app = Flask(__name__)

def build_login_payload(req_json):
    """
    Build fields expected by the MCP server.
    Must match what feature_utils.extract_features expects.
    """
    payload = {
        "asn": req_json.get("asn", -1),
        "country_code": req_json.get("country_code", 0),
        "timestamp": req_json.get("timestamp", int(time.time())),
        "failed_attempts": req_json.get("failed_attempts", 0),
        "is_new_device": req_json.get("is_new_device", False)
    }
    return payload

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data:
        return jsonify({"error": "no json"}), 400

    payload = build_login_payload(data)
    # Send to MCP
    try:
        resp = requests.post(MCP_URL, json=payload, timeout=3)
        resp.raise_for_status()
    except Exception as e:
        # On prediction failure, fallback policy: be conservative or allow based on your policy
        return jsonify({"error": "mcp_unavailable", "detail": str(e)}), 503

    result = resp.json()
    if result.get("final_verdict") == "anomalous":
        # action: block or require MFA
        return jsonify({"status": "blocked", "reason": "anomalous", "details": result}), 403

    # Otherwise allow login flow
    return jsonify({"status": "allowed", "mcp_result": result})

if __name__ == "__main__":
    app.run(port=7000, debug=True)
