"""بدائل مجانية للموديل، عشان سقف مزوّد واحد ما يوقفش الشركة.

الترتيب: Gemini (الأساسي) → Groq (لو فيه مفتاح) → GitHub Models (بنفس توكن
GitHub اللي بيشغّل الشركة، من غير أي مفتاح جديد) → Pollinations (من غير مفتاح
خالص، بس طلب واحد كل ٤٥ ثانية).

كلهم مجانيين. مفيش أي حاجة مدفوعة أو كارت.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

GH_ENDPOINT = "https://models.github.ai/inference/chat/completions"
POLL_ENDPOINT = "https://text.pollinations.ai/openai"


class FallbackError(Exception):
    """البديل مش قادر يرد — الرسالة بتتكتب بالعربي عشان تبان في التقرير."""

    def __init__(self, message: str, status: int = 0, retry_after: float | None = None):
        super().__init__(message)
        self.status = status
        self.retry_after = retry_after


def _post(url: str, payload: dict, headers: dict, timeout: int = 90) -> dict:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            detail = exc.read().decode("utf-8", "replace")[:400]
        except Exception:  # noqa: BLE001
            pass
        retry = None
        try:
            parsed = json.loads(detail)
            message = str(parsed.get("error") or parsed.get("message") or detail)
        except (ValueError, TypeError):
            message = detail
        return {"__error__": message[:300], "__status__": exc.code, "__retry__": retry}
    except (urllib.error.URLError, TimeoutError) as exc:
        return {"__error__": f"مفيش اتصال: {exc}", "__status__": 0}


def _text_from(data: dict) -> str:
    try:
        return (data["choices"][0]["message"]["content"] or "").strip()
    except (KeyError, IndexError, TypeError):
        return ""


class GitHubModels:
    """GitHub Models: مجاني وبيستخدم توكن الريبو نفسه — من غير أي مفتاح جديد."""

    name = "github-models"

    def __init__(self, token: str = "", model: str = "openai/gpt-4o-mini") -> None:
        self.token = (token or "").strip()
        self.model = model

    def available(self) -> bool:
        return bool(self.token)

    def complete(self, system: str, prompt: str, schema: dict | None = None,
                 temperature: float = 0.6, max_tokens: int = 1500) -> str:
        if not self.available():
            raise FallbackError("مفيش توكن GitHub.", status=0)
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if schema:
            payload["response_format"] = {"type": "json_object"}
        data = _post(GH_ENDPOINT, payload, {"Authorization": f"Bearer {self.token}"})
        if "__error__" in data:
            raise FallbackError(f"github-models: {data['__error__']}",
                                status=int(data.get("__status__") or 0))
        text = _text_from(data)
        if not text:
            raise FallbackError("github-models رجّع رد فاضي.")
        return text


class Pollinations:
    """Pollinations: من غير مفتاح خالص. حد مجاني: رد واحد كل ٤٥ ثانية."""

    name = "pollinations"

    def __init__(self, model: str = "openai-fast", gap: float = 45.0) -> None:
        self.model = model
        self.gap = gap
        self._last = 0.0

    def available(self) -> bool:
        return True

    def complete(self, system: str, prompt: str, schema: dict | None = None,
                 temperature: float = 0.6, max_tokens: int = 1500) -> str:
        wait = self.gap - (time.time() - self._last)
        if wait > 0:
            time.sleep(min(wait, self.gap))
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if schema:
            payload["response_format"] = {"type": "json_object"}
        data = _post(POLL_ENDPOINT, payload, {})
        self._last = time.time()
        if "__error__" in data:
            raise FallbackError(f"pollinations: {data['__error__']}",
                                status=int(data.get("__status__") or 0))
        text = _text_from(data)
        if not text:
            raise FallbackError("pollinations رجّع رد فاضي.")
        return text


def build(token: str = "", gh_model: str = "openai/gpt-4o-mini") -> list:
    """البدائل بالترتيب: اللي عنده مفتاح الأول، واللي من غير مفتاح آخر حل."""
    chain = []
    gh = GitHubModels(token, gh_model)
    if gh.available():
        chain.append(gh)
    chain.append(Pollinations())
    return chain


def probe(token: str = "", gh_model: str = "openai/gpt-4o-mini") -> list[dict]:
    """بيجرّب كل بديل نداء حقيقي ويكتب النتيجة — عشان التأكد يبقى بدليل مش بكلام."""
    results = []
    for adapter in build(token, gh_model):
        started = time.time()
        try:
            text = adapter.complete("ردّ بسطر واحد قصير.", "اكتب: تم")
            results.append({"provider": adapter.name, "ok": True,
                            "sample": text[:120],
                            "seconds": round(time.time() - started, 1)})
        except Exception as exc:  # noqa: BLE001
            results.append({"provider": adapter.name, "ok": False,
                            "error": str(exc)[:200],
                            "seconds": round(time.time() - started, 1)})
    return results
