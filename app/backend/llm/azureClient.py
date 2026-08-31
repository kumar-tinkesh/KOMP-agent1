import json
import os
import urllib.request
import urllib.error
from loguru import logger
# pyrefly: ignore [missing-import]
from backend.llm.baseClient import BaseLLMClient


class AzureOpenAIClient(BaseLLMClient):
    """
    Azure OpenAI LLM Client supporting Azure deployment endpoints (e.g. gpt-4.1-mini).
    """

    def __init__(
        self,
        api_key: str | None = None,
        endpoint: str | None = None,
        deployment: str | None = None,
        api_version: str | None = None,
    ):
        self.api_key = api_key or os.getenv("AZURE_OPENAI_KEY")
        self.endpoint = (endpoint or os.getenv("AZURE_OPENAI_ENDPOINT", "https://dev-marketplace.openai.azure.com")).rstrip("/")
        self.deployment = deployment or os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4.1-mini")
        self.api_version = api_version or os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")

        # Build full endpoint URL
        if "/openai/deployments/" in self.endpoint:
            self.full_url = self.endpoint
        else:
            self.full_url = f"{self.endpoint}/openai/deployments/{self.deployment}/chat/completions?api-version={self.api_version}"

        if not self.api_key:
            logger.warning("Azure OpenAI API key not configured in environment (AZURE_OPENAI_KEY).")

    def _call_chat_api(self, messages: list[dict], temperature: float = 0.2) -> str:
        if not self.api_key:
            raise ValueError("AZURE_OPENAI_KEY is missing in environment variables.")

        payload = {
            "messages": messages,
            "temperature": temperature
        }

        headers = {
            "api-key": self.api_key,
            "Content-Type": "application/json",
            "User-Agent": "1stAgent-AzureOpenAIClient/1.0"
        }

        req = urllib.request.Request(
            self.full_url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers
        )

        try:
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            err_msg = e.read().decode("utf-8")
            logger.error(f"Azure OpenAI HTTP Error {e.code}: {err_msg}")
            raise RuntimeError(f"Azure OpenAI API error ({e.code}): {err_msg}")
        except Exception as e:
            logger.error(f"Azure OpenAI connection failure: {e}")
            raise RuntimeError(f"Failed to communicate with Azure OpenAI API: {str(e)}")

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
