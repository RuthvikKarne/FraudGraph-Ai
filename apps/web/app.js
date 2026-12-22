const queryApiRoot = new URLSearchParams(window.location.search).get('api');
const apiRoot = window.FRAUDGRAPH_API_URL || queryApiRoot || 'http://127.0.0.1:8000';
const byId = (id) => document.getElementById(id);

async function getJson(path) {
  const response = await fetch(`${apiRoot}${path}`, { headers: { Accept: 'application/json' } });
  if (!response.ok) throw new Error(`API returned ${response.status}`);
  return response.json();
}

function showOffline() {
  const set = (id, value) => { const element = byId(id); if (element) element.textContent = value; };
  set('api-state', 'Offline'); set('api-note', 'Local API is not reachable');
  set('connection-label', 'API disconnected');
  const dot = byId('connection-label')?.previousElementSibling;
  if (dot) dot.style.background = '#d08a45';
  set('alert-count', '—'); set('alert-note', 'Unable to load alert feed');
  set('model-count', '—'); set('model-note', 'Unable to load model registry');
  set('activity-model', 'API unavailable; no state assumed');
  set('activity-alert', 'API unavailable; no state assumed');
  const live = document.querySelector('.live-label');
  if (live) live.textContent = 'API offline';
  const emptyCell = document.querySelector('#model-rows .table-empty');
  if (emptyCell) emptyCell.textContent = 'API unavailable. Start the local service to check model state.';
  set('model-caption', 'API unavailable; registry state could not be checked.');
}

async function loadWorkspace() {
  try {
    const [status, models, alerts] = await Promise.all([
      getJson('/api/v1/status'), getJson('/api/v1/models'), getJson('/api/v1/alerts?limit=25')
    ]);
    const set = (id, value) => { const element = byId(id); if (element) element.textContent = value; };
    set('api-state', 'Online'); set('api-note', status.stage || 'Service responded');
    set('connection-label', 'API connected');
    const modelItems = Array.isArray(models.items) ? models.items : [];
    const alertItems = Array.isArray(alerts.items) ? alerts.items : [];
    set('model-count', String(modelItems.length));
    set('model-note', modelItems.length ? 'Registry entries returned' : 'No model records available');
    set('alert-count', String(alertItems.length));
    set('alert-note', alertItems.length ? 'Review queue records' : 'No alert records available');
    set('activity-model', `${modelItems.length} registry entries returned`);
    set('activity-alert', `${alertItems.length} alert records returned`);
    set('model-caption', `${modelItems.length} model records returned by the research demo API.`);
    set('case-count', '0 cases · case API unavailable');
    const rows = byId('model-rows');
    if (!rows) return;
    rows.replaceChildren();
    if (!modelItems.length) {
      const row = rows.insertRow();
      const cell = row.insertCell(); cell.colSpan = 5; cell.className = 'table-empty';
      cell.textContent = 'No model records returned by the research demo API.';
    } else {
      for (const model of modelItems) {
        const row = rows.insertRow();
        for (const value of [model.name ?? 'Unnamed model', model.version ?? '—', model.status ?? 'Unknown', model.data_version ?? '—', model.updated_at ?? '—']) row.insertCell().textContent = String(value);
      }
    }
  } catch { showOffline(); }
}

const refreshModels = byId('refresh-models');
if (refreshModels) refreshModels.addEventListener('click', async () => {
  refreshModels.disabled = true;
  refreshModels.textContent = 'Refreshing…';
  await loadWorkspace();
  refreshModels.disabled = false;
  refreshModels.textContent = 'Refresh registry';
});

function updateNavigation() {
  const page = window.location.pathname.split('/').pop() || 'index.html';
  const activeHref = page === '' ? 'index.html' : page;
  const pageName = ({'index.html':'Overview','investigations.html':'Investigations','models.html':'Model registry','research.html':'Research','graphs.html':'Graphs'})[activeHref] || 'Overview';
  setIfPresent('page-name', pageName);
  for (const link of document.querySelectorAll('.nav-item')) {
    const selected = link.getAttribute('href') === activeHref;
    link.classList.toggle('active', selected);
    if (selected) link.setAttribute('aria-current', 'page'); else link.removeAttribute('aria-current');
  }
}

function setIfPresent(id, value) { const element = byId(id); if (element) element.textContent = value; }

window.addEventListener('DOMContentLoaded', updateNavigation);
updateNavigation();
loadWorkspace();
