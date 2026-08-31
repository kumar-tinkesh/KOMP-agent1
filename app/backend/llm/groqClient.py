import json
import os
import urllib.request
import urllib.error
from loguru import logger
# pyrefly: ignore [missing-import]
from backend.llm.baseClient import BaseLLMClient


class GroqClient(BaseLLMClient):
    """
    Groq LLM Client supporting OpenAI-compatible chat completions API.
    Default model: openai/gpt-oss-120b
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
    ):
        self.api_key = api_key or os.getenv("GROQ_API") or os.getenv("GROQ_API_KEY")
        self.model = model or os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"

        if not self.api_key:
            logger.warning("Groq API key not configured in environment (GROQ_API).")

    def _call_chat_api(self, messages: list[dict], temperature: float = 0.2) -> str:
        if not self.api_key:
            raise ValueError("GROQ_API key is missing in environment variables.")

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "1stAgent-GroqClient/1.0"
        }

        req = urllib.request.Request(
            self.api_url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers
        )

        try:
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            err_msg = e.read().decode("utf-8")
            logger.error(f"Groq API HTTP Error {e.code}: {err_msg}")
            raise RuntimeError(f"Groq API error ({e.code}): {err_msg}")
        except Exception as e:
            logger.error(f"Groq API connection failure: {e}")
            raise RuntimeError(f"Failed to communicate with Groq API: {str(e)}")

    def generate(
        self,
        query: str,
        context: str | None = None,
        prompt: str | None = None,
        files: list[str] | None = None,
    ) -> str:
        system_content = prompt or self.SYSTEM_PROMPT
        user_content = ""

        if context:
            user_content += f"Context:\n{context}\n\n"
        user_content += f"Query:\n{query}"

        messages = [
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_content}
        ]

        return self._call_chat_api(messages)

    def generate_structured(
        self,
        context: str | list[str] | None = None,
        prompt: str | None = None,
    ) -> str:
        system_content = prompt or self.SYSTEM_PROMPT_STRUCTURED
        user_content = ""

        if context:
            context_list = [context] if isinstance(context, str) else context
            for idx, item in enumerate(context_list, start=1):
                user_content += f"--- Document/Context Chunk #{idx} ---\n{item}\n\n"

        messages = [
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_content or "Extract key structured information from provided documents."}
        ]

        return self._call_chat_api(messages)
