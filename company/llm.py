"""الاتصال بالموديل: Gemini بمخرجات منظمة، سلّم موديلات، وإعادة محاولة بتقرا الخطأ.

قواعد مهمة:
- مفيش أي مكتبة زيادة. الـJSON schema بيتبعت للـAPI زي ما هو.
- 429 بيتفرّق بين "استنى ثواني" و"السقف اليومي خلص": التاني بيوقف الشغل لليوم،
  ومش بيعيد المحاولة في لوب (الطلب الفاشل بياخد من الكوتة برضه).
- Groq موجود كدلو تاني بس مش شغال غير لما يبقى فيه مفتاح.
"""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from datetime import date

from . import fallbacks
from .groq import GroqAdapter

ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


class LLMError(Exception):
    """خطأ في الاتصال بالموديل — الرسالة بالعربي عشان تتعرض في الواجهة."""


class RateLimited(LLMError):
    def __init__(self, message: str, scope: str = "minute", retry_after: float | None = None,
                 model: str = "") -> None:
        super().__init__(message)
        self.scope = scope          # "day" أو "minute"
        self.retry_after = retry_after
        self.model = model


def estimate_tokens(text: str) -> int:
    return max(1, int(len(text or "") / 4))


def _retry_after_seconds(body: str) -> float | None:
    match = re.search(r'"retryDelay"\s*:\s*"(\d+(?:\.\d+)?)s"', body or "")
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return None
    return None


def _is_daily_cap(body: str) -> bool:
    body = body or ""
    if "PerDay" in body or "per day" in body.lower():
        return True
    if "quotaValue" in body and "PerDay" in body:
        return True
    return False


