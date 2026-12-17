"""Optional OpenAI-compatible JSON provider. No outbound call without configuration."""

import os
from typing import Protocol

import httpx


class LessonProvider(Protocol):
    def generate(self, instruction: str, data: str) -> str: ...


class ChatProvider:
    def generate(self, instruction: str, data: str) -> str:
        endpoint = os.environ["COACH_LLM_URL"]
        model = os.environ["COACH_LLM_MODEL"]
        key = os.getenv("COACH_LLM_KEY")
        response = httpx.post(
            endpoint,
            timeout=5,
            follow_redirects=False,
            headers={"Authorization": f"Bearer {key}"} if key else {},
            json={
                "model": model,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": instruction},
                    {"role": "user", "content": data},
                ],
            },
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
