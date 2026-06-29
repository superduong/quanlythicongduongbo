FROM python:3.11-slim
WORKDIR /app
COPY services/inventory-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared/python-common /shared/python-common
RUN pip install -e /shared/python-common
COPY services/inventory-service/app ./app
ENV PYTHONPATH=/app:/shared/python-common
EXPOSE 8004
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8004}"]
