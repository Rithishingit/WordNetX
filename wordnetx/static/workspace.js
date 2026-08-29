(() => {
  const noteForm = document.querySelector("[data-note-form]");
  const title = document.querySelector("[data-note-title]");
  const body = document.querySelector("[data-note-body]");
  const notes = document.querySelector("[data-notes]");
  const importForm = document.querySelector("[data-import-form]");
  const status = document.querySelector("[data-import-status]");

  const escapeHtml = value => String(value).replace(/[&<>"']/g, c => ({
    "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#039;"
  }[c]));

  async function loadNotes() {
    const response = await fetch("/api/workspace/notes");
    const data = await response.json();
    notes.innerHTML = data.notes.length
      ? data.notes.map(note => `
          <article class="note">
            <h3>${escapeHtml(note.title)}</h3>
            <p>${escapeHtml(note.body)}</p>
          </article>
        `).join("")
      : `<div class="muted">No notes yet.</div>`;
  }

  noteForm.addEventListener("submit", async event => {
    event.preventDefault();
    if (!title.value.trim() || !body.value.trim()) return;
    await fetch("/api/workspace/notes", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({title:title.value, body:body.value})
    });
    title.value = "";
    body.value = "";
    await loadNotes();
  });

  importForm.addEventListener("submit", async event => {
    event.preventDefault();
    const file = importForm.querySelector("input[type=file]").files[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    const response = await fetch("/api/workspace/import", {method:"POST", body:formData});
    const data = await response.json();
    status.textContent = response.ok
      ? `Imported ${data.filename} (${data.size_bytes} bytes) into the private workspace.`
      : (data.detail || "Import failed.");
  });

  loadNotes();
})();
