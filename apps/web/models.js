(() => {
  const selector = document.getElementById('prediction-step');
  if (!selector) return;
  const status = document.getElementById('prediction-status');
  const rows = document.getElementById('prediction-rows');
  const api = new URLSearchParams(window.location.search).get('api') || 'http://127.0.0.1:8000';
  for (let step = 35; step <= 49; step += 1) {
    const option = document.createElement('option'); option.value = String(step); option.textContent = `Step ${step}`; selector.append(option);
  }
  async function load() {
    const step = selector.value;
    status.textContent = 'Loading held-out risk estimates…';
    try {
      const response = await fetch(`${api}/api/v1/predictions?step=${step}&limit=100`);
      const data = await response.json(); if (!response.ok) throw new Error(data.message || `HTTP ${response.status}`);
      rows.replaceChildren();
      for (const item of data.items) {
        const row = rows.insertRow();
        row.insertCell().textContent = item.transaction_id;
        row.insertCell().textContent = Number(item.risk_score).toFixed(4);
        row.insertCell().textContent = item.review_candidate ? 'Review candidate' : 'Below threshold';
      }
      if (!data.items.length) { const row = rows.insertRow(); const cell = row.insertCell(); cell.colSpan = 3; cell.className = 'table-empty'; cell.textContent = 'No prediction rows for this step.'; }
      status.textContent = `${data.items.length} of ${data.total_at_step} local predictions · threshold ${Number(data.threshold).toFixed(4)} · labels withheld · human review required`;
    } catch (error) {
      rows.replaceChildren(); const row = rows.insertRow(); const cell = row.insertCell(); cell.colSpan = 3; cell.className = 'table-empty'; cell.textContent = 'Local GCN predictions unavailable. Start the API with the trained artifacts in place.';
      status.textContent = `Prediction endpoint unavailable: ${error.message}`;
    }
  }
  document.getElementById('load-predictions').addEventListener('click', load);
  load();
})();
