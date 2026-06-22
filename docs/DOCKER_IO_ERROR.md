# Sửa lỗi Docker: `input/output error` (blob redis)

## Nguyên nhân

Lỗi:

```
unable to get image 'redis:7-alpine': ... input/output error
```

Đây là **cache Docker Desktop / containerd bị hỏng** hoặc **ổ đĩa đầy/lỗi I/O** — không phải lỗi code project.

## Cách 1 — Chạy chatbot không cần Redis (nhanh nhất)

```bash
./scripts/start-chatbot.sh
```

Script dùng `docker-compose.chatbot.yml` (chỉ postgres + auth + ai + gateway).

## Cách 2 — Sửa Docker Desktop

1. **Quit Docker Desktop** hoàn toàn (menu → Quit).
2. Mở lại Docker Desktop, đợi engine khởi động xong.
3. Trong terminal:

```bash
docker system prune -a -f
docker pull redis:7-alpine
```

4. Nếu vẫn lỗi: **Docker Desktop → Settings → Troubleshoot → Clean / Purge data** (xóa image cache hỏng).
5. Kiểm tra dung lượng ổ đĩa (cần vài GB trống).

## Cách 3 — Chạy backend bằng Python (không Docker)

Khi Docker hoàn toàn không dùng được:

```bash
# Cần Python 3.11 + PostgreSQL local hoặc cloud
pip install -e shared/python-common
pip install -r services/auth-service/requirements.txt
pip install -r services/ai-service/requirements.txt
pip install -r services/api-gateway/requirements.txt

export DATABASE_URL=postgresql+asyncpg://rcpm:rcpm_secret@localhost:5432/road_construction_pm
export JWT_SECRET_KEY=dev-jwt-secret-change-in-production
export OPENAI_API_KEY=sk-your-key
export SKIP_REDIS=true
export AUTH_SERVICE_URL=http://127.0.0.1:8001
export AI_SERVICE_URL=http://127.0.0.1:8005

# 3 terminal riêng:
uvicorn app.main:app --port 8001  # trong services/auth-service
uvicorn app.main:app --port 8005  # trong services/ai-service
uvicorn app.main:app --port 8000  # trong services/api-gateway
```

## Kiểm tra OPENAI_API_KEY

Key phải dạng `sk-proj-...` hoặc `sk-...` từ https://platform.openai.com/api-keys
