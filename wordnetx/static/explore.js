(() => {
  const form = document.querySelector("[data-search-form]");
  const input = document.querySelector("[data-search-input]");
  const pos = document.querySelector("[data-pos]");
  const results = document.querySelector("[data-results]");
  const meta = document.querySelector("[data-result-meta]");
  const conceptBox = document.querySelector("[data-concept]");

  let currentGraph = null;

  function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, c => ({
      "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#039;"
    }[c]));
  }

  function showError(message, target = results) {
    target.innerHTML = `<div class="empty-state">${escapeHtml(message)}</div>`;
  }

  function renderResults(items) {
    if (!items.length) {
      results.innerHTML = `<div class="empty-state">No matching senses in Open English WordNet 2025.</div>`;
      return;
    }
    results.innerHTML = items.map((item, index) => `
      <button class="result-card" data-id="${escapeHtml(item.id)}" data-index="${index}">
        <strong>${escapeHtml(item.lemma)}</strong>
        <span>${escapeHtml(item.pos)} · ${escapeHtml(item.id)}</span>
        <p>${escapeHtml(item.definition)}</p>
      </button>
    `).join("");
    results.querySelectorAll("[data-id]").forEach(button => {
      button.addEventListener("click", () => {
        results.querySelectorAll(".result-card").forEach(b => b.classList.remove("active"));
        button.classList.add("active");
        loadConcept(button.dataset.id);
      });
    });
  }

  async function loadConcept(id) {
    conceptBox.innerHTML = `<div class="empty-state">Loading concept…</div>`;
    try {
      const response = await fetch(`/api/concept/${encodeURIComponent(id)}`);
      if (!response.ok) throw new Error((await response.json()).detail || "Concept unavailable");
      const data = await response.json();
      renderConcept(data);
      await loadGraph(data.id);
    } catch (error) {
      showError(error.message, conceptBox);
    }
  }

  function renderConcept(data) {
    const relations = Object.entries(data.relations || {});
    conceptBox.innerHTML = `
      <div class="concept-meta">${escapeHtml(data.pos)} · ${escapeHtml(data.id)}</div>
      <h2 class="concept-title">${escapeHtml((data.words || []).join(" / "))}</h2>
      <p class="definition">${escapeHtml(data.definition || "No definition supplied by the source.")}</p>
      <div class="chips">${(data.words || []).map(word => `<span class="chip">${escapeHtml(word)}</span>`).join("")}</div>
      <div class="relation-block">
        <div class="panel-label">RELATIONSHIPS</div>
        ${relations.length ? relations.map(([name, targets]) => `
          <div class="relation-row">
            <div class="relation-name">${escapeHtml(name)}</div>
            <div>${targets.slice(0, 12).map(target => `
              <button class="relation-link" data-related="${escapeHtml(target.id)}">${escapeHtml(target.label)}</button>
            `).join(", ")}</div>
          </div>
        `).join("") : `<div class="muted">No outgoing relations were returned by the source.</div>`}
      </div>
      <div class="graph-wrap">
        <div class="graph-head"><span class="panel-label">SEMANTIC GRAPH</span><span class="muted">bounded local traversal</span></div>
        <div class="graph" data-graph><div class="empty-state">Loading graph…</div></div>
      </div>
    `;
    conceptBox.querySelectorAll("[data-related]").forEach(button => {
      button.addEventListener("click", () => loadConcept(button.dataset.related));
    });
  }

  async function loadGraph(id) {
    const graph = conceptBox.querySelector("[data-graph]");
    if (!graph) return;
    try {
      const response = await fetch(`/api/graph/${encodeURIComponent(id)}?depth=1&limit=24`);
      if (!response.ok) throw new Error("Graph unavailable");
      currentGraph = await response.json();
      renderGraph(graph, currentGraph);
    } catch (error) {
      graph.innerHTML = `<div class="empty-state">${escapeHtml(error.message)}</div>`;
    }
  }

  function renderGraph(container, data) {
    const width = 900, height = 390;
    const nodes = data.nodes;
    const cx = width / 2, cy = height / 2;
    const positions = {};
    nodes.forEach((node, index) => {
      if (node.root) positions[node.id] = {x: cx, y: cy};
      else {
        const angle = (index - 1) * (Math.PI * 2 / Math.max(1, nodes.length - 1));
        const radius = Math.min(145, 45 + nodes.length * 4);
        positions[node.id] = {x: cx + Math.cos(angle) * radius, y: cy + Math.sin(angle) * radius};
      }
    });

    const edges = data.edges.map(edge => {
      const a = positions[edge.source], b = positions[edge.target];
      if (!a || !b) return "";
      return `<line class="edge" x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}"></line>`;
    }).join("");

    const circles = nodes.map(node => {
      const p = positions[node.id];
      const label = node.label.length > 25 ? `${node.label.slice(0,24)}…` : node.label;
      return `<g data-node="${escapeHtml(node.id)}">
        <circle class="node-circle ${node.root ? "root" : ""}" cx="${p.x}" cy="${p.y}" r="${node.root ? 23 : 17}"></circle>
        <text x="${p.x}" y="${p.y + 39}" text-anchor="middle">${escapeHtml(label)}</text>
      </g>`;
    }).join("");

    container.innerHTML = `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Semantic relationship graph">${edges}${circles}</svg>`;
    container.querySelectorAll("[data-node]").forEach(node => {
      node.addEventListener("click", () => loadConcept(node.dataset.node));
    });
  }

  form.addEventListener("submit", async event => {
    event.preventDefault();
    const query = input.value.trim();
    if (!query) return;
    results.innerHTML = `<div class="empty-state">Searching local WordNet…</div>`;
    meta.textContent = "";
    try {
      const url = `/api/search?q=${encodeURIComponent(query)}&pos=${encodeURIComponent(pos.value)}`;
      const response = await fetch(url);
      const data = await response.json();
      if (!response.ok) throw new Error(data.message || data.detail || "Search failed");
      meta.textContent = `${data.results.length} result${data.results.length === 1 ? "" : "s"} · ${data.elapsed_ms} ms`;
      renderResults(data.results);
      if (data.results[0]) {
        results.querySelector(".result-card")?.click();
      }
    } catch (error) {
      showError(error.message);
    }
  });
})();
