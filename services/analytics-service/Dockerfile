FROM python:3.11-slim
WORKDIR /app
COPY services/analytics-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir --force-reinstall "uvicorn[standard]==0.30.6"
COPY shared/python-common /shared/python-common
RUN pip install -e /shared/python-common
COPY services/analytics-service/metrics ./metrics
COPY services/analytics-service/app ./app
ENV PYTHONPATH=/app:/shared/python-common
EXPOSE 8006
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8006"]
