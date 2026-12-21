"""Minimal Gemini text-generation client."""
from google import genai

from config.settings import GEMINI_API_KEY, GEMINI_MODEL


class GeminiClient:
    def __init__(self) -> None:
        if not GEMINI_API_KEY:
            raise RuntimeError(
                "Gemini API 키가 설정되지 않았습니다. 프로젝트 폴더의 .env 파일에 "
                "GEMINI_API_KEY를 입력해 주세요."
            )
        self._client = genai.Client(api_key=GEMINI_API_KEY)
        self.model = GEMINI_MODEL

    def generate(self, prompt: str) -> str:
        response = self._client.models.generate_content(
            model=self.model,
            contents=prompt,
        )
        return response.text or "응답을 생성하지 못했습니다."
