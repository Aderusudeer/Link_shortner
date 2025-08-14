
document.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-copy-target]");
  if (!btn) return;
  const input = document.querySelector(btn.getAttribute("data-copy-target"));
  if (!input) return;
  input.select();
  document.execCommand("copy");
  btn.textContent = "Copied!";
  setTimeout(() => (btn.textContent = "Copy"), 1200);
});
