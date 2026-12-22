# Local configuration and `.env`

A `.env` file is a local text file containing `NAME=value` environment settings for a process. It may hold local URLs, feature flags, and (when real integrations exist) credentials. Keep populated `.env` files untracked and never share secrets in screenshots, logs, or Git.

The API loads a local `.env` at startup using `python-dotenv`; production should inject environment variables through its runtime or secret manager. The static UI API URL is set using the `?api=http://127.0.0.1:8001` query parameter; the API bind address/port are passed to Uvicorn on the command line. Copy `.env.example` to `.env` in the repository root and choose one optional assistant provider:

```dotenv
LLM_PROVIDER=gemini
GEMINI_API_KEY=your-key-here
GEMINI_MODEL=gemini-3.7-flash
LLM_TIMEOUT_SECONDS=20
```

Or set `LLM_PROVIDER=groq` and `GROQ_API_KEY=...` (default model `openai/gpt-oss-120b`). `LLM_PROVIDER=none` disables outbound model calls. Only the selected provider key is read. Keep populated `.env` local; it is ignored by Git. Never paste keys into chat, source files, browser JavaScript, or screenshots. Restart Uvicorn after changing settings. Provider calls send the submitted question to that provider; do not submit restricted case data. The assistant is not connected to verified evidence and its output requires human review.

Future server settings should be parsed and validated at startup, fail closed for unsafe origins, and be documented here. Store production credentials in a secret manager/environment injection, not a committed file.
