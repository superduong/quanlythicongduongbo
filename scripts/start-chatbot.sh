#!/bin/bash
# Khởi động backend tối thiểu cho login + AI chat + BI analytics
set -e
cd "$(dirname "$0")/.."

COMPOSE="docker compose -f docker-compose.chatbot.yml"

echo "==> Kiểm tra Docker..."
docker info >/dev/null 2>&1 || {
  echo "✗ Docker chưa chạy. Mở Docker Desktop rồi chạy lại script này."
  exit 1
}

echo "==> Khởi động postgres, auth, analytics, ai, gateway..."
$COMPOSE up -d --build postgres

echo "==> Đợi PostgreSQL..."
for i in $(seq 1 30); do
  if $COMPOSE exec -T postgres pg_isready -U rcpm -d road_construction_pm >/dev/null 2>&1; then
    break
  fi
  sleep 2
done

echo "==> Áp dụng analytics views + demo data (idempotent)..."
$COMPOSE exec -T postgres psql -U rcpm -d road_construction_pm -f - < database/analytics_views.sql >/dev/null 2>&1 || true
$COMPOSE exec -T postgres psql -U rcpm -d road_construction_pm -f - < database/seed_demo_analytics.sql >/dev/null 2>&1 || true

$COMPOSE up -d --build auth-service analytics-service ai-service api-gateway

echo "==> Đợi API Gateway (port 8000)..."
for i in $(seq 1 40); do
  if curl -sf http://127.0.0.1:8000/health >/dev/null 2>&1; then
    echo " ✓ API Gateway sẵn sàng"
    break
  fi
  if [ "$i" -eq 40 ]; then
    echo " ✗ Gateway không phản hồi sau 80s"
    echo "   Xem log: $COMPOSE logs api-gateway auth-service analytics-service"
    exit 1
  fi
  sleep 2
done

./scripts/ensure-user.sh

echo ""
echo "============================================"
echo " Backend OK!"
echo "  1. Terminal khác: cd frontend && npm install && npm run dev"
echo "  2. Mở: http://localhost:3000/login"
echo "  3. admin@rcpm.vn / admin123456"
echo "  4. AI Assistant → thử: 'Vẽ biểu đồ tiến độ theo hạng mục'"
echo "============================================"
