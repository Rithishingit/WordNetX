(() => {
  const form = document.querySelector("[data-analyze-form]");
  const input = document.querySelector("[data-analyze-input]");
  const output = document.querySelector("[data-analyze-output]");
  const meta = document.querySelector("[data-analyze-meta]");

  const escapeHtml = value => String(value).replace(/[&<>"']/g, c => ({
    "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#039;"
  }[c]));

  form.addEventListener("submit", async event => {
    event.preventDefault();
    const text = input.value.trim();
    if (!text) return;
    output.innerHTML = `<div class="empty-state">Reading the local lexical graph…</div>`;
    try {
      const response = await fetch("/api/analyze", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({text})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || data.message || "Analysis failed");
      meta.textContent = `${data.recognized_terms} recognized terms · ${data.elapsed_ms} ms`;
      if (!data.matches.length) {
        output.innerHTML = `<div class="empty-state">No WordNet senses were found for the submitted text.</div>`;
        return;
      }
      output.innerHTML = data.matches.map(item => `
        <article class="analysis-item">
          <strong>${escapeHtml(item.term)}</strong>
          <span class="muted"> · ${item.senses} sense${item.senses === 1 ? "" : "s"}</span>
          ${item.synsets.slice(0,3).map(ss => `
            <p class="definition">${escapeHtml(ss.definition)}</p>
          `).join("")}
        </article>
      `).join("");
    } catch (error) {
      output.innerHTML = `<div class="empty-state">${escapeHtml(error.message)}</div>`;
    }
  });
})();