class LLM:
    def __init__(self, cfg) -> None:
        self.cfg = cfg
        self.blocked: dict[str, str] = {}   # موديل -> اليوم اللي اتقفل فيه
        self.groq = GroqAdapter(getattr(cfg, "groq_api_key", ""),
                                getattr(cfg, "groq_model", "llama-3.3-70b-versatile"))
        # بدائل مجانية بسقف منفصل: توكن GitHub بتاع نفس الريبو، وبعده Pollinations
        self.fallbacks = fallbacks.build(
            getattr(cfg, "github_token", ""),
            getattr(cfg, "github_model", "openai/gpt-4o-mini"))

    @property
    def mode(self) -> str:
        return "dry" if self.cfg.dry_run else "live"

    # ------------------------------------------------------------------ اختيار الموديل
    def model_for(self, agent_key: str) -> str:
        preferred = self.cfg.model_for(agent_key)
        for model in [preferred] + [m for m in self.cfg.model_ladder if m != preferred]:
            if self.blocked.get(model) != date.today().isoformat():
                return model
        return ""   # كل الموديلات مقفولة النهاردة

    def blocked_today(self) -> bool:
        return not self.model_for("writer") and not self.groq.available()

    # ------------------------------------------------------------------ النداء
    def complete(self, agent_key: str, system: str, prompt: str, dry_fn=None,
                 temperature: float = 0.6, max_output_tokens: int | None = None,
                 schema: dict | None = None) -> dict:
        """بيرجع {"text", "json", "in", "out", "mode", "model"}."""
        if self.cfg.dry_run:
            text = dry_fn() if dry_fn else "نص تجريبي."
            if self.cfg.step_delay:
                time.sleep(self.cfg.step_delay)
            parsed = None
            if schema:
                try:
                    parsed = json.loads(text)
                except (ValueError, TypeError):
                    parsed = None
            return {"text": text, "json": parsed, "in": estimate_tokens(system + prompt),
                    "out": estimate_tokens(text), "mode": "dry", "model": "قالب محلي"}

        model = self.model_for(agent_key)
        if not model:
            if self.groq.available():
                try:
                    return self._via_groq(system, prompt, schema, temperature,
                                          max_output_tokens)
                except Exception:  # noqa: BLE001 - نكمّل على البدائل
                    pass
            return self._via_fallback(system, prompt, schema, temperature,
                                      max_output_tokens)

        payload = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_output_tokens or self.cfg.max_output_tokens,
            },
        }
        if schema:
            payload["generationConfig"]["responseMimeType"] = "application/json"
            payload["generationConfig"]["responseSchema"] = schema

        # سلّم الموديلات: لو موديل اتزحم (429) أو سقفه اليومي خلص، بنجرّب اللي بعده
        tried: list[str] = []
        last_error: RateLimited | None = None
        for candidate in [model] + [m for m in self.cfg.model_ladder if m != model]:
            if self.blocked.get(candidate) == date.today().isoformat():
                continue
            tried.append(candidate)
            try:
                return self._post(candidate, payload, system, prompt, schema)
            except RateLimited as exc:
                last_error = exc
                if exc.scope == "day":
                    self.blocked[candidate] = date.today().isoformat()
                continue
            except LLMError as exc:
                message = str(exc)
                # مشكلة مؤقتة (سيرفر جوجل مشغول / موديل مش موجود): نجرّب اللي بعده
                if any(token in message for token in
                       ("مش متاح", "404", "503", "500", "502", "504", "اتصال", "وقت أطول")):
                    continue
                raise
        if self.groq.available():
            try:
                return self._via_groq(system, prompt, schema, temperature, max_output_tokens)
            except Exception:  # noqa: BLE001 - نكمّل على البدائل
                pass
        try:
            return self._via_fallback(system, prompt, schema, temperature, max_output_tokens)
        except RateLimited:
            raise
        except LLMError:
            if last_error is not None:
                raise last_error
            raise
        finally:
            pass

    def _post(self, model: str, payload: dict, system: str, prompt: str,
              schema: dict | None) -> dict:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        url = ENDPOINT.format(model=model)
        attempt = 0
        while True:
            request = urllib.request.Request(
                url, data=body,
                headers={"Content-Type": "application/json", "x-goog-api-key": self.cfg.api_key},
                method="POST",
            )
            try:
                with urllib.request.urlopen(request, timeout=90) as response:
                    data = json.loads(response.read().decode("utf-8"))
                return self._parse(data, system, prompt, schema, model)
            except urllib.error.HTTPError as exc:
                detail = ""
                try:
                    detail = exc.read().decode("utf-8", "replace")[:600]
                except Exception:  # noqa: BLE001
                    pass
                if exc.code == 429:
                    scope = "day" if _is_daily_cap(detail) else "minute"
                    wait = _retry_after_seconds(detail)
                    # الطلب الفاشل بياخد من الكوتة، فبنعيد ٣ محاولات بس باستراحة متزايدة
                    if scope == "minute" and attempt < 3:
                        attempt += 1
                        pause = min((wait or 20 * attempt), 70)
                        time.sleep(pause)
                        continue
                    if scope == "day":
                        raise RateLimited(
                            f"سقف {model} اليومي خلص. الشركة هتشتغل تاني بكرة.",
                            scope="day", retry_after=wait, model=model) from exc
                    raise RateLimited(
                        f"{model} مشغول دلوقتي (429). استنى {int(wait or 20)} ثانية وجرّب تاني.",
                        scope="minute", retry_after=wait, model=model) from exc
                if exc.code in (400, 401, 403):
                    if "API key" in detail or "API_KEY" in detail:
                        raise LLMError(
                            "المفتاح مش مقبول. راجع GEMINI_API_KEY في ملف .env.") from exc
                    raise LLMError(
                        f"الموديل {model} مش متاح لحسابك أو الطلب غلط ({exc.code}). "
                        f"جرّب تغيّر الموديل في .env. تفاصيل: {detail[:200]}") from exc
                if exc.code in (500, 502, 503, 504) and attempt < 2:
                    time.sleep(4 * (attempt + 1))
                    attempt += 1
                    continue
                raise LLMError(f"Gemini رجّع خطأ ({exc.code}). {detail[:200]}") from exc
            except urllib.error.URLError as exc:
                if attempt == 0:
                    time.sleep(2)
                    attempt += 1
                    continue
                raise LLMError(f"مفيش اتصال بـ Gemini. اتأكد من الإنترنت. {exc.reason}") from exc
            except TimeoutError as exc:
                raise LLMError("Gemini خد وقت أطول من المسموح. جرّب تاني.") from exc

    def _parse(self, data: dict, system: str, prompt: str, schema: dict | None,
               model: str) -> dict:
        candidates = data.get("candidates") or []
        if not candidates:
            feedback = (data.get("promptFeedback") or {}).get("blockReason")
            raise LLMError(f"الموديل مرحّجش أي نتيجة. السبب: {feedback or 'مش معروف'}")
        parts = ((candidates[0].get("content") or {}).get("parts") or [])
        text = "".join(part.get("text", "") for part in parts).strip()
        if not text:
            finish = candidates[0].get("finishReason", "")
            if finish == "MAX_TOKENS":
                raise LLMError("الرد اتقطع لأنه طويل. قلل المهمة أو زوّد MAX_OUTPUT_TOKENS.")
            raise LLMError(f"الموديل رجّع نص فاضي (السبب: {finish or 'مش معروف'}).")
        parsed = None
        if schema:
            try:
                parsed = json.loads(text)
            except ValueError as exc:
                raise LLMError("الموديل رجّع JSON غير صالح. جرّب تاني.") from exc
        usage = data.get("usageMetadata") or {}
        return {
            "text": text,
            "json": parsed,
            "in": int(usage.get("promptTokenCount") or estimate_tokens(system + prompt)),
            "out": int(usage.get("candidatesTokenCount") or estimate_tokens(text)),
            "mode": "live",
            "model": model,
        }

    # ------------------------------------------------------------------ Groq (احتياطي)
    def _via_fallback(self, system: str, prompt: str, schema: dict | None,
                      temperature: float, max_output_tokens: int | None) -> dict:
        """بدائل بسقوف منفصلة: لو واحد خلص، اللي بعده بيكمّل في نفس الدورة."""
        errors: list[str] = []
        for adapter in self.fallbacks:
            try:
                text = adapter.complete(system, prompt, schema=schema,
                                        temperature=temperature,
                                        max_tokens=max_output_tokens
                                        or self.cfg.max_output_tokens)
            except Exception as exc:  # noqa: BLE001 - كل بديل ليه سقفه
                errors.append(f"{adapter.name}: {str(exc)[:120]}")
                continue
            parsed = None
            if schema:
                try:
                    parsed = json.loads(text)
                except (ValueError, TypeError):
                    parsed = None
            return {"text": text, "json": parsed, "in": estimate_tokens(system + prompt),
                    "out": estimate_tokens(text), "mode": "live",
                    "model": f"{adapter.name}"}
        raise RateLimited(
            "كل الموديلات المجانية خلصت (جيميني وجروق وجيت هاب وبوليناشنز). "
            + " | ".join(errors[:3]), scope="day")

    def _via_groq(self, system: str, prompt: str, schema: dict | None, temperature: float,
                  max_output_tokens: int | None) -> dict:
        result = self.groq.complete(system, prompt, schema=schema, temperature=temperature,
                                    max_tokens=max_output_tokens or self.cfg.max_output_tokens)
        result["mode"] = "live"
        return result
