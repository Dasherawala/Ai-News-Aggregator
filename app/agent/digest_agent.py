
import os
import json
from typing import Optional
from pathlib import Path
from openai import OpenAI
from pydantic import BaseModel
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent / "example.env"
load_dotenv(env_path)


class DigestOutput(BaseModel):
    title: str
    summary: str


PROMPT = """You are an expert AI news analyst specializing in summarizing technical articles, research papers, and video content about artificial intelligence.

Your role is to create concise, informative digests that help readers quickly understand the key points and significance of AI-related content.

Guidelines:
- Create a compelling title (5-10 words) that captures the essence of the content
- Write a 2-3 sentence summary that highlights the main points and why they matter
- Focus on actionable insights and implications
- Use clear, accessible language while maintaining technical accuracy
- Avoid marketing fluff - focus on substance"""


class DigestAgent:
    def __init__(self):
        self.client = OpenAI(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
        )
        self.model = "openai/gpt-4o-mini"
        self.system_prompt = PROMPT

    def generate_digest(
        self, title: str, content: str, article_type: str
    ) -> Optional[DigestOutput]:
        try:
            user_prompt = f"Create a digest for this {article_type}: \n Title: {title} \n Content: {content[:8000]}\n\nReturn your response as a JSON object with 'title' and 'summary' fields."

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.7,
                response_format={"type": "json_object"},
            )

            response_text = response.choices[0].message.content
            response_data = json.loads(response_text)

            return DigestOutput(**response_data)
        except Exception as e:
            print(f"Error generating digest: {e}")
            return None
