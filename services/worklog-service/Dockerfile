FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends libjpeg-dev zlib1g-dev && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY services/worklog-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared/python-common /shared/python-common
RUN pip install -e /shared/python-common
COPY services/worklog-service/app ./app
ENV PYTHONPATH=/app:/shared/python-common
EXPOSE 8003
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8003}"]
