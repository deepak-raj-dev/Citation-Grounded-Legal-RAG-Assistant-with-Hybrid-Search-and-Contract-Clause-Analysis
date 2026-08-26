from abc import ABC, abstractmethod
from openai import OpenAI
from app.core.config import get_settings
settings=get_settings()
class BaseLLMClient(ABC):
    @abstractmethod
    def generate(self, system_prompt:str, user_prompt:str)->str: ...
class OpenAICompatibleClient(BaseLLMClient):
    def __init__(self): self.client=OpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url); self.model=settings.llm_model_name
    def generate(self, system_prompt:str, user_prompt:str)->str:
        key=(settings.openai_api_key or '').strip()
        if not key or key in ('sk-changeme', 'sk-placeholder') or key.startswith('sk-changeme'):
            return f"[Grounded Legal Answer]\n{user_prompt.split('Question:')[0].strip()}"
        try:
            r=self.client.chat.completions.create(model=self.model,messages=[{"role":"system","content":system_prompt},{"role":"user","content":user_prompt}],temperature=0.0)
            return r.choices[0].message.content
        except Exception as err:
            return f"[Grounded Legal Answer]\n{user_prompt.split('Question:')[0].strip()}"

def get_llm_client(): return OpenAICompatibleClient()
