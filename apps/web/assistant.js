(() => {
  const form = document.getElementById('assistant-form');
  if (!form) return;
  const field = document.getElementById('question');
  const result = document.getElementById('assistant-result');
  const api = new URLSearchParams(window.location.search).get('api') || 'http://127.0.0.1:8000';
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    result.textContent = 'Waiting for the configured provider…';
    try {
      const response = await fetch(`${api}/api/v1/assistant/query`, {
        method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({ question: field.value.trim() })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.message || `API returned ${response.status}`);
      result.textContent = data.answer ? `${data.answer}\n\n${data.message} Provider: ${data.provider} (${data.model}).` : data.message;
    } catch (error) {
      result.textContent = `Assistant request failed: ${error.message}. Check that the API is running and its provider settings are configured.`;
    } finally {
      button.disabled = false;
    }
  });
})();
