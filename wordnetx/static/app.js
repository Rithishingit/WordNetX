(() => {
  const root = document.documentElement;
  const saved = localStorage.getItem("wordnetx-theme");
  const system = matchMedia("(prefers-color-scheme: light)");

  function applyTheme(theme) {
    root.dataset.theme = theme === "system"
      ? (system.matches ? "light" : "dark")
      : theme;
    root.dataset.themeMode = theme;
  }

  applyTheme(saved || "dark");

  document.querySelectorAll("[data-theme-toggle]").forEach(button => {
    button.addEventListener("click", () => {
      const current = root.dataset.themeMode || "dark";
      const next = current === "dark" ? "light" : current === "light" ? "system" : "dark";
      localStorage.setItem("wordnetx-theme", next);
      applyTheme(next);
    });
  });

  system.addEventListener?.("change", () => {
    if ((root.dataset.themeMode || "dark") === "system") applyTheme("system");
  });

  const palette = document.querySelector("[data-palette]");
  const commandInput = document.querySelector("[data-command-input]");
  const openers = document.querySelectorAll("[data-command-open]");

  function openPalette() {
    if (!palette) return;
    palette.hidden = false;
    commandInput?.focus();
  }

  function closePalette() {
    if (!palette) return;
    palette.hidden = true;
  }

  openers.forEach(button => button.addEventListener("click", openPalette));
  palette?.addEventListener("click", event => {
    if (event.target === palette) closePalette();
  });

  document.addEventListener("keydown", event => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      openPalette();
    }
    if (event.key === "Escape") closePalette();
  });

  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/static/sw.js").catch(() => {});
  }
})();
