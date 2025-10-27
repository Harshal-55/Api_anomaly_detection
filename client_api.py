from fastapi import FastAPI, Request
import httpx
import asyncio
from datetime import datetime
import json

ANOMALY_API_URL = "http://127.0.0.1:8000/api/access"  # your anomaly detection API

app = FastAPI(title="Client API", version="1.0")

# Simulated endpoint for client use
@app.post("/client/use-service")
async def client_service(request: Request):
    user_request = await request.json()
    
    # Add metadata to log
    log_data = {
        **user_request,
        "timestamp": datetime.utcnow().isoformat(),
        "ip_type": "public",       # you can derive from request.client.host
        "behavior_type": "unknown",
        "source": "client_api"
    }
    
    # Send log asynchronously to anomaly detector
    async with httpx.AsyncClient() as client:
        response = await client.post(ANOMALY_API_URL, json=log_data)
        anomaly_result = response.json()
    
    return {
        "message": "Client API request processed successfully",
        "anomaly_status": anomaly_result.get("prediction"),
        "details": log_data
    }
