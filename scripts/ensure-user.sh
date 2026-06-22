#!/bin/bash
# Tạo user admin nếu chưa có
set -e
API="${API_URL:-http://localhost:8000}"

echo "==> Kiểm tra API Gateway..."
curl -sf "$API/health" >/dev/null || { echo "✗ Gateway không chạy. Chạy: ./scripts/start-chatbot.sh"; exit 1; }
echo " ✓ Gateway OK"

echo "==> Đăng ký admin@rcpm.vn..."
RESP=$(curl -s -w "\n%{http_code}" -X POST "$API/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@rcpm.vn","password":"admin123456","full_name":"Admin","role":"admin"}')
CODE=$(echo "$RESP" | tail -1)
BODY=$(echo "$RESP" | sed '$d')

if [ "$CODE" = "200" ]; then
  echo " ✓ User đã tạo"
elif echo "$BODY" | grep -q "already registered"; then
  echo " ✓ User đã tồn tại"
else
  echo " ✗ Register failed ($CODE): $BODY"
  exit 1
fi

echo "==> Test login..."
curl -sf -X POST "$API/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@rcpm.vn","password":"admin123456"}' | grep -q access_token \
  && echo " ✓ Login OK — dùng admin@rcpm.vn / admin123456" \
  || { echo " ✗ Login failed"; exit 1; }
