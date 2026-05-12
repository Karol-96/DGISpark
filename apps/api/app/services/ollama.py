"""Thin Ollama HTTP client. Used by all agents."""
import json
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential
from ..config import get_settings

settings = get_settings()


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
async def generate_json(system: str, user: str, schema_hint: str = "") -> dict:
    """Calls Ollama /api/chat with format=json. Returns parsed dict."""
    prompt_user = user
    if schema_hint:
        prompt_user = f"{user}\n\nReturn JSON matching this shape:\n{schema_hint}"

    async with httpx.AsyncClient(timeout=180.0) as client:
        resp = await client.post(
            f"{settings.ollama_base_url}/api/chat",
            json={
                "model": settings.ollama_model,
                "format": "json",
                "stream": False,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt_user},
                ],
                "options": {"temperature": 0.4},
            },
        )
        resp.raise_for_status()
        data = resp.json()
        content = data.get("message", {}).get("content", "{}")
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # try to recover the first { ... } block
            start, end = content.find("{"), content.rfind("}")
            if start >= 0 and end > start:
                return json.loads(content[start : end + 1])
            raise


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
async def generate_text(system: str, user: str, temperature: float = 0.7) -> str:
    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post(
            f"{settings.ollama_base_url}/api/chat",
            json={
                "model": settings.ollama_model,
                "stream": False,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "options": {"temperature": temperature},
            },
        )
        resp.raise_for_status()
        return resp.json().get("message", {}).get("content", "").strip()
