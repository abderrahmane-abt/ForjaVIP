FROM python:3.11-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends ffmpeg ca-certificates && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir requests

COPY app.py .
COPY forja/ ./forja/
COPY web/ ./web/

ENV FORJA_WEB_MODE=1
ENV FORJA_CORS_ORIGIN=*
EXPOSE 8080

CMD ["python3", "app.py", "--server-only", "--host", "0.0.0.0", "--port", "8080"]
