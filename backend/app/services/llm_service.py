"""LLM service — unified interface for chat completion providers."""

import json
import re
from typing import Optional

from app.config import get_settings

settings = get_settings()


class LLMService:
    """Handles all LLM interactions with provider abstraction."""

    def __init__(self):
        self.provider = settings.llm_provider.lower()

    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Send a prompt to the configured LLM provider and return the response."""
        if self.provider == "google":
            return await self._call_google(system_prompt, user_prompt)
        return await self._call_chatgpt(system_prompt, user_prompt)

    async def _call_chatgpt(self, system_prompt: str, user_prompt: str) -> str:
        """Call ChatGPT-compatible Completions API."""
        try:
            from openai import AsyncOpenAI

            client = AsyncOpenAI(api_key=settings.chat_api_key)
            response = await client.chat.completions.create(
                model=settings.chat_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.7,
                max_tokens=2000,
            )
            return response.choices[0].message.content or ""
        except Exception as exc:
            return self._fallback_response(str(exc))

    async def _call_google(self, system_prompt: str, user_prompt: str) -> str:
        """Call Google Generative Language API."""
        try:
            import google.generativeai as genai

            genai.configure(api_key=settings.google_api_key)
            model = genai.GenerativeModel(
                settings.google_model,
                system_instruction=system_prompt,
            )
            response = await model.generate_content_async(user_prompt)
            return response.text or ""
        except Exception as exc:
            return self._fallback_response(str(exc))

    def _fallback_response(self, error: str) -> str:
        """Return a helpful message when the LLM provider is unavailable."""
        return (
            "Smart assistant is currently unavailable. Please configure your API key "
            f"in the .env file. (Error: {error})"
        )

    @staticmethod
    def extract_json(text: str) -> Optional[dict]:
        """Try to parse JSON from a response that may contain markdown fences."""
        cleaned = re.sub(r"```(?:json)?\s*", "", text).strip().rstrip("`")
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group())
                except json.JSONDecodeError:
                    pass
        return None

    @staticmethod
    def extract_health_score(text: str) -> int:
        """Extract a 0-100 health score from response text."""
        match = re.search(r"(?:health\s*score|score)[:\s]*(\d{1,3})", text, re.IGNORECASE)
        if match:
            return min(100, max(0, int(match.group(1))))
        match = re.search(r"(\d{1,3})\s*/\s*100", text)
        if match:
            return min(100, max(0, int(match.group(1))))
        return 75
