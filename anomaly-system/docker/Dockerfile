# docker/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install
COPY app/requirements.txt /app/requirements.txt
RUN apt-get update && apt-get install -y build-essential libgomp1 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy app
COPY app /app
# Copy models (in deployment you might mount models as volume)
COPY models /models

ENV PYTHONPATH=/app

EXPOSE 8000
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
