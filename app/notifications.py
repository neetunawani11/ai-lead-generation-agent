"""Best-effort event delivery to an optional n8n webhook."""

import logging

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


def notify_n8n(lead: dict) -> bool:
    """Send a lead-created event to n8n; never fail lead creation on notification errors."""
    if not settings.n8n_webhook_url:
        return False

    try:
        response = httpx.post(
            settings.n8n_webhook_url,
            json={"event": "lead.created", "lead": lead},
            timeout=5.0,
        )
        response.raise_for_status()
        return True
    except httpx.HTTPError as exc:
        logger.warning("Could not deliver lead event to n8n: %s", exc)
        return False
