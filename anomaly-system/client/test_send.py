# client/test_send.py
import requests
MCP_URL = "http://localhost:8000/predict"

payload = {
    "asn": 4321,
    "country_code": 91,
    "timestamp": 1690000000,
    "failed_attempts": 0,
    "is_new_device": True
}

r = requests.post(MCP_URL, json=payload)
print("status:", r.status_code)
print(r.json())
