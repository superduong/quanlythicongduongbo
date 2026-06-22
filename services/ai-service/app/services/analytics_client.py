"""Client for Analytics Semantic Layer service."""

import httpx

from rcpm_common.config import get_settings

ANALYTICS_URL = "http://analytics-service:8006"


def get_analytics_url() -> str:
    return getattr(get_settings(), "analytics_service_url", None) or ANALYTICS_URL


async def resolve_chart(question: str, project_id: str | None, token: str) -> dict | None:
    """Call semantic layer to resolve NL → chart spec."""
    url = f"{get_analytics_url()}/analytics/resolve-chart"
    payload = {"question": question, "project_id": project_id}
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                url,
                json=payload,
                headers={"Authorization": f"Bearer {token}"},
            )
            if resp.status_code != 200:
                return None
            body = resp.json()
            return body.get("data")
    except Exception:
        return None
