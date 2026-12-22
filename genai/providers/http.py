"""Bounded REST adapters for Gemini and Groq using server-only API keys."""
from __future__ import annotations
import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from genai.providers.base import Generation, ProviderUnavailable

MAX_RESPONSE_BYTES = 2_000_000


def _settings(model_env: str, default_model: str, max_output_tokens: int) -> tuple[str, int]:
    model = os.getenv(model_env, default_model).strip()
    if not re.fullmatch(r'[A-Za-z0-9._/-]{1,128}', model):
        raise ProviderUnavailable('Provider model configuration is invalid')
    if not 1 <= max_output_tokens <= 4096:
        raise ProviderUnavailable('Requested output token limit is invalid')
    raw_timeout = os.getenv('LLM_TIMEOUT_SECONDS', '20')
    try:
        timeout = int(raw_timeout)
    except ValueError as exc:
        raise ProviderUnavailable('Provider timeout configuration is invalid') from exc
    if not 1 <= timeout <= 60:
        raise ProviderUnavailable('Provider timeout configuration is outside bounds')
    return model, timeout


def _post(url: str, headers: dict[str, str], payload: dict, timeout: int) -> dict:
    body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    request = Request(url, data=body, headers={'Content-Type': 'application/json', **headers}, method='POST')
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
    except HTTPError as exc:
        # Do not surface provider response bodies: they may include sensitive request context.
        raise ProviderUnavailable(f'Provider request failed with HTTP {exc.code}') from None
    except (URLError, TimeoutError, OSError):
        raise ProviderUnavailable('Provider request could not be completed') from None
    if len(raw) > MAX_RESPONSE_BYTES:
        raise ProviderUnavailable('Provider response exceeded the size limit')
    try:
        value = json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ProviderUnavailable('Provider returned an invalid response') from None
    if not isinstance(value, dict):
        raise ProviderUnavailable('Provider returned an invalid response')
    return value


class GeminiProvider:
    name = 'gemini'
    def __init__(self, api_key: str):
        if not api_key.strip():
            raise ProviderUnavailable('Gemini API key is not configured')
        self.api_key = api_key.strip()

    def generate(self, prompt: str, max_output_tokens: int) -> Generation:
        model, timeout = _settings('GEMINI_MODEL', 'gemini-3.7-flash', max_output_tokens)
        payload = {'contents': [{'role': 'user', 'parts': [{'text': prompt}]}],
                   'generationConfig': {'maxOutputTokens': max_output_tokens}}
        data = _post('https://generativelanguage.googleapis.com/v1beta/models/' + quote(model, safe='') + ':generateContent',
                     {'x-goog-api-key': self.api_key}, payload, timeout)
        try:
            candidates = data['candidates']
            text = ''.join(part.get('text', '') for part in candidates[0]['content']['parts'] if isinstance(part, dict))
        except (KeyError, IndexError, TypeError):
            text = ''
        if not isinstance(text, str) or not text.strip():
            raise ProviderUnavailable('Gemini returned no text content')
        usage = data.get('usageMetadata') or {}
        return Generation(text.strip(), self.name, model, int(usage.get('promptTokenCount', 0)),
                          int(usage.get('candidatesTokenCount', 0)))


class GroqProvider:
    name = 'groq'
    def __init__(self, api_key: str):
        if not api_key.strip():
            raise ProviderUnavailable('Groq API key is not configured')
        self.api_key = api_key.strip()

    def generate(self, prompt: str, max_output_tokens: int) -> Generation:
        model, timeout = _settings('GROQ_MODEL', 'openai/gpt-oss-120b', max_output_tokens)
        payload = {'model': model, 'messages': [{'role': 'user', 'content': prompt}],
                   'max_completion_tokens': max_output_tokens}
        data = _post('https://api.groq.com/openai/v1/chat/completions',
                     {'Authorization': f'Bearer {self.api_key}'}, payload, timeout)
        try:
            text = data['choices'][0]['message']['content']
        except (KeyError, IndexError, TypeError):
            text = ''
        if not isinstance(text, str) or not text.strip():
            raise ProviderUnavailable('Groq returned no text content')
        usage = data.get('usage') or {}
        return Generation(text.strip(), self.name, model, int(usage.get('prompt_tokens', 0)),
                          int(usage.get('completion_tokens', 0)))


def configured_provider() -> GeminiProvider | GroqProvider | None:
    choice = os.getenv('LLM_PROVIDER', 'none').strip().casefold()
    if choice == 'none':
        return None
    if choice == 'gemini':
        return GeminiProvider(os.getenv('GEMINI_API_KEY', ''))
    if choice == 'groq':
        return GroqProvider(os.getenv('GROQ_API_KEY', ''))
    raise ProviderUnavailable('LLM_PROVIDER must be none, gemini, or groq')
