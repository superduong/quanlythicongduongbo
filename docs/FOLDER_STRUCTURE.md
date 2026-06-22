# Folder Structure

```
quanlythicongduongbo/
├── .github/workflows/ci.yml
├── .env.example
├── docker-compose.yml
├── README.md
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── AI_ARCHITECTURE.md
│   ├── API_DESIGN.md
│   ├── DEPLOYMENT.md
│   └── FOLDER_STRUCTURE.md
│
├── database/
│   ├── schema.sql
│   └── migrations/          # Alembic (future)
│
├── scripts/
│   ├── migrate.sh
│   └── seed_data.sql
│
├── shared/python-common/
│   └── rcpm_common/
│       ├── auth.py          # JWT, RBAC
│       ├── config.py
│       ├── database.py
│       ├── events.py
│       ├── logging.py
│       └── schemas.py
│
├── services/
│   ├── api-gateway/         # :8000
│   ├── auth-service/        # :8001
│   ├── boq-service/         # :8002 + celery worker
│   ├── worklog-service/     # :8003 + WebSocket
│   ├── inventory-service/   # :8004
│   └── ai-service/          # :8005
│       └── app/agents/      # LangGraph
│
├── frontend/                # Next.js 14
│   └── src/
│       ├── app/(app)/       # Dashboard, BOQ, Worklogs, Inventory, AI
│       ├── components/
│       └── lib/api.ts
│
└── infrastructure/
    ├── nginx/
    ├── prometheus/
    └── grafana/
```
