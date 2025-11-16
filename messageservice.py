from typing import List, Dict, Any
from openai import OpenAI
import re
import json


class MessageService:
    def __init__(self, base_url: str, api_key: str) -> None:
        self.client = OpenAI(base_url=base_url.rstrip("/"), api_key=api_key)

    @staticmethod
    def parse_json_to_dict(text: Any) -> Dict[str, Any]:
        if isinstance(text, dict):
            return text
        if text is None:
            raise ValueError("parse_json_to_dict: Boş içerik (None).")
        s = str(text).strip()
        if not s:
            raise ValueError("parse_json_to_dict: Boş string.")
        fence_match = re.search(r"```(?:json)?\s*(.*?)\s*```", s, flags=re.DOTALL | re.IGNORECASE)
        if fence_match:
            s = fence_match.group(1).strip()
        try:
            parsed = json.loads(s)
        except json.JSONDecodeError:
            first_brace = s.find("{")
            last_brace = s.rfind("}")
            if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
                candidate = s[first_brace:last_brace + 1]
                try:
                    parsed = json.loads(candidate)
                except json.JSONDecodeError as e2:
                    raise ValueError(f"JSON parse başarısız: {e2}") from e2
            else:
                raise ValueError("JSON parse başarısız: Geçerli bir JSON nesnesi bulunamadı.")
        if isinstance(parsed, dict):
            return parsed
        elif isinstance(parsed, list):
            return {"_list": parsed}
        else:
            return {"_value": parsed}

    def send(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "llama3.2",
        temperature: float = 0.2,
        extra_messages: List[Dict[str, Any]] | None = None,
        timeout: int = 60,
    ):
        messages = []
        if extra_messages:
            messages.extend(extra_messages)
        messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})
        response = self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            timeout=timeout,
        )
        return response

    def process(
        self,
        system_prompt1: str,
        system_prompt2_options: Dict[str, str],
        user_message: str,
        *,
        history: List[str] | None = None,
        model: str = "llama3.2",
    ) -> str:
        history = history or []
        try:
            resp1 = self.send(system_prompt1, user_message, model=model)
            cat_obj = self.parse_json_to_dict(
                getattr(resp1.choices[0].message, "content", "")
            )
            key = cat_obj.get("category", "diğer")
        except Exception:
            key = "günlük_sohbet"
        if key == "devam_sorusu":
            prev_q = history[0] if len(history) >= 1 else ""
            prev_a = history[1] if len(history) >= 2 else ""
            payload = f"Önceki soru: {prev_q}\nÖnceki cevap: {prev_a}\nYeni mesaj: {user_message}"
        else:
            payload = user_message
        sys2 = system_prompt2_options.get(key) or system_prompt2_options.get("diğer")
        if not sys2:
            sys2 = "Rolün: kısa ve net yanıt veren yardımcı. Sadece yanıtı ver."
        try:
            resp2 = self.send(sys2, payload, model=model)
            return (getattr(resp2.choices[0].message, "content", "") or "").strip()
        except Exception as e:
            return f"İç işlem hatası: {e}"
