(() => {
  const canvas = document.getElementById('graph-canvas');
  if (!canvas) return;
  const slider = document.getElementById('graph-cutoff');
  const output = document.getElementById('cutoff-value');
  const status = document.getElementById('graph-status');
  const stats = document.getElementById('graph-stats');
  const api = new URLSearchParams(window.location.search).get('api') || 'http://127.0.0.1:8000';
  let timer;
  function draw(data) {
    stats.textContent = `${data.nodes.length} visible nodes · ${data.edges.length} visible directed edges${data.truncated ? ' · display capped' : ''}`;
    const width = Math.max(canvas.clientWidth || 720, 320), height = 480;
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', `0 0 ${width} ${height}`); svg.setAttribute('role', 'img');
    svg.setAttribute('aria-label', `Synthetic transaction graph at observation step ${data.cutoff}`);
    const positions = new Map();
    data.nodes.forEach((node, index) => {
      const band = Math.min(node.step, 49);
      const sameStep = data.nodes.filter((item) => item.step === node.step);
      const offset = sameStep.findIndex((item) => item.id === node.id);
      positions.set(node.id, { x: 35 + ((band - 1) / 48) * (width - 70), y: 28 + (offset % 14) * 30 });
    });
    for (const edge of data.edges) {
      const a = positions.get(edge.source), b = positions.get(edge.target); if (!a || !b) continue;
      const line = document.createElementNS(svg.namespaceURI, 'line');
      line.setAttribute('x1', a.x); line.setAttribute('y1', a.y); line.setAttribute('x2', b.x); line.setAttribute('y2', b.y);
      line.setAttribute('class', 'dynamic-edge'); svg.append(line);
    }
    for (const node of data.nodes) {
      const point = positions.get(node.id); if (!point) continue;
      const group = document.createElementNS(svg.namespaceURI, 'g'); group.setAttribute('class', 'dynamic-node');
      const circle = document.createElementNS(svg.namespaceURI, 'circle'); circle.setAttribute('cx', point.x); circle.setAttribute('cy', point.y); circle.setAttribute('r', '7');
      circle.setAttribute('class', node.label === 1 ? 'node-illicit' : node.label === 0 ? 'node-licit' : 'node-unknown');
      const title = document.createElementNS(svg.namespaceURI, 'title'); title.textContent = `${node.id}, step ${node.step}, ${node.label === null ? 'label unavailable' : node.label === 1 ? 'synthetic positive label' : 'synthetic negative label'}`;
      group.append(circle, title); svg.append(group);
    }
    canvas.replaceChildren(svg);
  }
  async function load() {
    const cutoff = Number(slider.value); output.value = String(cutoff); status.textContent = 'Loading snapshot…';
    try {
      const response = await fetch(`${api}/api/v1/graphs?cutoff=${cutoff}&limit=600`);
      const data = await response.json(); if (!response.ok) throw new Error(data.message || `HTTP ${response.status}`);
      draw(data); status.textContent = data.message;
    } catch (error) { status.textContent = `Graph API unavailable: ${error.message}`; }
  }
  slider.addEventListener('input', () => { output.value = slider.value; clearTimeout(timer); timer = setTimeout(load, 120); });
  document.getElementById('graph-refresh').addEventListener('click', load);
  load();
})();
