# TPT Work — Công ty Tấn Phúc Tiến

Hệ thống quản lý thi công hạ tầng giao thông tích hợp AI — kiến trúc microservices FastAPI + Next.js.

## Tính năng chính

- **Module 1**: Import BOQ từ Excel (merge cells, hierarchy, AI detect structure)
- **Module 2**: Nhật ký thi công hàng ngày (GPS, ảnh, WebSocket, AI journal)
- **Module 3**: Quản lý kho vật tư (FIFO/LIFO, batch tracking, AI forecast)
- **Module 4**: AI Project Assistant (RAG, multi-agent LangGraph)
- **Module 5**: BI trong chatbot — Semantic Layer + ECharts (Phase 1)

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Backend | FastAPI, SQLAlchemy, PostgreSQL, Redis, Celery |
| AI | LangChain, LangGraph, Qdrant, LangFuse |
| Frontend | Next.js 14, TailwindCSS, AG Grid, ECharts |
| Analytics | Semantic Layer (YAML metrics), PostgreSQL views |
| Infra | Docker, Nginx, MinIO, Prometheus, Grafana |

## Quick Start

```bash
# 1. Environment
cp .env.example .env

# 2. Start infrastructure
docker compose up -d postgres redis minio qdrant

# 3. Run database migration
docker compose exec postgres psql -U rcpm -d road_construction_pm -f /schema/schema.sql

# 4. Start all services
docker compose up --build

# 5. Frontend
cd frontend && npm install && npm run dev
```

- API Gateway: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Frontend: http://localhost:3000
- Grafana: http://localhost:3001
- MinIO Console: http://localhost:9001

## Project Structure

```
├── docs/                 # Architecture, API, deployment docs
├── database/             # PostgreSQL schema
├── shared/python-common/ # Shared models, auth, db utilities
├── services/
│   ├── api-gateway/
│   ├── auth-service/
│   ├── boq-service/
│   ├── worklog-service/
│   ├── inventory-service/
│   ├── ai-service/
│   └── analytics-service/
├── frontend/             # Next.js application
├── infrastructure/     # Nginx, Prometheus, Grafana configs
└── docker-compose.yml
```

## Documentation

- [System Architecture](./docs/ARCHITECTURE.md)
- [API Design](./docs/API_DESIGN.md)
- [AI Architecture](./docs/AI_ARCHITECTURE.md)
- [Analytics / Semantic Layer](./docs/ANALYTICS_ARCHITECTURE.md)
- [Deployment](./docs/DEPLOYMENT.md)
- [GCP Deployment](./docs/GCP_DEPLOYMENT.md)

## License

Proprietary — All rights reserved.
