import json
import os
import unittest
from unittest.mock import patch

from genai.providers.base import ProviderUnavailable
from genai.providers.http import GeminiProvider, GroqProvider, configured_provider


class Response:
    def __init__(self, value):
        self.body = json.dumps(value).encode()
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self, limit=-1): return self.body[:limit]


class ProviderTests(unittest.TestCase):
    def test_gemini_request_and_response(self):
        response = {'candidates': [{'content': {'parts': [{'text': 'hello'}]}}], 'usageMetadata': {'promptTokenCount': 2, 'candidatesTokenCount': 3}}
        with patch('genai.providers.http.urlopen', return_value=Response(response)) as post:
            generation = GeminiProvider('secret').generate('question', 100)
        request = post.call_args.args[0]
        self.assertEqual(request.full_url, 'https://generativelanguage.googleapis.com/v1beta/models/gemini-3.7-flash:generateContent')
        self.assertEqual(request.get_header('X-goog-api-key'), 'secret')
        self.assertEqual(json.loads(request.data)['generationConfig']['maxOutputTokens'], 100)
        self.assertEqual((generation.text, generation.input_tokens, generation.output_tokens), ('hello', 2, 3))

    def test_groq_request_and_response(self):
        response = {'choices': [{'message': {'content': 'hello'}}], 'usage': {'prompt_tokens': 4, 'completion_tokens': 5}}
        with patch('genai.providers.http.urlopen', return_value=Response(response)) as post:
            generation = GroqProvider('secret').generate('question', 90)
        request = post.call_args.args[0]
        self.assertEqual(request.full_url, 'https://api.groq.com/openai/v1/chat/completions')
        self.assertEqual(request.get_header('Authorization'), 'Bearer secret')
        self.assertEqual(json.loads(request.data)['max_completion_tokens'], 90)
        self.assertEqual((generation.text, generation.input_tokens, generation.output_tokens), ('hello', 4, 5))

    def test_provider_config_and_no_provider(self):
        with patch.dict(os.environ, {'LLM_PROVIDER': 'none'}, clear=False):
            self.assertIsNone(configured_provider())
        with patch.dict(os.environ, {'LLM_PROVIDER': 'gemini', 'GEMINI_API_KEY': 'key'}, clear=False):
            self.assertIsInstance(configured_provider(), GeminiProvider)
        with patch.dict(os.environ, {'LLM_PROVIDER': 'groq', 'GROQ_API_KEY': ''}, clear=False):
            with self.assertRaises(ProviderUnavailable): configured_provider()

    def test_provider_error_body_is_not_exposed(self):
        from urllib.error import HTTPError
        error = HTTPError('url', 401, 'unauthorized', {}, None)
        with patch('genai.providers.http.urlopen', side_effect=error):
            with self.assertRaisesRegex(ProviderUnavailable, 'HTTP 401') as caught:
                GroqProvider('secret').generate('question', 20)
        self.assertNotIn('secret', str(caught.exception))


if __name__ == '__main__':
    unittest.main()
